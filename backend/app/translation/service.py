from dataclasses import dataclass
import hashlib
import json
import re

import httpx

from app.core.config import get_settings
from app.translation.glossary import REAL_ESTATE_GLOSSARY_SR_RU
from app.translation.local_translator import translate_serbian_text_local


def compute_source_text_hash(title_sr: str, description_sr: str | None) -> str:
    normalized = f"{title_sr.strip()}\n{(description_sr or '').strip()}"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def needs_retranslation(
    existing_hash: str | None,
    title_sr: str,
    description_sr: str | None,
) -> bool:
    if not existing_hash:
        return True
    return existing_hash != compute_source_text_hash(title_sr, description_sr)


def extract_numeric_tokens(text: str) -> list[str]:
    normalized = re.sub(r"(?:m2|m²|м2|м²)", " sqm", text, flags=re.IGNORECASE)
    return re.findall(r"\d+(?:[.,]\d+)?", normalized)


def verify_numeric_invariants(source_text: str, translated_text: str) -> bool:
    """Ensure numbers (prices, areas, room counts, years) are preserved in translation."""
    src_nums = sorted(n.replace(",", ".") for n in extract_numeric_tokens(source_text))
    dst_nums = sorted(n.replace(",", ".") for n in extract_numeric_tokens(translated_text))
    return src_nums == dst_nums


@dataclass
class TranslationResult:
    title_ru: str
    description_ru: str | None
    source_text_hash: str
    provider: str
    is_verified: bool


class TranslationService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _build_system_prompt(self) -> str:
        glossary_sample = ", ".join(
            f"{k} -> {v}" for k, v in list(REAL_ESTATE_GLOSSARY_SR_RU.items())[:20]
        )
        return (
            "You are a professional Serbian-to-Russian real estate translator. "
            "Translate the listing title and description into natural, accurate Russian. "
            "STRICT RULES:\n"
            "1. NEVER alter prices, areas (m2), room counts, floor numbers, or years.\n"
            "2. Do NOT translate proper nouns, street names, or exact addresses.\n"
            "3. Do NOT invent features or distort legal terms (e.g., uknjiženo).\n"
            f"4. Use standard real estate terminology: {glossary_sample}.\n"
            'Return JSON: {"title_ru": "...", "description_ru": "..."}'
        )

    def translate_local(
        self,
        title_sr: str,
        description_sr: str | None,
    ) -> TranslationResult:
        src_hash = compute_source_text_hash(title_sr, description_sr)
        title_ru = translate_serbian_text_local(title_sr) or title_sr
        desc_ru = translate_serbian_text_local(description_sr)
        invariants_ok = verify_numeric_invariants(
            f"{title_sr} {description_sr or ''}",
            f"{title_ru} {desc_ru or ''}",
        )
        return TranslationResult(
            title_ru=title_ru,
            description_ru=desc_ru,
            source_text_hash=src_hash,
            provider="local",
            is_verified=invariants_ok,
        )

    async def translate_listing(
        self,
        title_sr: str,
        description_sr: str | None,
    ) -> TranslationResult:
        src_hash = compute_source_text_hash(title_sr, description_sr)

        # Default to built-in local translator when no external API key is configured
        if self.settings.translation_provider == "local" or not self.settings.translation_api_key:
            return self.translate_local(title_sr, description_sr)

        user_payload = json.dumps(
            {"title_sr": title_sr, "description_sr": description_sr or ""},
            ensure_ascii=False,
        )
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{self.settings.translation_base_url.rstrip('/')}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.settings.translation_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.settings.translation_model,
                    "response_format": {"type": "json_object"},
                    "temperature": 0.1,
                    "messages": [
                        {"role": "system", "content": self._build_system_prompt()},
                        {"role": "user", "content": user_payload},
                    ],
                },
            )
            resp.raise_for_status()
            data = resp.json()
            content = json.loads(data["choices"][0]["message"]["content"])

        title_ru = str(content["title_ru"]).strip()
        desc_ru = content.get("description_ru")
        if desc_ru is not None:
            desc_ru = str(desc_ru).strip() or None

        invariants_ok = verify_numeric_invariants(
            f"{title_sr} {description_sr or ''}",
            f"{title_ru} {desc_ru or ''}",
        )
        return TranslationResult(
            title_ru=title_ru,
            description_ru=desc_ru,
            source_text_hash=src_hash,
            provider=self.settings.translation_provider,
            is_verified=invariants_ok,
        )

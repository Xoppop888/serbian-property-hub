import ast
import hashlib
import pathlib
import re
import sys
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.translation.glossary import translate_feature_term  # noqa: E402
from app.translation.local_translator import translate_serbian_text_local  # noqa: E402


def _compute_hash(title: str, desc: str | None) -> str:
    return hashlib.sha256(f"{title.strip()}\n{(desc or '').strip()}".encode("utf-8")).hexdigest()


def _verify_nums(src: str, dst: str) -> bool:
    src_norm = re.sub(r"(?:m2|m²|м2|м²)", " sqm", src, flags=re.IGNORECASE)
    dst_norm = re.sub(r"(?:m2|m²|м2|м²)", " sqm", dst, flags=re.IGNORECASE)
    s = sorted(n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", src_norm))
    d = sorted(n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", dst_norm))
    return s == d


class TestPhase9Translation(unittest.TestCase):
    def test_glossary_real_estate_terms(self) -> None:
        self.assertIn("собственность", translate_feature_term("Uknjiženo"))
        self.assertEqual(translate_feature_term("centralno grejanje"), "центральное отопление")
        self.assertEqual(translate_feature_term("novogradnja"), "новостройка")

    def test_local_translator_works_without_api_key(self) -> None:
        sr_title = "Prodaja stana: Dvosoban stan 58 m2, novogradnja, Beograd"
        sr_desc = "Uknjiženo, centralno grejanje, terasa, lift, parking mesto, odmah useljiv."
        ru_title = translate_serbian_text_local(sr_title) or ""
        ru_desc = translate_serbian_text_local(sr_desc) or ""

        self.assertIn("Продажа квартиры", ru_title)
        self.assertIn("Двухкомнатная квартира", ru_title)
        self.assertIn("58 м²", ru_title)
        self.assertIn("новостройка", ru_title)
        self.assertIn("Белград", ru_title)
        self.assertIn("центральное отопление", ru_desc)
        self.assertIn("терраса", ru_desc)
        self.assertTrue(_verify_nums(f"{sr_title} {sr_desc}", f"{ru_title} {ru_desc}"))

    def test_hash_change_detection(self) -> None:
        h1 = _compute_hash("Dvosoban stan 55m2", "Vračar, 180000 EUR")
        h2 = _compute_hash("Dvosoban stan 55m2", "Vračar, 180000 EUR")
        h3 = _compute_hash("Dvosoban stan 55m2", "Vračar, 175000 EUR")
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, h3)

    def test_numeric_invariants_preserved(self) -> None:
        src = "Trosoban stan 75 m2 na 3 spratu, 195000 EUR"
        ok_ru = "Трёхкомнатная квартира 75 м² на 3 этаже, 195000 EUR"
        bad_ru = "Трёхкомнатная квартира 80 м² на 3 этаже, 195000 EUR"
        self.assertTrue(_verify_nums(src, ok_ru))
        self.assertFalse(_verify_nums(src, bad_ru))

    def test_translation_modules_parse_cleanly(self) -> None:
        for py_file in (BACKEND_DIR / "app/translation").rglob("*.py"):
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))


if __name__ == "__main__":
    unittest.main()

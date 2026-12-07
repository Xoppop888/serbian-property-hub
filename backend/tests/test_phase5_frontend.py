import pathlib
import re
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
FRONTEND_SRC = ROOT_DIR / "frontend/src"


class TestPhase5MiniAppFrontend(unittest.TestCase):
    def test_required_frontend_files_exist(self) -> None:
        required_files = [
            "types/property.ts",
            "i18n/translations.ts",
            "hooks/useTelegram.ts",
            "services/api.ts",
            "components/Header.tsx",
            "components/BottomNav.tsx",
            "components/PropertyCard.tsx",
            "components/FilterSheet.tsx",
            "components/PropertyDetailModal.tsx",
            "pages/HomePage.tsx",
            "pages/SearchPage.tsx",
            "pages/FavoritesPage.tsx",
            "pages/ProfilePage.tsx",
            "App.tsx",
        ]
        for rel in required_files:
            self.assertTrue((FRONTEND_SRC / rel).is_file(), f"Missing frontend file: {rel}")

    def test_sr_and_ru_translation_keys_match(self) -> None:
        text = (FRONTEND_SRC / "i18n/translations.ts").read_text(encoding="utf-8")
        sr_block = text.split("sr: {")[1].split("ru: {")[0]
        ru_block = text.split("ru: {")[1].split("} as const;")[0]
        sr_keys = set(re.findall(r"^\s+([a-zA-Z0-9_]+):", sr_block, flags=re.MULTILINE))
        ru_keys = set(re.findall(r"^\s+([a-zA-Z0-9_]+):", ru_block, flags=re.MULTILINE))
        self.assertGreaterEqual(len(sr_keys), 40)
        self.assertEqual(sr_keys, ru_keys)

    def test_app_wires_all_pages_and_modals(self) -> None:
        app_text = (FRONTEND_SRC / "App.tsx").read_text(encoding="utf-8")
        for symbol in (
            "HomePage",
            "SearchPage",
            "FavoritesPage",
            "ProfilePage",
            "FilterSheet",
            "PropertyDetailModal",
            "Header",
            "BottomNav",
        ):
            self.assertIn(symbol, app_text)


if __name__ == "__main__":
    unittest.main()

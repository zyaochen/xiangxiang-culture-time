import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestCultureData(unittest.TestCase):
    def test_festivals_schema(self) -> None:
        culture = json.loads(
            (ROOT / "data" / "culture.json").read_text(encoding="utf-8")
        )
        festivals = culture["festivals"]
        self.assertEqual(len(festivals), 12)
        for f in festivals:
            for k in (
                "id",
                "code",
                "name",
                "lunar_date",
                "age3",
                "age4",
                "age5",
                "custom",
                "food",
                "fun_fact",
                "interaction",
                "emoji",
                "color_word",
            ):
                self.assertTrue(f.get(k), f"Missing {k} in {f.get('id')}")
            self.assertTrue(f["code"].startswith("F"), f"Bad code {f['code']}")

    def test_zodiac_schema(self) -> None:
        culture = json.loads(
            (ROOT / "data" / "culture.json").read_text(encoding="utf-8")
        )
        zodiac = culture["zodiac"]
        self.assertEqual(len(zodiac), 12)
        for z in zodiac:
            for k in (
                "id",
                "code",
                "name",
                "emoji",
                "year_cycle",
                "age3",
                "age4",
                "age5",
                "moral_lesson",
                "fun_fact",
                "color_word",
            ):
                self.assertTrue(z.get(k), f"Missing {k} in {z.get('id')}")
            self.assertTrue(z["code"].startswith("Z"), f"Bad code {z['code']}")

    def test_idioms_schema(self) -> None:
        culture = json.loads(
            (ROOT / "data" / "culture.json").read_text(encoding="utf-8")
        )
        idioms = culture["idioms"]
        self.assertEqual(len(idioms), 25)
        for s in idioms:
            for k in (
                "id",
                "code",
                "source_dynasty",
                "emoji",
                "idiom",
                "age3_meaning",
                "fable_story",
                "moral_lesson",
                "color_word",
            ):
                self.assertTrue(s.get(k), f"Missing {k} in {s.get('id')}")
            self.assertTrue(s["code"].startswith("I"), f"Bad code {s['code']}")

    def test_time_cards_schema(self) -> None:
        culture = json.loads(
            (ROOT / "data" / "culture.json").read_text(encoding="utf-8")
        )
        time_cards = culture["time_cards"]
        self.assertEqual(len(time_cards), 16)
        for t in time_cards:
            for k in ("id", "code", "title", "description", "flip_label"):
                self.assertTrue(t.get(k), f"Missing {k} in {t.get('id')}")
            self.assertTrue(t["code"].startswith("T"), f"Bad code {t['code']}")
            self.assertIn(" vs ", t["flip_label"])


if __name__ == "__main__":
    unittest.main()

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
        self.assertEqual(len(idioms), 60)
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

    def test_myths_schema(self) -> None:
        culture = json.loads(
            (ROOT / "data" / "culture.json").read_text(encoding="utf-8")
        )
        myths = culture["myths"]
        self.assertEqual(len(myths), 20)
        for m in myths:
            for k in (
                "id",
                "code",
                "source",
                "emoji",
                "name",
                "age3",
                "story",
                "moral_lesson",
                "color_word",
            ):
                self.assertTrue(m.get(k), f"Missing {k} in {m.get('id')}")
            self.assertTrue(m["code"].startswith("M"), f"Bad code {m['code']}")

    def test_history_schema(self) -> None:
        culture = json.loads(
            (ROOT / "data" / "culture.json").read_text(encoding="utf-8")
        )
        history = culture["history"]
        self.assertEqual(len(history), 20)
        for h in history:
            for k in (
                "id",
                "code",
                "era",
                "emoji",
                "title",
                "age3",
                "story",
                "moral_lesson",
                "color_word",
            ):
                self.assertTrue(h.get(k), f"Missing {k} in {h.get('id')}")
            self.assertTrue(h["code"].startswith("H"), f"Bad code {h['code']}")

    def test_idiom_myth_history_codes_unique(self) -> None:
        culture = json.loads(
            (ROOT / "data" / "culture.json").read_text(encoding="utf-8")
        )
        for key, prefix, n in (
            ("idioms", "I", 60),
            ("myths", "M", 20),
            ("history", "H", 20),
        ):
            items = culture[key]
            self.assertEqual(
                [x["code"] for x in items],
                [f"{prefix}{i:02d}" for i in range(1, n + 1)],
            )
            self.assertEqual(len({x["id"] for x in items}), n)


if __name__ == "__main__":
    unittest.main()

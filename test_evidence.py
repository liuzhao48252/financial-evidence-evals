import unittest

from evidence import ROOT, audit, check, load, unique


class Lookups(unittest.TestCase):
    def setUp(self):
        self.data = load(ROOT / "ledger.json")
        self.answers = load(ROOT / "examples.json")

    def test_examples(self):
        r = audit(self.data, self.answers)
        self.assertEqual((r["amounts_correct"], r["fully_supported"]), (6, 2))
        self.assertEqual(
            [v["citation"] for v in r["checks"].values()],
            ["exact", "wrong", "extra", "wrong", "exact", "exact"],
        )

    def test_all_single_citations(self):
        for q, target in zip(self.data["questions"].values(), "ABCDEF"):
            for k, c in self.data["cells"].items():
                p = dict(amount=c["amount"], unit=c["unit"], sources=[k])
                self.assertEqual(check(self.data["cells"], q, p)["pass"], k == target)

    def test_rejections(self):
        q = self.data["questions"]["q1"]
        for refs, label in [([], "missing"), (["A", "Z"], "unknown")]:
            r = check(self.data["cells"], q, dict(self.answers["q1"], sources=refs))
            self.assertEqual(r["citation"], label)
            self.assertFalse(r["pass"])
        for change in [dict(amount=True), dict(sources=["A", "A"]), dict(sources="A")]:
            with self.assertRaises(ValueError):
                check(self.data["cells"], q, dict(self.answers["q1"], **change))
        with self.assertRaises(ValueError):
            audit(self.data, {})
        with self.assertRaises(ValueError):
            unique([("A", 0), ("A", 1)])

    def test_fixes(self):
        for key, cell in zip(self.answers, "ABCDEF"):
            self.answers[key].update(unit="EUR", sources=[cell])
        self.assertEqual(audit(self.data, self.answers)["fully_supported"], 6)
        self.answers["q1"]["amount"] = 36
        self.assertEqual(audit(self.data, self.answers)["fully_supported"], 5)

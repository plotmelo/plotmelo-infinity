import ast
import json
import unittest
from pathlib import Path
import production

ROOT=Path(__file__).resolve().parents[1]
class CoreTests(unittest.TestCase):
    def test_python_syntax(self):
        for f in ROOT.rglob("*.py"):
            if ".venv" not in f.parts:
                ast.parse(f.read_text(),filename=str(f))
    def test_story_input(self):
        story=production.read(ROOT/"examples/Duo.txt")
        self.assertEqual(len(story["plans"]),4)
        compiled=production.compile_story(story,ROOT/"Studio")
        self.assertTrue(all(p["acteurs"] for p in compiled["plans"]))
        self.assertEqual({compiled["roles"][r]["voix"] for r in ("Noé","Lina")},{"pierre","jessica"})
    def test_empty_story(self):
        with self.assertRaises(ValueError):
            production.compile_story({"plans":[]},ROOT/"Studio")
    def test_no_private_archives(self):
        self.assertFalse(any(ROOT.glob("*.zip")))
if __name__=="__main__": unittest.main()

import unittest

from agent import Agent, calculator, unit_convert, summarize, word_count


class TestTools(unittest.TestCase):
    def test_calculator(self):
        self.assertEqual(calculator("15 * 8"), 120)
        self.assertEqual(calculator("(2 + 3) * 4"), 20)

    def test_calculator_rejects_code(self):
        with self.assertRaises(Exception):
            calculator("__import__('os')")

    def test_convert(self):
        self.assertAlmostEqual(unit_convert(10, "km", "miles"), 6.214, places=2)
        self.assertEqual(unit_convert(100, "c", "f"), 212)

    def test_summarize_and_count(self):
        text = "First point here. Second point here. Third point here."
        self.assertEqual(summarize(text), "First point here. Second point here.")
        self.assertEqual(word_count("one two three"), 3)


class TestAgent(unittest.TestCase):
    def test_multi_step_task(self):
        result = Agent().run("calculate 15 * 8 and convert 10 km to miles")
        self.assertEqual(len(result["steps"]), 2)
        self.assertIn("120", result["answer"])

    def test_unknown_task(self):
        result = Agent().run("tell me a joke")
        self.assertEqual(result["steps"], [])
        self.assertIn("could not find", result["answer"])


if __name__ == "__main__":
    unittest.main()

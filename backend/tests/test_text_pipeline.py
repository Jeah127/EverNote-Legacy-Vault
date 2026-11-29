from dataclasses import FrozenInstanceError
import unittest
from backend.pipeline.text_pipeline import (
    ImmutableEntry,
    correct_text,
    diff_text,
    extract_names_and_topics,
    normalize_text,
    run_entry_pipeline,
)


class TestPureTextPipeline(unittest.TestCase):
    def test_entry_immutability_and_no_input_mutation(self) -> None:
        entry = ImmutableEntry(
            entry_id="e1",
            title="Letter to Maria",
            text="  Today Maria met Carlos and Maria shared #family stories about graduation.  ",
            date="2026-11-29",
            tags=("family",),
        )
        with self.assertRaises(FrozenInstanceError):
            entry.text = "mutated"  # type: ignore[misc]

        custom_map = {"teh": "the"}
        result = run_entry_pipeline(entry, corrections=custom_map)

        # Original entry and custom dictionary remain completely unchanged
        self.assertEqual(
            entry.text,
            "  Today Maria met Carlos and Maria shared #family stories about graduation.  ",
        )
        self.assertEqual(custom_map, {"teh": "the"})
        self.assertIsNot(result.original_entry.text, result.corrected_text)

    def test_normalize_text_normal_and_empty(self) -> None:
        self.assertEqual(normalize_text(""), "")
        self.assertEqual(normalize_text("   \n\t  "), "")
        raw = "   Hello    world!   \n\n   Second   line   here.  "
        self.assertEqual(normalize_text(raw), "Hello world!\nSecond line here.")

    def test_extract_names_and_topics_handles_repeated_names_and_empty(self) -> None:
        empty_res = extract_names_and_topics("")
        self.assertEqual(empty_res.names, ())
        self.assertEqual(empty_res.topics, ())

        sample = (
            "Today Maria Reyes visited Juan Dela Cruz. Later, Maria Reyes and Juan Dela Cruz "
            "talked about inheritance and #family #legacy #Family."
        )
        extracted = extract_names_and_topics(sample)
        # Repeated names and duplicate topics are deduplicated while preserving deterministic order
        self.assertEqual(extracted.names, ("Maria Reyes", "Juan Dela Cruz"))
        self.assertEqual(extracted.topics, ("family", "legacy", "inheritance"))

    def test_correct_text_deterministic_and_pure(self) -> None:
        raw = "teh famliy will recieve this letter tommorow."
        first_call = correct_text(raw)
        second_call = correct_text(raw)

        self.assertEqual(first_call, "The family will receive this letter tomorrow.")
        self.assertEqual(first_call, second_call)
        # Original string is unchanged
        self.assertEqual(raw, "teh famliy will recieve this letter tommorow.")

    def test_diff_text_shows_clear_changes(self) -> None:
        self.assertEqual(diff_text("Same text.", "Same text."), "")

        original = "The famliy will recieve this."
        corrected = correct_text(original)
        diff_output = diff_text(original, corrected)

        self.assertIn("--- original", diff_output)
        self.assertIn("+++ corrected", diff_output)
        self.assertIn("-The famliy will recieve this.", diff_output)
        self.assertIn("+The family will receive this.", diff_output)

    def test_end_to_end_pipeline_determinism(self) -> None:
        entry = ImmutableEntry(
            entry_id="e2",
            title="Sunday Reflection",
            text="  we   remmember Elena and Elena loved #music and topic: heritage.  ",
            date="2026-11-29",
        )
        res1 = run_entry_pipeline(entry)
        res2 = run_entry_pipeline(entry)

        self.assertEqual(res1, res2)
        self.assertEqual(res1.normalized_text, "we remmember Elena and Elena loved #music and topic: heritage.")
        self.assertEqual(res1.extracted.names, ("Elena",))
        self.assertEqual(res1.extracted.topics, ("music", "heritage"))
        self.assertEqual(res1.corrected_text, "We remember Elena and Elena loved #music and topic: heritage.")
        self.assertIn("-we remmember Elena", res1.diff)
        self.assertIn("+We remember Elena", res1.diff)


if __name__ == "__main__":
    unittest.main()
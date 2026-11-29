from dataclasses import replace
import unittest

from backend.models.diary_models import DiaryEntry, LetterOfWishes
from backend.pipeline.text_pipeline import (
    ImmutableEntry,
    correct_text,
    diff_text,
    extract_names_and_topics,
    normalize_text,
    run_entry_pipeline,
)
from backend.storage.hash_chain import (
    AppendOnlyEntryChain,
    GENESIS_HASH,
    TamperDetected,
    compute_block_hash,
    verify_chain,
)


class TestPipelineQA(unittest.TestCase):
    def test_all_pipeline_functions_edge_cases(self) -> None:
        self.assertEqual(normalize_text("\r\n  A\t\tB  \r\n\r\n  C  "), "A B\nC")
        self.assertEqual(normalize_text("   ...   "), "...")
        self.assertEqual(extract_names_and_topics("   \t\n  ").names, ())
        self.assertEqual(extract_names_and_topics("Today Monday January We They.").names, ())

        res = extract_names_and_topics(
            "Regarding legacy-vault, Clara Santos and Mateo Cruz discussed topic: estate_plan #Family #family."
        )
        self.assertEqual(res.names, ("Clara Santos", "Mateo Cruz"))
        self.assertEqual(res.topics, ("family", "legacy-vault", "estate_plan"))

        self.assertEqual(
            correct_text("teh FAMLIY occured untill tommorow.", corrections={"custom": "ok"}),
            "The FAMILY occurred until tomorrow.",
        )
        self.assertEqual(correct_text("   indented line"), "   Indented line")

        self.assertEqual(diff_text("", ""), "")
        self.assertIn("+New line", diff_text("", "New line"))

        blank = run_entry_pipeline(ImmutableEntry("e0", "Blank", "   \n\t ", "2026-11-29"))
        self.assertEqual((blank.normalized_text, blank.corrected_text, blank.diff), ("", "", ""))


class TestHashChainTamperQA(unittest.TestCase):
    def setUp(self) -> None:
        self.chain = AppendOnlyEntryChain()
        self.chain.append(DiaryEntry("q0", "Genesis", "Initial record.", "2026-11-29", ["genesis"]))
        self.chain.append(LetterOfWishes("q1", "Letter", "Open at 25.", "b_elena", "2035-06-01", "2026-11-29", ["letter"]))
        self.chain.append(DiaryEntry("q2", "Reflection", "Stay kind and curious.", "2026-11-29", ["family"]))

    def test_rejects_invalid_append_type(self) -> None:
        with self.assertRaises(TypeError):
            self.chain.append({"title": "invalid"})  # type: ignore[arg-type]

    def test_tamper_1_payload_mutation(self) -> None:
        blocks = self.chain.entries()
        blocks[0] = replace(blocks[0], entry=DiaryEntry("q0", "Genesis", "HACKED", "2026-11-29", ["genesis"]))
        with self.assertRaises(TamperDetected) as ctx:
            verify_chain(blocks)
        self.assertIn("link #0", str(ctx.exception))

    def test_tamper_2_metadata_and_recipient_mutation(self) -> None:
        blocks = self.chain.entries()
        blocks[1] = replace(
            blocks[1],
            entry=LetterOfWishes("q1", "Letter", "Open at 25.", "b_attacker", "2026-11-30", "2026-11-29", ["letter"]),
        )
        with self.assertRaises(TamperDetected) as ctx:
            verify_chain(blocks)
        self.assertIn("link #1", str(ctx.exception))

    def test_tamper_3_block_deletion_and_reordering(self) -> None:
        blocks = self.chain.entries()
        with self.assertRaises(TamperDetected):
            verify_chain(blocks[1:])
        with self.assertRaises(TamperDetected):
            verify_chain([blocks[2], blocks[1], blocks[0]])

    def test_tamper_4_forged_hash_and_broken_pointer(self) -> None:
        blocks = self.chain.entries()
        forged = "a" * 64
        self.assertNotEqual(forged, compute_block_hash(2, blocks[2].entry, blocks[1].entry_hash))
        blocks[2] = replace(blocks[2], entry_hash=forged)
        with self.assertRaises(TamperDetected):
            verify_chain(blocks)

        blocks = self.chain.entries()
        blocks[0] = replace(blocks[0], previous_hash="1" * 64)
        self.assertNotEqual(blocks[0].previous_hash, GENESIS_HASH)
        with self.assertRaises(TamperDetected):
            verify_chain(blocks)


if __name__ == "__main__":
    unittest.main()

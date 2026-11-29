from dataclasses import FrozenInstanceError, replace
import unittest

from backend.models.diary_models import DiaryEntry, LetterOfWishes
from backend.storage.hash_chain import (
    AppendOnlyEntryChain,
    GENESIS_HASH,
    TamperDetected,
    verify_chain,
)


class TestAppendOnlyHashChain(unittest.TestCase):
    def setUp(self) -> None:
        self.chain = AppendOnlyEntryChain()
        self.e0 = DiaryEntry(
            entry_id="entry_0",
            title="First Memory",
            text="Started building the family legacy vault.",
            entry_date="2026-11-29",
            tags=["genesis", "family"],
        )
        self.e1 = LetterOfWishes(
            entry_id="entry_1",
            title="Letter for Maria",
            text="Keep this family tradition alive.",
            recipient="b_maria",
            release_date="2030-05-14",
            entry_date="2026-11-29",
            tags=["letter"],
        )
        self.e2 = DiaryEntry(
            entry_id="entry_2",
            title="Sunday Dinner",
            text="Everyone gathered around the table.",
            entry_date="2026-11-29",
            tags=["family"],
        )

        self.b0 = self.chain.append(self.e0)
        self.b1 = self.chain.append(self.e1)
        self.b2 = self.chain.append(self.e2)

    def test_append_only_interface_has_no_edit_or_delete(self) -> None:
        for forbidden_method in ("edit", "update", "delete", "remove", "pop", "clear"):
            self.assertFalse(
                hasattr(self.chain, forbidden_method),
                f"AppendOnlyEntryChain must not expose '{forbidden_method}'",
            )
        with self.assertRaises(AttributeError):
            _ = self.chain.__blocks  # type: ignore[attr-defined]
        with self.assertRaises(FrozenInstanceError):
            self.b0.entry_hash = "tampered"  # type: ignore[misc]

    def test_each_entry_stores_previous_hash_and_valid_chain_passes(self) -> None:
        self.assertEqual(self.b0.previous_hash, GENESIS_HASH)
        self.assertEqual(self.b1.previous_hash, self.b0.entry_hash)
        self.assertEqual(self.b2.previous_hash, self.b1.entry_hash)
        self.assertTrue(self.chain.verify())

    def test_detects_changed_entry_and_names_first_broken_link(self) -> None:
        blocks = self.chain.entries()
        # Mutate entry text inside link #1 without updating hashes
        altered_entry = DiaryEntry(
            entry_id="entry_1",
            title="Letter for Maria",
            text="TAMPERED TEXT!",
            entry_date="2026-11-29",
            tags=["letter"],
        )
        blocks[1] = replace(blocks[1], entry=altered_entry)

        with self.assertRaises(TamperDetected) as ctx:
            verify_chain(blocks)

        message = str(ctx.exception)
        self.assertIn("link #1", message)
        self.assertIn("entry_1", message)

    def test_detects_removed_entry_and_names_first_broken_link(self) -> None:
        blocks = self.chain.entries()
        # Remove the middle entry (entry_1), leaving [entry_0, entry_2]
        tampered_blocks = [blocks[0], blocks[2]]

        with self.assertRaises(TamperDetected) as ctx:
            verify_chain(tampered_blocks)

        message = str(ctx.exception)
        self.assertIn("link #1", message)
        self.assertIn("entry_2", message)

    def test_detects_reordered_entry_and_names_first_broken_link(self) -> None:
        blocks = self.chain.entries()
        # Swap link #1 and link #2
        reordered_blocks = [blocks[0], blocks[2], blocks[1]]

        with self.assertRaises(TamperDetected) as ctx:
            verify_chain(reordered_blocks)

        message = str(ctx.exception)
        self.assertIn("link #1", message)
        self.assertIn("entry_2", message)

    def test_detects_broken_previous_hash_pointer(self) -> None:
        blocks = self.chain.entries()
        blocks[2] = replace(blocks[2], previous_hash="f" * 64)

        with self.assertRaises(TamperDetected) as ctx:
            verify_chain(blocks)

        message = str(ctx.exception)
        self.assertIn("link #2", message)
        self.assertIn("entry_2", message)


if __name__ == "__main__":
    unittest.main()
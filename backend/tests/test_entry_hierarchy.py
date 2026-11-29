import unittest
from backend.models.diary_models import (
    AudioMemoryEntry,
    Beneficiary,
    DiaryEntry,
    Entry,
    Grant,
    LetterOfWishes,
    Owner,
    Protocol,
    VaultAccessDeniedError,
)


class TestEntryHierarchyAndPolymorphism(unittest.TestCase):
    def setUp(self) -> None:
        self.diary = DiaryEntry(
            entry_id="e_diary_1",
            title="Sunday Walk",
            text="We walked along the boulevard and talked about family history.",
            entry_date="2026-11-29",
            tags=["family", "reflection"],
            mood="Grateful",
        )
        self.letter = LetterOfWishes(
            entry_id="e_letter_1",
            title="For Your 25th Birthday",
            text="Always stay kind, brave, and true to your values.",
            recipient="b_maria",
            release_date="2030-05-14",
            entry_date="2026-11-29",
            tags=["milestone", "letter"],
        )
        self.audio = AudioMemoryEntry(
            entry_id="e_audio_1",
            title="Lullaby Recording",
            text="Audio transcript of grandmother singing a childhood lullaby.",
            duration_seconds=145,
            entry_date="2026-11-20",
            tags=["audio", "family"],
        )
        self.entries: list[Entry] = [self.diary, self.letter, self.audio]

    def test_base_entry_cannot_be_instantiated_directly(self) -> None:
        with self.assertRaises(TypeError):
            Entry(entry_id="bad", title="Abstract", text="Should fail")  # type: ignore[abstract]

    def test_common_attributes_date_text_and_tags(self) -> None:
        for item in self.entries:
            self.assertIsInstance(item, Entry)
            self.assertTrue(len(item.date) > 0)
            self.assertTrue(len(item.text) > 0)
            self.assertIsInstance(item.tags, list)
            self.assertGreater(len(item.tags), 0)

    def test_letter_stores_release_date_and_recipient(self) -> None:
        self.assertEqual(self.letter.recipient, "b_maria")
        self.assertEqual(self.letter.release_date, "2030-05-14")

    def test_polymorphic_methods_work_without_type_checking(self) -> None:
        """Calls describe(), summarize(), and is_readable() uniformly across all Entry subtypes."""
        descriptions = [entry.describe() for entry in self.entries]
        summaries = [entry.summarize(max_length=40) for entry in self.entries]
        readability_today = [
            entry.is_readable(current_date="2026-11-29", requester_id="b_maria")
            for entry in self.entries
        ]

        self.assertIn("Diary Entry 'Sunday Walk'", descriptions[0])
        self.assertIn("Letter of Wishes 'For Your 25th Birthday' for b_maria", descriptions[1])
        self.assertIn("Audio Memory 'Lullaby Recording' (145s", descriptions[2])

        for summary in summaries:
            self.assertIsInstance(summary, str)
            self.assertGreater(len(summary), 5)

        # Diary and Audio are readable today; Letter is locked until 2030-05-14
        self.assertEqual(readability_today, [True, False, True])

        # Once release_date arrives, Letter becomes readable for the intended recipient
        self.assertTrue(self.letter.is_readable(current_date="2030-05-14", requester_id="b_maria"))
        # Still unreadable for a different recipient even on release_date
        self.assertFalse(self.letter.is_readable(current_date="2030-05-14", requester_id="b_other"))

    def test_vault_enforces_polymorphic_letter_release_date(self) -> None:
        owner = Owner(owner_id="o1", name="Juan", email="juan@example.com")
        vault = owner.create_vault(vault_id="v1", state="MEMORIAL")
        vault.add_entry(owner, self.diary)
        vault.add_entry(owner, self.letter)

        protocol = Protocol(
            protocol_id="p_all",
            name="Full Memorial Access",
            required_state="MEMORIAL",
            grants=[Grant(grant_id="g1", target_type="ALL", target_value="*", allowed=True)],
        )
        maria = Beneficiary(beneficiary_id="b_maria", name="Maria", role="ASKER", protocol=protocol)

        # Before release_date: Diary is readable, Letter raises VaultAccessDeniedError
        self.assertEqual(vault.read_entry(maria, "e_diary_1", current_date="2026-11-29").title, "Sunday Walk")
        with self.assertRaises(VaultAccessDeniedError):
            vault.read_entry(maria, "e_letter_1", current_date="2026-11-29")

        # On/after release_date: Both are readable
        accessible = vault.list_accessible_entries(maria, current_date="2030-05-14")
        self.assertEqual(len(accessible), 2)


if __name__ == "__main__":
    unittest.main()
import unittest
from backend.prolog.prolog_engine import VaultPrologEngine


class TestPrologAccessRules(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = VaultPrologEngine()

    def test_prolog_file_loads_without_errors_from_main_program(self) -> None:
        self.assertEqual(self.engine.vault_state, "normal")
        self.assertIn("maria", self.engine.people)
        self.assertIn("e_grad", self.engine.entries)
        self.assertGreaterEqual(len(self.engine.grants), 5)

    def test_person_with_no_protocol_is_denied_everything(self) -> None:
        for entry_id in self.engine.entries:
            self.assertEqual(self.engine.effective_access("visitor_ben", entry_id), "none")
            self.assertFalse(self.engine.can_access("visitor_ben", entry_id, "existence"))
            self.assertFalse(self.engine.can_access("visitor_ben", entry_id, "summary"))
            self.assertFalse(self.engine.can_access("visitor_ben", entry_id, "full"))
            self.assertEqual(self.engine.view_entry("visitor_ben", entry_id), {"access": "none"})

    def test_rules_distinguish_existence_summary_and_full_access(self) -> None:
        # 1. Existence-only access (carlos on e_grad via proto_trustee_normal)
        self.assertTrue(self.engine.can_access("carlos", "e_grad", "existence"))
        self.assertFalse(self.engine.can_access("carlos", "e_grad", "summary"))
        self.assertFalse(self.engine.can_access("carlos", "e_grad", "full"))
        self.assertEqual(
            self.engine.view_entry("carlos", "e_grad"),
            {"access": "existence", "entry_id": "e_grad"},
        )

        # 2. Summary-level access (maria on e_will: allowed summary, denied full)
        self.assertTrue(self.engine.can_access("maria", "e_will", "existence"))
        self.assertTrue(self.engine.can_access("maria", "e_will", "summary"))
        self.assertFalse(self.engine.can_access("maria", "e_will", "full"))
        view_summary = self.engine.view_entry("maria", "e_will")
        self.assertEqual(view_summary["access"], "summary")
        self.assertIn("summary", view_summary)
        self.assertNotIn("full_text", view_summary)

        # 3. Full-level access (maria on e_grad via tag 'family')
        self.assertTrue(self.engine.can_access("maria", "e_grad", "existence"))
        self.assertTrue(self.engine.can_access("maria", "e_grad", "summary"))
        self.assertTrue(self.engine.can_access("maria", "e_grad", "full"))
        view_full = self.engine.view_entry("maria", "e_grad")
        self.assertEqual(view_full["access"], "full")
        self.assertIn("full_text", view_full)

    def test_access_test_table_rows(self) -> None:
        """
        Verifies 8 rows of the Access Test Table covering state transitions,
        default-deny, no-protocol users, and the three access tiers.
        """
        access_test_table = [
            # (vault_state, person_id, entry_id, expected_effective_level)
            ("normal", "visitor_ben", "e_grad", "none"),     # Row 1: No protocol -> denied everything
            ("normal", "visitor_ben", "e_will", "none"),     # Row 2: No protocol on sealed entry -> none
            ("normal", "carlos", "e_grad", "existence"),     # Row 3: Trustee gets existence only
            ("normal", "carlos", "e_will", "existence"),     # Row 4: Trustee gets existence on sealed entry
            ("normal", "maria", "e_will", "summary"),        # Row 5: Family gets summary (full denied)
            ("normal", "maria", "e_grad", "full"),           # Row 6: Family gets full via 'family' tag
            ("normal", "elena", "e_will", "none"),           # Row 7: Executor denied during 'normal' state
            ("memorial", "elena", "e_will", "full"),         # Row 8: Executor gets full when 'memorial' triggers
        ]

        for state, person_id, entry_id, expected_level in access_test_table:
            with self.subTest(state=state, person=person_id, entry=entry_id):
                self.engine.set_vault_state(state)
                actual_level = self.engine.effective_access(person_id, entry_id)
                self.assertEqual(actual_level, expected_level)


if __name__ == "__main__":
    unittest.main()
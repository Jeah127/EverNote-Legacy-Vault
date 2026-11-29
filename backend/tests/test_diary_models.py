import unittest
from backend.models.diary_models import (
    Beneficiary,
    DiaryEntry,
    Grant,
    Owner,
    Protocol,
    VaultAccessDeniedError,
)


class TestDiaryModels(unittest.TestCase):
    def setUp(self) -> None:
        self.owner = Owner(owner_id="owner_1", name="Juan", email="juan@example.com")
        self.vault = self.owner.create_vault(vault_id="vault_1", state="NORMAL")

        self.entry_1 = DiaryEntry(
            entry_id="entry_01",
            title="Graduation Day",
            content="So proud of you today.",
            tags=["family", "milestone"],
        )
        self.entry_2 = DiaryEntry(
            entry_id="entry_02",
            title="Private Medical Note",
            content="Confidential health checkup details.",
            tags=["medical"],
            sensitivity="SEALED",
        )
        self.vault.add_entry(self.owner, self.entry_1)
        self.vault.add_entry(self.owner, self.entry_2)

    def test_vault_encapsulation_blocks_direct_attribute_access(self) -> None:
        with self.assertRaises(AttributeError):
            _ = self.vault.__entries
        with self.assertRaises(AttributeError):
            _ = self.vault.entries

    def test_owner_can_read_all_own_entries(self) -> None:
        entries = self.vault.list_accessible_entries(self.owner)
        self.assertEqual(len(entries), 2)
        self.assertEqual(self.vault.read_entry(self.owner, "entry_02").title, "Private Medical Note")

    def test_beneficiary_protocol_and_grants_composition(self) -> None:
        allow_family = Grant(grant_id="g1", target_type="TAG", target_value="family", allowed=True)
        deny_entry_2 = Grant(grant_id="g2", target_type="ENTRY", target_value="entry_02", allowed=False)

        protocol = Protocol(protocol_id="p1", name="Normal Family Access", required_state="NORMAL")
        protocol.add_grant(allow_family)
        protocol.add_grant(deny_entry_2)

        maria = Beneficiary(beneficiary_id="b1", name="Maria", role="ASKER", relation="Daughter")
        maria.assign_protocol(protocol)
        self.owner.add_beneficiary(maria)

        self.assertIs(maria.get_protocol(), protocol)
        self.assertEqual(len(protocol.get_grants()), 2)
        self.assertEqual(self.vault.read_entry(maria, "entry_01").title, "Graduation Day")

        with self.assertRaises(VaultAccessDeniedError):
            self.vault.read_entry(maria, "entry_02")

    def test_protocol_state_enforcement(self) -> None:
        grant_all = Grant(grant_id="g_mem", target_type="ALL", target_value="*", allowed=True)
        memorial_protocol = Protocol(
            protocol_id="p_mem",
            name="Memorial Unlock",
            required_state="MEMORIAL",
            grants=[grant_all],
        )
        carlos = Beneficiary(beneficiary_id="b2", name="Carlos", role="TRUSTEE", protocol=memorial_protocol)

        with self.assertRaises(VaultAccessDeniedError):
            self.vault.read_entry(carlos, "entry_01")

        self.vault.set_state(self.owner, "MEMORIAL")
        accessible = self.vault.list_accessible_entries(carlos)
        self.assertEqual(len(accessible), 2)

    def test_unauthorized_owner_cannot_mutate_vault(self) -> None:
        intruder = Owner(owner_id="owner_999", name="Intruder", email="bad@example.com")
        with self.assertRaises(VaultAccessDeniedError):
            self.vault.set_state(intruder, "MEMORIAL")
        with self.assertRaises(VaultAccessDeniedError):
            self.vault.read_entry(intruder, "entry_01")


if __name__ == "__main__":
    unittest.main()
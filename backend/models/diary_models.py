from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


class VaultAccessDeniedError(PermissionError):
    """Raised when an unauthorized user or protocol attempts to access vault contents."""


@dataclass(frozen=True)
class DiaryEntry:
    """Immutable representation of a single memory/diary entry stored in a Vault."""
    entry_id: str
    title: str
    content: str
    tags: List[str] = field(default_factory=list)
    sensitivity: str = "MEDIUM"
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class Grant:
    """Represents a specific permission rule granted within a Protocol."""

    def __init__(
        self,
        grant_id: str,
        target_type: str,
        target_value: str,
        action: str = "READ_MEMORIES",
        allowed: bool = True,
        condition: Optional[str] = None,
    ) -> None:
        if target_type not in {"ALL", "TAG", "ENTRY"}:
            raise ValueError(f"Invalid target_type: {target_type}")
        self.grant_id = grant_id
        self.target_type = target_type
        self.target_value = target_value
        self.action = action
        self.allowed = allowed
        self.condition = condition

    def permits(self, entry: DiaryEntry, action: str = "READ_MEMORIES") -> bool:
        if self.action != action:
            return False
        if self.target_type == "ALL":
            return self.allowed
        if self.target_type == "ENTRY" and self.target_value == entry.entry_id:
            return self.allowed
        if self.target_type == "TAG" and self.target_value in entry.tags:
            return self.allowed
        return False


class Protocol:
    """Defines lifecycle state permissions and holds a collection of Grants for a Beneficiary."""

    VALID_STATES = {"NORMAL", "CHECKIN_OVERDUE", "EMERGENCY", "MEMORIAL"}

    def __init__(
        self,
        protocol_id: str,
        name: str,
        required_state: str = "NORMAL",
        grants: Optional[List[Grant]] = None,
    ) -> None:
        if required_state not in self.VALID_STATES:
            raise ValueError(f"Invalid protocol state: {required_state}")
        self.protocol_id = protocol_id
        self.name = name
        self.required_state = required_state
        self.__grants: List[Grant] = list(grants) if grants else []

    def add_grant(self, grant: Grant) -> None:
        if not isinstance(grant, Grant):
            raise TypeError("Expected a Grant instance.")
        self.__grants.append(grant)

    def remove_grant(self, grant_id: str) -> bool:
        initial_len = len(self.__grants)
        self.__grants = [g for g in self.__grants if g.grant_id != grant_id]
        return len(self.__grants) < initial_len

    def get_grants(self) -> List[Grant]:
        return list(self.__grants)

    def is_authorized(self, entry: DiaryEntry, vault_state: str, action: str = "READ_MEMORIES") -> bool:
        if vault_state != self.required_state:
            return False

        matching_grants = [
            g for g in self.__grants
            if g.action == action and (
                g.target_type == "ALL"
                or (g.target_type == "ENTRY" and g.target_value == entry.entry_id)
                or (g.target_type == "TAG" and g.target_value in entry.tags)
            )
        ]
        if not matching_grants:
            return False
        if any(not g.allowed for g in matching_grants):
            return False
        return any(g.allowed for g in matching_grants)


class Beneficiary:
    """Represents a family member or trustee who holds a Protocol governing vault access."""

    def __init__(
        self,
        beneficiary_id: str,
        name: str,
        role: str = "ASKER",
        relation: str = "",
        protocol: Optional[Protocol] = None,
    ) -> None:
        if role not in {"ASKER", "TRUSTEE", "EXECUTOR"}:
            raise ValueError(f"Invalid beneficiary role: {role}")
        self.beneficiary_id = beneficiary_id
        self.name = name
        self.role = role
        self.relation = relation
        self.__protocol: Optional[Protocol] = protocol

    def assign_protocol(self, protocol: Protocol) -> None:
        if not isinstance(protocol, Protocol):
            raise TypeError("Expected a Protocol instance.")
        self.__protocol = protocol

    def get_protocol(self) -> Optional[Protocol]:
        return self.__protocol


class Vault:
    """Encapsulated legacy vault. Outside code cannot read entries directly."""

    def __init__(self, vault_id: str, owner_id: str, state: str = "NORMAL") -> None:
        if state not in Protocol.VALID_STATES:
            raise ValueError(f"Invalid vault state: {state}")
        self.vault_id = vault_id
        self.__owner_id = owner_id
        self.__state = state
        self.__entries: Dict[str, DiaryEntry] = {}

    @property
    def state(self) -> str:
        return self.__state

    def set_state(self, requester: "Owner", new_state: str) -> None:
        if not isinstance(requester, Owner) or requester.owner_id != self.__owner_id:
            raise VaultAccessDeniedError("Only the Vault Owner can change vault state.")
        if new_state not in Protocol.VALID_STATES:
            raise ValueError(f"Invalid vault state: {new_state}")
        self.__state = new_state

    def add_entry(self, requester: "Owner", entry: DiaryEntry) -> None:
        if not isinstance(requester, Owner) or requester.owner_id != self.__owner_id:
            raise VaultAccessDeniedError("Only the Vault Owner can add entries.")
        self.__entries[entry.entry_id] = entry

    def entry_count(self) -> int:
        return len(self.__entries)

    def read_entry(self, requester: "Owner | Beneficiary", entry_id: str) -> DiaryEntry:
        if entry_id not in self.__entries:
            raise KeyError(f"Entry '{entry_id}' not found in vault.")
        entry = self.__entries[entry_id]

        if isinstance(requester, Owner):
            if requester.owner_id != self.__owner_id:
                raise VaultAccessDeniedError("Owner ID does not match this vault.")
            return entry

        if isinstance(requester, Beneficiary):
            protocol = requester.get_protocol()
            if protocol is None:
                raise VaultAccessDeniedError(f"Beneficiary '{requester.name}' has no assigned protocol.")
            if not protocol.is_authorized(entry, self.__state, action="READ_MEMORIES"):
                raise VaultAccessDeniedError(
                    f"Access denied for beneficiary '{requester.name}' on entry '{entry_id}'."
                )
            return entry

        raise VaultAccessDeniedError("Invalid requester type.")

    def list_accessible_entries(self, requester: "Owner | Beneficiary") -> List[DiaryEntry]:
        accessible: List[DiaryEntry] = []
        for entry_id in self.__entries:
            try:
                accessible.append(self.read_entry(requester, entry_id))
            except VaultAccessDeniedError:
                continue
        return accessible


class Owner:
    """Represents the Vault Owner who creates memories and manages beneficiaries/protocols."""

    def __init__(self, owner_id: str, name: str, email: str) -> None:
        self.owner_id = owner_id
        self.name = name
        self.email = email
        self.__vault: Optional[Vault] = None
        self.__beneficiaries: Dict[str, Beneficiary] = {}

    def create_vault(self, vault_id: str, state: str = "NORMAL") -> Vault:
        self.__vault = Vault(vault_id=vault_id, owner_id=self.owner_id, state=state)
        return self.__vault

    def get_vault(self) -> Optional[Vault]:
        return self.__vault

    def add_beneficiary(self, beneficiary: Beneficiary) -> None:
        if not isinstance(beneficiary, Beneficiary):
            raise TypeError("Expected a Beneficiary instance.")
        self.__beneficiaries[beneficiary.beneficiary_id] = beneficiary

    def get_beneficiaries(self) -> List[Beneficiary]:
        return list(self.__beneficiaries.values())
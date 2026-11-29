from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import date, datetime, timezone
from typing import Dict, List, Optional


class VaultAccessDeniedError(PermissionError):
    """Raised when an unauthorized user or protocol attempts to access vault contents."""


class Entry(ABC):
    """Abstract base class for all vault entries supporting polymorphic operations."""

    def __init__(
        self,
        entry_id: str,
        title: str,
        text: str = "",
        entry_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
        sensitivity: str = "MEDIUM",
        content: Optional[str] = None,  # Backward-compatible alias for text
    ) -> None:
        resolved_text = content if content is not None and text == "" else text
        self.entry_id = entry_id
        self.title = title
        self.text = resolved_text
        self.date = entry_date or datetime.now(timezone.utc).date().isoformat()
        self.tags: List[str] = list(tags) if tags else []
        self.sensitivity = sensitivity

    @property
    def content(self) -> str:
        """Alias for `text` to preserve compatibility with existing vault consumers."""
        return self.text

    @abstractmethod
    def describe(self) -> str:
        """Returns a formatted description tailored to the concrete entry subtype."""

    def summarize(self, max_length: int = 80) -> str:
        """Returns a concise summary of the entry text."""
        clean_text = " ".join(self.text.split())
        if len(clean_text) <= max_length:
            return f"[{self.title}] {clean_text}"
        return f"[{self.title}] {clean_text[: max_length - 3].rstrip()}..."

    @abstractmethod
    def is_readable(self, current_date: Optional[str] = None, requester_id: Optional[str] = None) -> bool:
        """Polymorphic readability check without requiring callers to inspect entry subtype."""


class DiaryEntry(Entry):
    """Standard personal diary or memory entry."""

    def __init__(
        self,
        entry_id: str,
        title: str,
        text: str = "",
        entry_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
        sensitivity: str = "MEDIUM",
        mood: Optional[str] = None,
        content: Optional[str] = None,
    ) -> None:
        super().__init__(
            entry_id=entry_id,
            title=title,
            text=text,
            entry_date=entry_date,
            tags=tags,
            sensitivity=sensitivity,
            content=content,
        )
        self.mood = mood

    def describe(self) -> str:
        mood_info = f" | Mood: {self.mood}" if self.mood else ""
        tag_info = f" | Tags: {', '.join(self.tags)}" if self.tags else ""
        return f"Diary Entry '{self.title}' ({self.date}){mood_info}{tag_info}"

    def is_readable(self, current_date: Optional[str] = None, requester_id: Optional[str] = None) -> bool:
        return True


class LetterOfWishes(Entry):
    """Sealed letter addressed to a specific recipient with a scheduled release date."""

    def __init__(
        self,
        entry_id: str,
        title: str,
        text: str,
        recipient: str,
        release_date: str,
        entry_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
        sensitivity: str = "SEALED",
    ) -> None:
        super().__init__(
            entry_id=entry_id,
            title=title,
            text=text,
            entry_date=entry_date,
            tags=tags,
            sensitivity=sensitivity,
        )
        self.recipient = recipient
        self.release_date = release_date

    def describe(self) -> str:
        return (
            f"Letter of Wishes '{self.title}' for {self.recipient} "
            f"(Written: {self.date}, Releases: {self.release_date})"
        )

    def summarize(self, max_length: int = 80) -> str:
        base_summary = super().summarize(max_length=max_length)
        return f"{base_summary} [To: {self.recipient} | Release: {self.release_date}]"

    def is_readable(self, current_date: Optional[str] = None, requester_id: Optional[str] = None) -> bool:
        today_str = current_date or date.today().isoformat()
        date_reached = today_str >= self.release_date
        if requester_id is not None and requester_id != self.recipient:
            return False
        return date_reached


class AudioMemoryEntry(Entry):
    """Transcribed voice/audio memory entry with duration metadata."""

    def __init__(
        self,
        entry_id: str,
        title: str,
        text: str,
        duration_seconds: int,
        entry_date: Optional[str] = None,
        tags: Optional[List[str]] = None,
        sensitivity: str = "MEDIUM",
    ) -> None:
        super().__init__(
            entry_id=entry_id,
            title=title,
            text=text,
            entry_date=entry_date,
            tags=tags,
            sensitivity=sensitivity,
        )
        self.duration_seconds = duration_seconds

    def describe(self) -> str:
        return f"Audio Memory '{self.title}' ({self.duration_seconds}s, recorded {self.date})"

    def is_readable(self, current_date: Optional[str] = None, requester_id: Optional[str] = None) -> bool:
        return self.duration_seconds > 0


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

    def permits(self, entry: Entry, action: str = "READ_MEMORIES") -> bool:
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

    def is_authorized(self, entry: Entry, vault_state: str, action: str = "READ_MEMORIES") -> bool:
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
        self.__entries: Dict[str, Entry] = {}

    @property
    def state(self) -> str:
        return self.__state

    def set_state(self, requester: "Owner", new_state: str) -> None:
        if not isinstance(requester, Owner) or requester.owner_id != self.__owner_id:
            raise VaultAccessDeniedError("Only the Vault Owner can change vault state.")
        if new_state not in Protocol.VALID_STATES:
            raise ValueError(f"Invalid vault state: {new_state}")
        self.__state = new_state

    def add_entry(self, requester: "Owner", entry: Entry) -> None:
        if not isinstance(requester, Owner) or requester.owner_id != self.__owner_id:
            raise VaultAccessDeniedError("Only the Vault Owner can add entries.")
        if not isinstance(entry, Entry):
            raise TypeError("Expected an Entry subclass instance.")
        self.__entries[entry.entry_id] = entry

    def entry_count(self) -> int:
        return len(self.__entries)

    def read_entry(
        self,
        requester: "Owner | Beneficiary",
        entry_id: str,
        current_date: Optional[str] = None,
    ) -> Entry:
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
            # Polymorphic readability check (works for DiaryEntry, LetterOfWishes, AudioMemoryEntry, etc.)
            if not entry.is_readable(current_date=current_date, requester_id=requester.beneficiary_id):
                raise VaultAccessDeniedError(
                    f"Entry '{entry_id}' is not yet readable for beneficiary '{requester.name}'."
                )
            return entry

        raise VaultAccessDeniedError("Invalid requester type.")

    def list_accessible_entries(
        self,
        requester: "Owner | Beneficiary",
        current_date: Optional[str] = None,
    ) -> List[Entry]:
        accessible: List[Entry] = []
        for entry_id in self.__entries:
            try:
                accessible.append(self.read_entry(requester, entry_id, current_date=current_date))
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
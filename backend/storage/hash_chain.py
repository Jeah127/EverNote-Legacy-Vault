from __future__ import annotations
from dataclasses import dataclass
import hashlib
import json
from typing import List, Sequence

from backend.models.diary_models import Entry


GENESIS_HASH = "0" * 64


class TamperDetected(Exception):
    """Raised when an entry or hash link in the append-only chain has been altered, removed, or reordered."""


@dataclass(frozen=True)
class ChainBlock:
    """Immutable block wrapping an Entry alongside its cryptographic chain link."""
    index: int
    entry: Entry
    previous_hash: str
    entry_hash: str


def compute_block_hash(index: int, entry: Entry, previous_hash: str) -> str:
    """Computes a deterministic SHA-256 digest over the block index, entry payload, and previous hash."""
    payload = {
        "index": index,
        "entry_id": entry.entry_id,
        "entry_type": type(entry).__name__,
        "title": entry.title,
        "text": entry.text,
        "date": entry.date,
        "tags": list(entry.tags),
        "sensitivity": entry.sensitivity,
        "recipient": getattr(entry, "recipient", None),
        "release_date": getattr(entry, "release_date", None),
        "duration_seconds": getattr(entry, "duration_seconds", None),
        "mood": getattr(entry, "mood", None),
        "previous_hash": previous_hash,
    }
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def verify_chain(blocks: Sequence[ChainBlock]) -> bool:
    """
    Walks a sequence of ChainBlocks from index 0 and raises TamperDetected
    naming the first broken link if any entry was modified, removed, or reordered.
    """
    expected_prev_hash = GENESIS_HASH

    for expected_index, block in enumerate(blocks):
        link_label = f"link #{expected_index} (entry_id='{block.entry.entry_id}')"

        if block.index != expected_index:
            raise TamperDetected(
                f"Tamper detected at {link_label}: expected chain index {expected_index}, "
                f"found index {block.index} (entry removed or reordered)."
            )

        if block.previous_hash != expected_prev_hash:
            raise TamperDetected(
                f"Tamper detected at {link_label}: previous_hash mismatch "
                f"(broken chain link due to removal, reordering, or link alteration)."
            )

        recalculated_hash = compute_block_hash(
            index=expected_index,
            entry=block.entry,
            previous_hash=expected_prev_hash,
        )
        if block.entry_hash != recalculated_hash:
            raise TamperDetected(
                f"Tamper detected at {link_label}: entry hash mismatch "
                f"(entry contents or metadata were altered)."
            )

        expected_prev_hash = block.entry_hash

    return True


class AppendOnlyEntryChain:
    """
    Append-only entry store where entries can only be added, never edited or deleted.
    Each appended entry records the SHA-256 hash of the preceding block.
    """

    def __init__(self) -> None:
        self.__blocks: List[ChainBlock] = []

    def append(self, entry: Entry) -> ChainBlock:
        if not isinstance(entry, Entry):
            raise TypeError("Only Entry instances can be appended to the chain.")

        index = len(self.__blocks)
        previous_hash = self.__blocks[-1].entry_hash if self.__blocks else GENESIS_HASH
        entry_hash = compute_block_hash(index=index, entry=entry, previous_hash=previous_hash)

        block = ChainBlock(
            index=index,
            entry=entry,
            previous_hash=previous_hash,
            entry_hash=entry_hash,
        )
        self.__blocks.append(block)
        return block

    def entries(self) -> List[ChainBlock]:
        """Returns a shallow copy of the chain blocks so external code cannot mutate internal storage."""
        return list(self.__blocks)

    def __len__(self) -> int:
        return len(self.__blocks)

    def verify(self) -> bool:
        """Verifies the integrity of the internal append-only chain."""
        return verify_chain(self.__blocks)
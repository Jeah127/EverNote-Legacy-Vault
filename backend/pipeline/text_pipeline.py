from __future__ import annotations
from dataclasses import dataclass
from difflib import unified_diff
import re
from typing import Dict, Mapping, Optional, Tuple


DEFAULT_CORRECTIONS: Mapping[str, str] = {
    "teh": "the",
    "recieve": "receive",
    "seperate": "separate",
    "definately": "definitely",
    "occured": "occurred",
    "untill": "until",
    "alot": "a lot",
    "tommorow": "tomorrow",
    "remmember": "remember",
    "famliy": "family",
}

STOP_WORDS = frozenset({
    "The", "This", "That", "These", "Those", "We", "I", "You", "He", "She",
    "It", "They", "My", "Our", "Your", "His", "Her", "Their", "A", "An",
    "In", "On", "At", "To", "For", "From", "With", "And", "But", "Or",
    "If", "When", "While", "After", "Before", "About", "Regarding", "Today", "Yesterday", "Tomorrow",
    "Later", "Soon", "Now", "Then", "Here", "There",
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
    "January", "February", "March", "April", "May", "June", "July", "August",
    "September", "October", "November", "December",
})


@dataclass(frozen=True)
class ImmutableEntry:
    """Immutable value object representing a vault entry passed into the pipeline."""
    entry_id: str
    title: str
    text: str
    date: str
    tags: Tuple[str, ...] = ()


@dataclass(frozen=True)
class ExtractedEntities:
    """Immutable container for extracted names and topics."""
    names: Tuple[str, ...]
    topics: Tuple[str, ...]


@dataclass(frozen=True)
class PipelineResult:
    """Immutable output produced by running the pure text processing pipeline."""
    original_entry: ImmutableEntry
    normalized_text: str
    extracted: ExtractedEntities
    corrected_text: str
    diff: str


def normalize_text(text: str) -> str:
    """Pure function: trims outer whitespace and collapses internal runs of spaces/tabs."""
    if not text:
        return ""
    lines = [re.sub(r"[ \t]+", " ", line.strip()) for line in text.splitlines()]
    non_empty_lines = [line for line in lines if line]
    return "\n".join(non_empty_lines)


def extract_names_and_topics(text: str) -> ExtractedEntities:
    """Pure function: deterministically extracts unique proper names and topics without shared state."""
    if not text or not text.strip():
        return ExtractedEntities(names=(), topics=())

    # Extract multi-word or single capitalized proper names, ignoring hashtags (#Family)
    raw_name_matches = re.findall(r"(?<!#)\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", text)
    seen_names: list[str] = []
    for candidate in raw_name_matches:
        tokens = candidate.split()
        while tokens and tokens[0] in STOP_WORDS:
            tokens.pop(0)
        cleaned = " ".join(tokens)
        if cleaned and cleaned not in seen_names:
            seen_names.append(cleaned)

    # Extract explicit hashtags (#family) and keyword topics (topic: legacy / about graduation)
    seen_topics: list[str] = []
    for tag in re.findall(r"#([A-Za-z0-9_-]+)", text):
        normalized_tag = tag.lower()
        if normalized_tag not in seen_topics:
            seen_topics.append(normalized_tag)

    for kw in re.findall(r"\b(?:topic|about|regarding)\s*[:\-]?\s*([A-Za-z][A-Za-z0-9_-]{2,})", text, flags=re.IGNORECASE):
        normalized_kw = kw.lower()
        if normalized_kw not in seen_topics:
            seen_topics.append(normalized_kw)

    return ExtractedEntities(
        names=tuple(seen_names),
        topics=tuple(seen_topics),
    )


def correct_text(text: str, corrections: Optional[Mapping[str, str]] = None) -> str:
    """Pure function: applies deterministic spelling fixes and sentence capitalization, returning a new string."""
    if not text:
        return ""

    lookup: Dict[str, str] = dict(DEFAULT_CORRECTIONS)
    if corrections:
        for k, v in corrections.items():
            lookup[k.lower()] = v

    def _replace_word(match: re.Match[str]) -> str:
        word = match.group(0)
        replacement = lookup.get(word.lower())
        if replacement is None:
            return word
        if word.isupper():
            return replacement.upper()
        if word[0].isupper():
            return replacement.capitalize()
        return replacement

    fixed = re.sub(r"\b[A-Za-z]+\b", _replace_word, text)

    capitalized_lines: list[str] = []
    for line in fixed.splitlines():
        match = re.search(r"[a-z]", line)
        if match and (match.start() == 0 or line[: match.start()].strip() == ""):
            idx = match.start()
            line = line[:idx] + line[idx].upper() + line[idx + 1 :]
        capitalized_lines.append(line)

    return "\n".join(capitalized_lines)


def diff_text(original: str, corrected: str) -> str:
    """Pure function: produces a clear unified diff between original and corrected text."""
    if original == corrected:
        return ""
    original_lines = original.splitlines(keepends=True)
    corrected_lines = corrected.splitlines(keepends=True)
    diff_lines = list(
        unified_diff(
            original_lines,
            corrected_lines,
            fromfile="original",
            tofile="corrected",
            lineterm="",
        )
    )
    return "\n".join(diff_lines)


def run_entry_pipeline(
    entry: ImmutableEntry,
    corrections: Optional[Mapping[str, str]] = None,
) -> PipelineResult:
    """Composes the pure functions over an ImmutableEntry and returns a new PipelineResult."""
    normalized = normalize_text(entry.text)
    entities = extract_names_and_topics(normalized)
    corrected = correct_text(normalized, corrections=corrections)
    text_diff = diff_text(normalized, corrected)

    return PipelineResult(
        original_entry=entry,
        normalized_text=normalized,
        extracted=entities,
        corrected_text=corrected,
        diff=text_diff,
    )
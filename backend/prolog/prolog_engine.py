from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import re
import shutil
import subprocess
from typing import Dict, List, Optional, Set, Tuple


LEVEL_RANK: Dict[str, int] = {
    "none": 0,
    "existence": 1,
    "summary": 2,
    "full": 3,
}


class PrologSyntaxLoadError(SyntaxError):
    """Raised when the Prolog knowledge base has syntax or structural errors."""


@dataclass(frozen=True)
class PrologEntryFact:
    entry_id: str
    title: str
    summary: str
    full_text: str
    sensitivity: str


@dataclass(frozen=True)
class PrologGrantFact:
    protocol_id: str
    target_type: str
    target_value: str
    access_level: str
    effect: str


class VaultPrologEngine:
    """
    Loads `vault_access.pl` from the main program, validates fact/rule structure,
    and evaluates default-deny access rules across `existence`, `summary`, and `full` levels.
    If SWI-Prolog (`swipl`) is installed on the host, it also validates syntax natively.
    """

    def __init__(self, pl_path: Optional[Path] = None) -> None:
        default_path = Path(__file__).resolve().parent / "vault_access.pl"
        self.pl_path = Path(pl_path) if pl_path else default_path
        if not self.pl_path.exists():
            raise FileNotFoundError(f"Prolog knowledge base not found: {self.pl_path}")

        self.vault_state: str = "normal"
        self.people: Dict[str, Tuple[str, str]] = {}
        self.protocols: Dict[str, Tuple[str, str]] = {}
        self.assigned_protocols: Dict[str, List[str]] = {}
        self.entries: Dict[str, PrologEntryFact] = {}
        self.entry_tags: Dict[str, Set[str]] = {}
        self.grants: List[PrologGrantFact] = []
        self.rules_loaded: Set[str] = set()

        self._load_knowledge_base()

    @staticmethod
    def _split_args(arg_str: str) -> List[str]:
        parts: List[str] = []
        current: List[str] = []
        in_quotes = False
        for ch in arg_str:
            if ch == "'":
                in_quotes = not in_quotes
                current.append(ch)
            elif ch == "," and not in_quotes:
                parts.append("".join(current).strip())
                current = []
            else:
                current.append(ch)
        if current:
            parts.append("".join(current).strip())
        return [p.strip("'") for p in parts]

    def _load_knowledge_base(self) -> None:
        raw_text = self.pl_path.read_text(encoding="utf-8")

        # Validate balanced parentheses across non-comment lines
        cleaned_lines: List[str] = []
        for line in raw_text.splitlines():
            stripped = line.split("%", 1)[0].strip()
            if stripped:
                cleaned_lines.append(stripped)
        joined = " ".join(cleaned_lines)
        if joined.count("(") != joined.count(")"):
            raise PrologSyntaxLoadError(f"Unbalanced parentheses in {self.pl_path}")

        # Optional native SWI-Prolog syntax/load check when swipl is available
        swipl_bin = shutil.which("swipl")
        if swipl_bin:
            proc = subprocess.run(
                [swipl_bin, "-q", "-s", str(self.pl_path), "-g", "halt", "-t", "halt(1)"],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                raise PrologSyntaxLoadError(f"SWI-Prolog failed to load {self.pl_path}: {proc.stderr}")

        # Parse ground facts from the .pl file
        fact_pattern = re.compile(r"^([a-z_]+)\((.+)\)\.$")
        rule_pattern = re.compile(r"^([a-z_]+)\(.*\)\s*:-")

        for line in cleaned_lines:
            if line.startswith(":-"):
                continue
            rule_match = rule_pattern.match(line)
            if rule_match:
                self.rules_loaded.add(rule_match.group(1))
                continue

            fact_match = fact_pattern.match(line)
            if not fact_match:
                continue

            pred, raw_args = fact_match.group(1), fact_match.group(2)
            args = self._split_args(raw_args)

            if pred == "vault_state" and len(args) == 1:
                self.vault_state = args[0]
            elif pred == "person" and len(args) == 3:
                self.people[args[0]] = (args[1], args[2])
            elif pred == "protocol" and len(args) == 3:
                self.protocols[args[0]] = (args[1], args[2])
            elif pred == "assigned_protocol" and len(args) == 2:
                self.assigned_protocols.setdefault(args[0], []).append(args[1])
            elif pred == "entry" and len(args) == 5:
                self.entries[args[0]] = PrologEntryFact(
                    entry_id=args[0],
                    title=args[1],
                    summary=args[2],
                    full_text=args[3],
                    sensitivity=args[4],
                )
            elif pred == "entry_tag" and len(args) == 2:
                self.entry_tags.setdefault(args[0], set()).add(args[1])
            elif pred == "grant" and len(args) == 5:
                self.grants.append(
                    PrologGrantFact(
                        protocol_id=args[0],
                        target_type=args[1],
                        target_value=args[2],
                        access_level=args[3],
                        effect=args[4],
                    )
                )

        required_rules = {"can_access", "can_see_existence", "can_see_summary", "can_see_full", "effective_access"}
        missing = required_rules - self.rules_loaded
        if missing:
            raise PrologSyntaxLoadError(f"Missing required Prolog rules: {sorted(missing)}")

    def set_vault_state(self, new_state: str) -> None:
        self.vault_state = new_state

    def _grant_matches_entry(self, grant: PrologGrantFact, entry_id: str) -> bool:
        if grant.target_type == "all" and grant.target_value == "*":
            return True
        if grant.target_type == "entry" and grant.target_value == entry_id:
            return True
        if grant.target_type == "tag" and grant.target_value in self.entry_tags.get(entry_id, set()):
            return True
        return False

    def can_access(self, person_id: str, entry_id: str, requested_level: str) -> bool:
        if person_id not in self.people or entry_id not in self.entries:
            return False
        req_rank = LEVEL_RANK.get(requested_level, 0)
        if req_rank <= 0:
            return False

        user_protocols = self.assigned_protocols.get(person_id, [])
        if not user_protocols:
            return False

        active_grants: List[PrologGrantFact] = []
        for proto_id in user_protocols:
            proto_info = self.protocols.get(proto_id)
            if not proto_info:
                continue
            _, required_state = proto_info
            if required_state != self.vault_state:
                continue
            for g in self.grants:
                if g.protocol_id == proto_id and self._grant_matches_entry(g, entry_id):
                    active_grants.append(g)

        if not active_grants:
            return False

        # Explicit deny at requested level or prerequisite level blocks access
        for g in active_grants:
            if g.effect == "deny" and LEVEL_RANK[g.access_level] <= req_rank:
                return False

        return any(
            g.effect == "allow" and LEVEL_RANK[g.access_level] >= req_rank
            for g in active_grants
        )

    def effective_access(self, person_id: str, entry_id: str) -> str:
        for level in ("full", "summary", "existence"):
            if self.can_access(person_id, entry_id, level):
                return level
        return "none"

    def view_entry(self, person_id: str, entry_id: str) -> Dict[str, str]:
        level = self.effective_access(person_id, entry_id)
        if level == "none":
            return {"access": "none"}
        entry = self.entries[entry_id]
        if level == "existence":
            return {"access": "existence", "entry_id": entry.entry_id}
        if level == "summary":
            return {"access": "summary", "entry_id": entry.entry_id, "title": entry.title, "summary": entry.summary}
        return {
            "access": "full",
            "entry_id": entry.entry_id,
            "title": entry.title,
            "summary": entry.summary,
            "full_text": entry.full_text,
        }
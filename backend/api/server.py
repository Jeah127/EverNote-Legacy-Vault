
from __future__ import annotations
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from typing import Any, Dict, List
import uuid

from backend.models.diary_models import (
    AudioMemoryEntry,
    DiaryEntry,
    Entry,
    LetterOfWishes,
    Owner,
)
from backend.pipeline.text_pipeline import ImmutableEntry, run_entry_pipeline
from backend.storage.hash_chain import AppendOnlyEntryChain, TamperDetected


APPROVED_ERRORS: Dict[str, str] = {
    "MISSING_TITLE": "Please enter a title before saving your memory.",
    "MISSING_TEXT": "Entry content cannot be empty. Write your memory before saving.",
    "MISSING_DATE": "Please select a valid entry date.",
    "MISSING_LETTER_FIELDS": "A Letter of Wishes requires both a recipient and a release date.",
    "IMMUTABLE_ENTRY": "Saved entries are permanent and cannot be edited or deleted.",
    "CHAIN_TAMPERED": "Vault integrity alert: the append-only entry chain failed verification.",
    "INVALID_JSON": "Invalid request format sent to the vault server.",
}


class VaultApplicationState:
    def __init__(self) -> None:
        self.owner = Owner(owner_id="owner_juan", name="Juan Dela Cruz", email="juan@evernote-vault.local")
        self.vault = self.owner.create_vault(vault_id="vault_main", state="NORMAL")
        self.chain = AppendOnlyEntryChain()
        self._seed_initial_entries()

    def _seed_initial_entries(self) -> None:
        seed = DiaryEntry(
            entry_id="entry_seed_01",
            title="First Vault Entry",
            text="Started preserving our family stories in the EverNote Legacy Vault.",
            entry_date="2026-11-20",
            tags=["family", "genesis"],
        )
        self.vault.add_entry(self.owner, seed)
        self.chain.append(seed)

    def create_entry(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        title = str(payload.get("title", "")).strip()
        text = str(payload.get("text", "")).strip()
        entry_date = str(payload.get("date", "")).strip()
        entry_type = str(payload.get("entry_type", "DiaryEntry")).strip()
        raw_tags = payload.get("tags", [])

        if not title:
            raise ValueError("MISSING_TITLE")
        if not text:
            raise ValueError("MISSING_TEXT")
        if not entry_date:
            raise ValueError("MISSING_DATE")

        if isinstance(raw_tags, str):
            tags = [t.strip().lstrip("#") for t in raw_tags.split(",") if t.strip()]
        elif isinstance(raw_tags, list):
            tags = [str(t).strip().lstrip("#") for t in raw_tags if str(t).strip()]
        else:
            tags = []

        entry_id = f"entry_{uuid.uuid4().hex[:8]}"

        if entry_type == "LetterOfWishes":
            recipient = str(payload.get("recipient", "")).strip()
            release_date = str(payload.get("release_date", "")).strip()
            if not recipient or not release_date:
                raise ValueError("MISSING_LETTER_FIELDS")
            entry: Entry = LetterOfWishes(
                entry_id=entry_id,
                title=title,
                text=text,
                recipient=recipient,
                release_date=release_date,
                entry_date=entry_date,
                tags=tags,
            )
        elif entry_type == "AudioMemoryEntry":
            duration = int(payload.get("duration_seconds", 60) or 60)
            entry = AudioMemoryEntry(
                entry_id=entry_id,
                title=title,
                text=text,
                duration_seconds=max(1, duration),
                entry_date=entry_date,
                tags=tags,
            )
        else:
            entry = DiaryEntry(
                entry_id=entry_id,
                title=title,
                text=text,
                entry_date=entry_date,
                tags=tags,
            )

        self.vault.add_entry(self.owner, entry)
        block = self.chain.append(entry)
        self.chain.verify()
        return self._serialize_block(block)

    def _serialize_block(self, block: Any) -> Dict[str, Any]:
        entry: Entry = block.entry
        pipeline_out = run_entry_pipeline(
            ImmutableEntry(
                entry_id=entry.entry_id,
                title=entry.title,
                text=entry.text,
                date=entry.date,
                tags=tuple(entry.tags),
            )
        )
        return {
            "block_index": block.index,
            "entry_id": entry.entry_id,
            "entry_type": type(entry).__name__,
            "title": entry.title,
            "text": entry.text,
            "date": entry.date,
            "tags": list(entry.tags),
            "description": entry.describe(),
            "summary": entry.summarize(),
            "recipient": getattr(entry, "recipient", None),
            "release_date": getattr(entry, "release_date", None),
            "extracted_names": list(pipeline_out.extracted.names),
            "extracted_topics": list(pipeline_out.extracted.topics),
            "previous_hash": block.previous_hash,
            "entry_hash": block.entry_hash,
        }

    def list_entries_sorted_by_date(self) -> List[Dict[str, Any]]:
        try:
            self.chain.verify()
        except TamperDetected as exc:
            raise RuntimeError("CHAIN_TAMPERED") from exc

        serialized = [self._serialize_block(b) for b in self.chain.entries()]
        serialized.sort(key=lambda item: (item["date"], item["block_index"]))
        return serialized


APP_STATE = VaultApplicationState()
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend" / "dist"


class VaultRequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: Dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self, rel_path: str, content_type: str) -> None:
        file_path = FRONTEND_DIR / rel_path
        if not file_path.exists():
            self.send_error(404, f"File not found: {file_path}")
            return
        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self) -> None:
        self._send_json(204, {})

    def do_GET(self) -> None:
        if self.path == "/api/entries":
            try:
                entries = APP_STATE.list_entries_sorted_by_date()
                self._send_json(200, {"entries": entries, "chain_verified": True})
            except RuntimeError as err:
                code = str(err)
                self._send_json(500, {"error_code": code, "message": APPROVED_ERRORS.get(code, str(err))})
            return

        clean_path = self.path.split("?", 1)[0].lstrip("/")
        target = FRONTEND_DIR / clean_path
        if clean_path and target.is_file():
            ctype = "text/html; charset=utf-8"
            if clean_path.endswith(".js"):
                ctype = "application/javascript; charset=utf-8"
            elif clean_path.endswith(".css"):
                ctype = "text/css; charset=utf-8"
            elif clean_path.endswith(".svg"):
                ctype = "image/svg+xml"
            elif clean_path.endswith(".png"):
                ctype = "image/png"
            self._serve_static(clean_path, ctype)
        else:
            self._serve_static("index.html", "text/html; charset=utf-8")

    def do_POST(self) -> None:
        if self.path != "/api/entries":
            self.send_error(404, "Not found")
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"

        try:
            payload = json.loads(raw_body)
        except json.JSONDecodeError:
            self._send_json(400, {"error_code": "INVALID_JSON", "message": APPROVED_ERRORS["INVALID_JSON"]})
            return

        try:
            created = APP_STATE.create_entry(payload)
            self._send_json(201, {"entry": created, "message": "Entry permanently appended to vault."})
        except ValueError as err:
            code = str(err)
            self._send_json(400, {"error_code": code, "message": APPROVED_ERRORS.get(code, code)})

    def do_PUT(self) -> None:
        self._send_json(405, {"error_code": "IMMUTABLE_ENTRY", "message": APPROVED_ERRORS["IMMUTABLE_ENTRY"]})

    def do_DELETE(self) -> None:
        self._send_json(405, {"error_code": "IMMUTABLE_ENTRY", "message": APPROVED_ERRORS["IMMUTABLE_ENTRY"]})

    def log_message(self, format: str, *args: Any) -> None:
        return


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), VaultRequestHandler)
    print(f"EverNote Legacy Vault running at http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()


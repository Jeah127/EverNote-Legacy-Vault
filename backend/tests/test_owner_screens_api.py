import http.client
import json
from pathlib import Path
import threading
import unittest
from http.server import ThreadingHTTPServer

from backend.api.server import APPROVED_ERRORS, VaultRequestHandler


class TestOwnerScreensIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), VaultRequestHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def _request(self, method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
        conn = http.client.HTTPConnection("127.0.0.1", self.port)
        headers = {"Content-Type": "application/json"} if body is not None else {}
        payload = json.dumps(body) if body is not None else None
        conn.request(method, path, body=payload, headers=headers)
        resp = conn.getresponse()
        data = json.loads(resp.read().decode("utf-8"))
        conn.close()
        return resp.status, data

    def test_owner_can_write_entry_with_date_and_tags_and_list_is_sorted_by_date(self) -> None:
        status, created = self._request(
            "POST",
            "/api/entries",
            {
                "title": "Childhood Summer",
                "date": "2026-05-10",
                "tags": "childhood, family",
                "text": "Playing outside until sunset.",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(created["entry"]["tags"], ["childhood", "family"])

        status, listing = self._request("GET", "/api/entries")
        self.assertEqual(status, 200)
        dates = [item["date"] for item in listing["entries"]]
        self.assertEqual(dates, sorted(dates))
        self.assertEqual(listing["entries"][0]["title"], "Childhood Summer")

    def test_backend_returns_approved_error_messages_and_blocks_edit_delete(self) -> None:
        status, err_data = self._request(
            "POST",
            "/api/entries",
            {"title": "Empty Body", "date": "2026-11-29", "text": "   "},
        )
        self.assertEqual(status, 400)
        self.assertEqual(err_data["message"], APPROVED_ERRORS["MISSING_TEXT"])

        put_status, put_data = self._request("PUT", "/api/entries", {"title": "Hack"})
        self.assertEqual(put_status, 405)
        self.assertEqual(put_data["message"], APPROVED_ERRORS["IMMUTABLE_ENTRY"])

        del_status, del_data = self._request("DELETE", "/api/entries")
        self.assertEqual(del_status, 405)
        self.assertEqual(del_data["message"], APPROVED_ERRORS["IMMUTABLE_ENTRY"])

    def test_frontend_screens_contain_no_edit_or_delete_buttons(self) -> None:
        page_path = Path(__file__).resolve().parents[2] / "frontend" / "src" / "pages" / "OwnerMemoriesPage.tsx"
        tsx = page_path.read_text(encoding="utf-8").lower()

        for forbidden in (">edit<", ">delete<", "delete entry", "edit entry"):
            self.assertNotIn(forbidden, tsx)


if __name__ == "__main__":
    unittest.main()

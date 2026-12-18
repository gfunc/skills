import sys
sys.dont_write_bytecode = True

import http.client
import importlib.util
import json
import tempfile
import threading
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SERVER_PATH = ROOT / "skills" / "prototype" / "scripts" / "review_server.py"
SPEC = importlib.util.spec_from_file_location("prototype_review_server", SERVER_PATH)
review_server = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review_server)


class ReviewServiceCase(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tempdir.name) / "review.sqlite3"
        self.start_server()

    def tearDown(self):
        self.stop_server()
        self.tempdir.cleanup()

    def start_server(self):
        self.server = review_server.make_server(str(self.db_path), "127.0.0.1", 0)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def restart_server(self):
        self.stop_server()
        self.start_server()

    def request(self, method, path, payload=None, raw=None, headers=None):
        request_headers = dict(headers or {})
        if raw is not None:
            body = raw
            request_headers.setdefault("Content-Type", "application/json")
        elif payload is not None:
            body = json.dumps(payload)
            request_headers.setdefault("Content-Type", "application/json")
        else:
            body = None
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            connection.request(method, path, body=body, headers=request_headers)
            response = connection.getresponse()
            response_body = response.read().decode("utf-8")
            return response.status, json.loads(response_body)
        finally:
            connection.close()

    def register_revision(self, revision_id="rev-1", parent_revision_id=None, title="Jobs", html=None):
        status, record = self.request(
            "POST",
            "/revisions",
            {
                "review": "review-1",
                "effort": "effort-1",
                "revision_id": revision_id,
                "parent_revision_id": parent_revision_id,
                "title": title,
                "html": html if html is not None else f"<main><h1>{title}</h1></main>",
            },
        )
        self.assertEqual(status, 200, record)
        return record

    def batch_payload(self, text="Increase the heading size"):
        return {
            "review": "review-1",
            "revision_id": "rev-1",
            "batch_id": "batch-1",
            "comments": [{"target": "h1", "text": text}],
        }

    def test_batch_idempotency_returns_the_same_record(self):
        self.register_revision()
        payload = self.batch_payload()
        first_status, first = self.request("POST", "/batches", payload)
        retry_status, retry = self.request("POST", "/batches", payload)
        self.assertEqual(first_status, 200, first)
        self.assertEqual(retry_status, 200, retry)
        self.assertEqual(first, retry)
        self.assertEqual(first["state"], "queued")
        self.assertEqual(first["payload_hash"], review_server.payload_hash(payload))
        _, state = self.request("GET", "/state?review=review-1&since=0")
        self.assertEqual(len(state["batches"]), 1)

    def test_conflicting_batch_retry_returns_409(self):
        self.register_revision()
        self.request("POST", "/batches", self.batch_payload())
        status, record = self.request("POST", "/batches", self.batch_payload("Change the filters"))
        self.assertEqual(status, 409)
        self.assertEqual(record, {"error": "conflict"})

    def test_duplicate_child_publication_yields_one_linked_record(self):
        self.register_revision()
        payload = {
            "review": "review-1",
            "child_revision_id": "rev-2",
            "source_revision_id": "rev-1",
            "description": "Larger heading and compact filters",
            "html": "<main><h1 class=\"large\">Jobs</h1></main>",
        }
        first_status, first = self.request("POST", "/children", payload)
        retry_status, retry = self.request("POST", "/children", payload)
        self.assertEqual(first_status, 200, first)
        self.assertEqual(retry_status, 200, retry)
        self.assertEqual(first, retry)
        _, state = self.request("GET", "/state?review=review-1&since=0")
        self.assertEqual(len(state["children"]), 1)
        self.assertEqual(len([r for r in state["revisions"] if r["revision_id"] == "rev-2"]), 1)
        self.assertEqual(state["children"][0]["source_revision_id"], "rev-1")

    def test_reply_and_child_links_survive_restart(self):
        self.register_revision()
        self.request("POST", "/batches", self.batch_payload())
        reply_status, _ = self.request(
            "POST",
            "/replies",
            {
                "review": "review-1",
                "reply_id": "reply-1",
                "batch_id": "batch-1",
                "text": "I will change both together.",
            },
        )
        child_status, _ = self.request(
            "POST",
            "/children",
            {
                "review": "review-1",
                "child_revision_id": "rev-2",
                "source_revision_id": "rev-1",
                "description": "Combined response",
                "html": "<main><h1>Updated jobs</h1></main>",
            },
        )
        self.assertEqual(reply_status, 200)
        self.assertEqual(child_status, 200)
        self.restart_server()
        status, state = self.request("GET", "/state?review=review-1&since=0")
        self.assertEqual(status, 200, state)
        self.assertEqual(state["replies"][0]["batch_id"], "batch-1")
        self.assertEqual(state["children"][0]["source_revision_id"], "rev-1")
        child = next(r for r in state["revisions"] if r["revision_id"] == "rev-2")
        self.assertEqual(child["parent_revision_id"], "rev-1")

    def test_ack_is_idempotent_and_persistent_across_restart(self):
        self.register_revision()
        self.request("POST", "/batches", self.batch_payload())
        first_status, first = self.request("POST", "/ack", {"review": "review-1", "batch_id": "batch-1"})
        second_status, second = self.request("POST", "/ack", {"review": "review-1", "batch_id": "batch-1"})
        self.assertEqual(first_status, 200, first)
        self.assertEqual(second_status, 200, second)
        self.assertEqual(first, second)
        self.assertEqual(first["state"], "received")
        self.assertTrue(first["received_at"])
        self.restart_server()
        third_status, third = self.request("POST", "/ack", {"review": "review-1", "batch_id": "batch-1"})
        self.assertEqual(third_status, 200, third)
        self.assertEqual(first, third)
        _, state = self.request("GET", "/state?review=review-1&since=0")
        self.assertEqual(state["batches"][0]["state"], "received")

    def test_malformed_json_returns_400(self):
        status, record = self.request("POST", "/batches", raw="{")
        self.assertEqual(status, 400)
        self.assertIn("error", record)

    def test_missing_required_fields_return_400(self):
        status, record = self.request("POST", "/revisions", {"review": "review-1"})
        self.assertEqual(status, 400)
        self.assertIn("error", record)

    def test_empty_comments_return_400(self):
        self.register_revision()
        payload = self.batch_payload()
        payload["comments"] = []
        status, record = self.request("POST", "/batches", payload)
        self.assertEqual(status, 400)
        self.assertIn("error", record)

    def test_comments_must_be_a_list(self):
        self.register_revision()
        payload = self.batch_payload()
        payload["comments"] = {"target": "h1", "text": "Change it"}
        status, record = self.request("POST", "/batches", payload)
        self.assertEqual(status, 400)
        self.assertIn("error", record)

    def test_unknown_review_on_state_read_returns_400(self):
        status, record = self.request("GET", "/state?review=missing&since=0")
        self.assertEqual(status, 400)
        self.assertIn("error", record)

    def test_non_loopback_origin_returns_403(self):
        status, record = self.request("GET", "/health", headers={"Origin": "https://example.com"})
        self.assertEqual(status, 403)
        self.assertIn("error", record)

    def test_non_loopback_host_returns_403(self):
        status, record = self.request("GET", "/health", headers={"Host": "example.com"})
        self.assertEqual(status, 403)
        self.assertIn("error", record)

    def test_approval_scope_retry_and_product_cancel(self):
        self.register_revision()
        feature = {
            "review": "review-1",
            "approval_id": "approval-feature",
            "revision_id": "rev-1",
            "choice": "Use the compact job list",
            "scope": "feature",
        }
        product = {
            "review": "review-1",
            "approval_id": "approval-product",
            "revision_id": "rev-1",
            "choice": "Adopt compact lists for the product",
            "scope": "product",
            "rule": "Use compact density for operational lists.",
        }
        feature_status, feature_record = self.request("POST", "/approvals", feature)
        product_status, product_record = self.request("POST", "/approvals", product)
        retry_status, retry_record = self.request("POST", "/approvals", product)
        self.assertEqual(feature_status, 200, feature_record)
        self.assertEqual(product_status, 200, product_record)
        self.assertEqual(retry_status, 200, retry_record)
        self.assertEqual(product_record, retry_record)
        self.assertEqual(product_record["source_revision_id"], "rev-1")
        _, state = self.request("GET", "/state?review=review-1&since=0")
        self.assertEqual(len(state["approvals"]), 2)
        feature_cancel_status, feature_cancel = self.request(
            "POST", "/approvals/cancel", {"review": "review-1", "approval_id": "approval-feature"}
        )
        self.assertEqual(feature_cancel_status, 400)
        self.assertIn("feature", feature_cancel["error"])
        cancel_status, _ = self.request(
            "POST", "/approvals/cancel", {"review": "review-1", "approval_id": "approval-product"}
        )
        self.assertEqual(cancel_status, 200)
        repeat_status, repeat_cancel = self.request(
            "POST", "/approvals/cancel", {"review": "review-1", "approval_id": "approval-product"}
        )
        self.assertEqual(repeat_status, 200, repeat_cancel)
        self.assertTrue(repeat_cancel["cancelled"])
        _, state = self.request("GET", "/state?review=review-1&since=0")
        self.assertEqual([a["approval_id"] for a in state["approvals"]], ["approval-feature"])

    def test_export_returns_the_full_record(self):
        self.register_revision()
        self.request("POST", "/batches", self.batch_payload())
        self.request("POST", "/ack", {"review": "review-1", "batch_id": "batch-1"})
        self.request(
            "POST",
            "/replies",
            {"review": "review-1", "reply_id": "reply-1", "batch_id": "batch-1", "text": "Done together."},
        )
        self.request(
            "POST",
            "/children",
            {
                "review": "review-1",
                "child_revision_id": "rev-2",
                "source_revision_id": "rev-1",
                "description": "Combined result",
                "html": "<main><h1>Updated jobs</h1></main>",
            },
        )
        self.request(
            "POST",
            "/approvals",
            {
                "review": "review-1",
                "approval_id": "approval-1",
                "revision_id": "rev-2",
                "choice": "Use the combined result",
                "scope": "feature",
            },
        )
        status, export = self.request("GET", "/export?review=review-1")
        self.assertEqual(status, 200, export)
        self.assertEqual(export["review"], "review-1")
        self.assertEqual(export["effort"], "effort-1")
        self.assertEqual(len(export["revisions"]), 2)
        self.assertEqual(len(export["batches"]), 1)
        self.assertEqual(export["batches"][0]["state"], "received")
        self.assertEqual(len(export["replies"]), 1)
        self.assertEqual(len(export["children"]), 1)
        self.assertEqual(len(export["approvals"]), 1)


if __name__ == "__main__":
    unittest.main()

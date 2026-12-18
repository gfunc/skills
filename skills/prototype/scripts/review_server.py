import argparse
import hashlib
import json
import socket
import sqlite3
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


REVIEW_ASSETS = Path(__file__).resolve().parents[1] / "review"
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS reviews (
    review TEXT PRIMARY KEY,
    effort TEXT NOT NULL,
    seq INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS revisions (
    review TEXT NOT NULL,
    effort TEXT NOT NULL,
    revision_id TEXT NOT NULL,
    parent_revision_id TEXT,
    title TEXT NOT NULL,
    html TEXT NOT NULL,
    seq INTEGER NOT NULL,
    PRIMARY KEY (review, revision_id),
    FOREIGN KEY (review) REFERENCES reviews(review)
);
CREATE TABLE IF NOT EXISTS batches (
    review TEXT NOT NULL,
    effort TEXT NOT NULL,
    batch_id TEXT NOT NULL,
    revision_id TEXT NOT NULL,
    comments TEXT NOT NULL,
    payload_hash TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('queued', 'received')),
    received_at TEXT,
    conversation TEXT,
    seq INTEGER NOT NULL,
    PRIMARY KEY (review, batch_id),
    FOREIGN KEY (review, revision_id) REFERENCES revisions(review, revision_id)
);
CREATE TABLE IF NOT EXISTS replies (
    review TEXT NOT NULL,
    effort TEXT NOT NULL,
    reply_id TEXT NOT NULL,
    batch_id TEXT,
    text TEXT NOT NULL,
    seq INTEGER NOT NULL,
    PRIMARY KEY (review, reply_id),
    FOREIGN KEY (review, batch_id) REFERENCES batches(review, batch_id)
);
CREATE TABLE IF NOT EXISTS children (
    review TEXT NOT NULL,
    effort TEXT NOT NULL,
    child_revision_id TEXT NOT NULL,
    source_revision_id TEXT NOT NULL,
    description TEXT NOT NULL,
    payload_hash TEXT NOT NULL,
    seq INTEGER NOT NULL,
    PRIMARY KEY (review, child_revision_id),
    FOREIGN KEY (review, child_revision_id) REFERENCES revisions(review, revision_id),
    FOREIGN KEY (review, source_revision_id) REFERENCES revisions(review, revision_id)
);
CREATE TABLE IF NOT EXISTS approvals (
    review TEXT NOT NULL,
    effort TEXT NOT NULL,
    approval_id TEXT NOT NULL,
    revision_id TEXT NOT NULL,
    choice TEXT NOT NULL,
    scope TEXT NOT NULL CHECK (scope IN ('feature', 'product')),
    rule TEXT,
    source_revision_id TEXT,
    payload_hash TEXT NOT NULL,
    seq INTEGER NOT NULL,
    PRIMARY KEY (review, approval_id),
    FOREIGN KEY (review, revision_id) REFERENCES revisions(review, revision_id),
    FOREIGN KEY (review, source_revision_id) REFERENCES revisions(review, revision_id)
);
"""


class ReviewError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


def payload_hash(value):
    canonical = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def required_text(body, field, allow_empty=False):
    value = body.get(field)
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise ReviewError(400, f"invalid or missing {field}")
    return value


def optional_text(body, field):
    value = body.get(field)
    if value is not None and (not isinstance(value, str) or not value.strip()):
        raise ReviewError(400, f"invalid {field}")
    return value


def revision_record(row):
    return {
        "review": row["review"],
        "revision_id": row["revision_id"],
        "parent_revision_id": row["parent_revision_id"],
        "title": row["title"],
        "html": row["html"],
        "seq": row["seq"],
    }


def batch_record(row):
    record = {
        "review": row["review"],
        "batch_id": row["batch_id"],
        "revision_id": row["revision_id"],
        "comments": json.loads(row["comments"]),
        "payload_hash": row["payload_hash"],
        "state": row["state"],
        "received_at": row["received_at"],
        "seq": row["seq"],
    }
    if row["conversation"] is not None:
        record["conversation"] = row["conversation"]
    return record


def reply_record(row):
    return {
        "review": row["review"],
        "reply_id": row["reply_id"],
        "batch_id": row["batch_id"],
        "text": row["text"],
        "seq": row["seq"],
    }


def child_record(row):
    return {
        "review": row["review"],
        "child_revision_id": row["child_revision_id"],
        "source_revision_id": row["source_revision_id"],
        "description": row["description"],
        "seq": row["seq"],
    }


def approval_record(row):
    return {
        "review": row["review"],
        "approval_id": row["approval_id"],
        "revision_id": row["revision_id"],
        "choice": row["choice"],
        "scope": row["scope"],
        "rule": row["rule"],
        "source_revision_id": row["source_revision_id"],
        "seq": row["seq"],
    }


class ReviewStore:
    def __init__(self, db_path):
        self.lock = threading.RLock()
        self.connection = sqlite3.connect(db_path, check_same_thread=False, timeout=5)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA busy_timeout=5000")
        self.connection.execute("PRAGMA foreign_keys=ON")
        self.connection.executescript(SCHEMA)

    def close(self):
        with self.lock:
            self.connection.close()

    def review_row(self, review, unknown_status=400):
        row = self.connection.execute("SELECT * FROM reviews WHERE review = ?", (review,)).fetchone()
        if row is None:
            raise ReviewError(unknown_status, "unknown review")
        return row

    def revision_row(self, review, revision_id):
        row = self.connection.execute(
            "SELECT * FROM revisions WHERE review = ? AND revision_id = ?",
            (review, revision_id),
        ).fetchone()
        if row is None:
            raise ReviewError(400, "unknown revision")
        return row

    def next_seq(self, review):
        self.connection.execute("UPDATE reviews SET seq = seq + 1 WHERE review = ?", (review,))
        return self.connection.execute("SELECT seq FROM reviews WHERE review = ?", (review,)).fetchone()[0]

    def create_revision(self, body):
        review = required_text(body, "review")
        effort = body.get("effort", review)
        if not isinstance(effort, str) or not effort.strip():
            raise ReviewError(400, "invalid effort")
        revision_id = required_text(body, "revision_id")
        parent_revision_id = optional_text(body, "parent_revision_id")
        title = required_text(body, "title", allow_empty=True)
        html = required_text(body, "html", allow_empty=True)
        with self.lock, self.connection:
            current = self.connection.execute("SELECT * FROM reviews WHERE review = ?", (review,)).fetchone()
            if current is None:
                self.connection.execute("INSERT INTO reviews (review, effort) VALUES (?, ?)", (review, effort))
            elif current["effort"] != effort:
                raise ReviewError(400, "effort does not match the review")
            existing = self.connection.execute(
                "SELECT * FROM revisions WHERE review = ? AND revision_id = ?",
                (review, revision_id),
            ).fetchone()
            if existing is not None:
                if (
                    existing["parent_revision_id"] != parent_revision_id
                    or existing["title"] != title
                    or existing["html"] != html
                ):
                    raise ReviewError(409, "conflict")
                return revision_record(existing)
            if parent_revision_id is not None:
                self.revision_row(review, parent_revision_id)
            seq = self.next_seq(review)
            self.connection.execute(
                """
                INSERT INTO revisions
                    (review, effort, revision_id, parent_revision_id, title, html, seq)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (review, effort, revision_id, parent_revision_id, title, html, seq),
            )
            return revision_record(self.revision_row(review, revision_id))

    def create_batch(self, body):
        review = required_text(body, "review")
        revision_id = required_text(body, "revision_id")
        batch_id = required_text(body, "batch_id")
        comments = body.get("comments")
        if not isinstance(comments, list) or not comments:
            raise ReviewError(400, "comments must be a nonempty list")
        normalized_comments = []
        for comment in comments:
            if not isinstance(comment, dict):
                raise ReviewError(400, "each comment must be an object")
            normalized_comments.append(
                {
                    "target": required_text(comment, "target"),
                    "text": required_text(comment, "text"),
                }
            )
        conversation = optional_text(body, "conversation")
        payload = {
            "review": review,
            "batch_id": batch_id,
            "revision_id": revision_id,
            "comments": normalized_comments,
        }
        digest = payload_hash(payload)
        with self.lock, self.connection:
            self.review_row(review)
            self.revision_row(review, revision_id)
            existing = self.connection.execute(
                "SELECT * FROM batches WHERE review = ? AND batch_id = ?",
                (review, batch_id),
            ).fetchone()
            if existing is not None:
                if existing["payload_hash"] != digest or existing["conversation"] != conversation:
                    raise ReviewError(409, "conflict")
                return batch_record(existing)
            seq = self.next_seq(review)
            self.connection.execute(
                """
                INSERT INTO batches
                    (review, effort, batch_id, revision_id, comments, payload_hash, state, received_at,
                     conversation, seq)
                VALUES (?, ?, ?, ?, ?, ?, 'queued', NULL, ?, ?)
                """,
                (
                    review,
                    self.review_row(review)["effort"],
                    batch_id,
                    revision_id,
                    json.dumps(normalized_comments, ensure_ascii=False, separators=(",", ":")),
                    digest,
                    conversation,
                    seq,
                ),
            )
            row = self.connection.execute(
                "SELECT * FROM batches WHERE review = ? AND batch_id = ?",
                (review, batch_id),
            ).fetchone()
            return batch_record(row)

    def acknowledge(self, body):
        review = required_text(body, "review")
        batch_id = required_text(body, "batch_id")
        with self.lock, self.connection:
            self.review_row(review)
            row = self.connection.execute(
                "SELECT * FROM batches WHERE review = ? AND batch_id = ?",
                (review, batch_id),
            ).fetchone()
            if row is None:
                raise ReviewError(400, "unknown batch")
            if row["state"] == "received":
                return batch_record(row)
            received_at = datetime.now(timezone.utc).isoformat()
            seq = self.next_seq(review)
            self.connection.execute(
                "UPDATE batches SET state = 'received', received_at = ?, seq = ? WHERE review = ? AND batch_id = ?",
                (received_at, seq, review, batch_id),
            )
            row = self.connection.execute(
                "SELECT * FROM batches WHERE review = ? AND batch_id = ?",
                (review, batch_id),
            ).fetchone()
            return batch_record(row)

    def create_reply(self, body):
        review = required_text(body, "review")
        reply_id = required_text(body, "reply_id")
        batch_id = optional_text(body, "batch_id")
        text = required_text(body, "text")
        with self.lock, self.connection:
            self.review_row(review)
            if batch_id is not None:
                batch = self.connection.execute(
                    "SELECT 1 FROM batches WHERE review = ? AND batch_id = ?",
                    (review, batch_id),
                ).fetchone()
                if batch is None:
                    raise ReviewError(400, "unknown batch")
            existing = self.connection.execute(
                "SELECT * FROM replies WHERE review = ? AND reply_id = ?",
                (review, reply_id),
            ).fetchone()
            if existing is not None:
                if existing["batch_id"] != batch_id or existing["text"] != text:
                    raise ReviewError(409, "conflict")
                return reply_record(existing)
            seq = self.next_seq(review)
            self.connection.execute(
                """
                INSERT INTO replies (review, effort, reply_id, batch_id, text, seq)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (review, self.review_row(review)["effort"], reply_id, batch_id, text, seq),
            )
            row = self.connection.execute(
                "SELECT * FROM replies WHERE review = ? AND reply_id = ?",
                (review, reply_id),
            ).fetchone()
            return reply_record(row)

    def publish_child(self, body):
        review = required_text(body, "review")
        child_revision_id = required_text(body, "child_revision_id")
        source_revision_id = required_text(body, "source_revision_id")
        description = required_text(body, "description")
        html = required_text(body, "html", allow_empty=True)
        payload = {
            "review": review,
            "child_revision_id": child_revision_id,
            "source_revision_id": source_revision_id,
            "description": description,
            "html": html,
        }
        digest = payload_hash(payload)
        with self.lock, self.connection:
            self.review_row(review)
            existing = self.connection.execute(
                "SELECT * FROM children WHERE review = ? AND child_revision_id = ?",
                (review, child_revision_id),
            ).fetchone()
            if existing is not None:
                if existing["payload_hash"] != digest:
                    raise ReviewError(409, "conflict")
                return child_record(existing)
            source = self.revision_row(review, source_revision_id)
            child = self.connection.execute(
                "SELECT * FROM revisions WHERE review = ? AND revision_id = ?",
                (review, child_revision_id),
            ).fetchone()
            if child is None:
                revision_seq = self.next_seq(review)
                self.connection.execute(
                    """
                    INSERT INTO revisions
                        (review, effort, revision_id, parent_revision_id, title, html, seq)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        review,
                        source["effort"],
                        child_revision_id,
                        source_revision_id,
                        description,
                        html,
                        revision_seq,
                    ),
                )
            elif child["parent_revision_id"] != source_revision_id or child["html"] != html:
                raise ReviewError(409, "conflict")
            seq = self.next_seq(review)
            self.connection.execute(
                """
                INSERT INTO children
                    (review, effort, child_revision_id, source_revision_id, description, payload_hash, seq)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (review, source["effort"], child_revision_id, source_revision_id, description, digest, seq),
            )
            row = self.connection.execute(
                "SELECT * FROM children WHERE review = ? AND child_revision_id = ?",
                (review, child_revision_id),
            ).fetchone()
            return child_record(row)

    def create_approval(self, body):
        review = required_text(body, "review")
        approval_id = required_text(body, "approval_id")
        revision_id = required_text(body, "revision_id")
        choice = required_text(body, "choice")
        scope = required_text(body, "scope")
        if scope not in {"feature", "product"}:
            raise ReviewError(400, "scope must be feature or product")
        rule = body.get("rule")
        if scope == "product" and (not isinstance(rule, str) or not rule.strip()):
            raise ReviewError(400, "rule is required for product scope")
        if rule is not None and not isinstance(rule, str):
            raise ReviewError(400, "invalid rule")
        source_revision_id = revision_id if scope == "product" else None
        payload = {
            "review": review,
            "approval_id": approval_id,
            "revision_id": revision_id,
            "choice": choice,
            "scope": scope,
            "rule": rule,
        }
        digest = payload_hash(payload)
        with self.lock, self.connection:
            self.review_row(review)
            self.revision_row(review, revision_id)
            existing = self.connection.execute(
                "SELECT * FROM approvals WHERE review = ? AND approval_id = ?",
                (review, approval_id),
            ).fetchone()
            if existing is not None:
                if existing["payload_hash"] != digest:
                    raise ReviewError(409, "conflict")
                return approval_record(existing)
            seq = self.next_seq(review)
            self.connection.execute(
                """
                INSERT INTO approvals
                    (review, effort, approval_id, revision_id, choice, scope, rule, source_revision_id,
                     payload_hash, seq)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    review,
                    self.review_row(review)["effort"],
                    approval_id,
                    revision_id,
                    choice,
                    scope,
                    rule,
                    source_revision_id,
                    digest,
                    seq,
                ),
            )
            row = self.connection.execute(
                "SELECT * FROM approvals WHERE review = ? AND approval_id = ?",
                (review, approval_id),
            ).fetchone()
            return approval_record(row)

    def cancel_approval(self, body):
        review = required_text(body, "review")
        approval_id = required_text(body, "approval_id")
        with self.lock, self.connection:
            self.review_row(review)
            row = self.connection.execute(
                "SELECT * FROM approvals WHERE review = ? AND approval_id = ?",
                (review, approval_id),
            ).fetchone()
            if row is not None and row["scope"] != "product":
                raise ReviewError(400, "feature approvals cannot be canceled through product adoption")
            if row is not None:
                self.connection.execute(
                    "DELETE FROM approvals WHERE review = ? AND approval_id = ?",
                    (review, approval_id),
                )
            seq = self.next_seq(review)
            return {
                "review": review,
                "approval_id": approval_id,
                "scope": "product",
                "cancelled": True,
                "seq": seq,
            }

    def snapshot(self, review, since=0, unknown_status=400):
        with self.lock:
            review_data = self.review_row(review, unknown_status)
            queries = (
                ("revisions", "seq > ? ORDER BY seq", revision_record),
                ("batches", "seq > ? ORDER BY seq", batch_record),
                ("replies", "seq > ? ORDER BY seq", reply_record),
                ("children", "seq > ? ORDER BY seq", child_record),
                ("approvals", "seq > ? ORDER BY seq", approval_record),
            )
            result = {"review": review, "effort": review_data["effort"], "seq": review_data["seq"]}
            for table, suffix, convert in queries:
                rows = self.connection.execute(
                    f"SELECT * FROM {table} WHERE review = ? AND {suffix}",
                    (review, since),
                ).fetchall()
                result[table] = [convert(row) for row in rows]
            return result


class ReviewHandler(BaseHTTPRequestHandler):
    server_version = "PrototypeReview/1.0"

    def send_json(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, content_type):
        try:
            body = path.read_bytes()
        except OSError:
            self.send_json(404, {"error": "not found"})
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def valid_loopback_url(self, value, origin=False):
        try:
            parsed = urlsplit(value if origin else f"//{value}")
            if parsed.hostname not in LOOPBACK_HOSTS:
                return False
            if parsed.username is not None or parsed.password is not None:
                return False
            if origin and parsed.scheme not in {"http", "https"}:
                return False
            if not origin and (parsed.path or parsed.query or parsed.fragment):
                return False
            parsed.port
            return True
        except ValueError:
            return False

    def request_is_local(self):
        hosts = self.headers.get_all("Host") or []
        origins = self.headers.get_all("Origin") or []
        if len(hosts) != 1 or not self.valid_loopback_url(hosts[0]):
            return False
        return not origins or (len(origins) == 1 and self.valid_loopback_url(origins[0], origin=True))

    def read_json(self):
        try:
            lengths = self.headers.get_all("Content-Length") or []
            if len(lengths) != 1:
                raise ReviewError(400, "one Content-Length header is required")
            length = int(lengths[0])
            if length < 0 or length > 64 * 1024 * 1024:
                raise ReviewError(400, "invalid request size")
            text = self.rfile.read(length).decode("utf-8")
            body = json.loads(text)
            if not isinstance(body, dict):
                raise ReviewError(400, "JSON body must be an object")
            return body
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            raise ReviewError(400, "malformed JSON")

    def query_value(self, query, name, required=True):
        values = query.get(name, [])
        if len(values) != 1 or not values[0]:
            if required:
                raise ReviewError(400, f"invalid or missing {name}")
            return None
        return values[0]

    def do_GET(self):
        if not self.request_is_local():
            self.send_json(403, {"error": "forbidden"})
            return
        try:
            parsed = urlsplit(self.path)
            if parsed.path == "/health":
                self.send_json(200, {"ok": True})
                return
            if parsed.path == "/":
                self.send_file(REVIEW_ASSETS / "index.html", "text/html; charset=utf-8")
                return
            if parsed.path == "/review.js":
                self.send_file(REVIEW_ASSETS / "review.js", "text/javascript; charset=utf-8")
                return
            if parsed.path == "/review.css":
                self.send_file(REVIEW_ASSETS / "review.css", "text/css; charset=utf-8")
                return
            query = parse_qs(parsed.query, keep_blank_values=True)
            if parsed.path == "/state":
                review = self.query_value(query, "review")
                since_text = self.query_value(query, "since", required=False) or "0"
                if not since_text.isdigit():
                    raise ReviewError(400, "invalid since")
                self.send_json(200, self.server.store.snapshot(review, int(since_text)))
                return
            if parsed.path == "/export":
                review = self.query_value(query, "review")
                self.send_json(200, self.server.store.snapshot(review, unknown_status=404))
                return
            self.send_json(404, {"error": "not found"})
        except ReviewError as error:
            self.send_json(error.status, {"error": error.message})
        except sqlite3.Error:
            self.send_json(500, {"error": "storage failure"})

    def do_POST(self):
        if not self.request_is_local():
            self.send_json(403, {"error": "forbidden"})
            return
        try:
            path = urlsplit(self.path).path
            actions = {
                "/revisions": self.server.store.create_revision,
                "/batches": self.server.store.create_batch,
                "/ack": self.server.store.acknowledge,
                "/replies": self.server.store.create_reply,
                "/children": self.server.store.publish_child,
                "/approvals": self.server.store.create_approval,
                "/approvals/cancel": self.server.store.cancel_approval,
            }
            action = actions.get(path)
            if action is None:
                self.send_json(404, {"error": "not found"})
                return
            self.send_json(200, action(self.read_json()))
        except ReviewError as error:
            self.send_json(error.status, {"error": error.message})
        except sqlite3.Error:
            self.send_json(500, {"error": "storage failure"})


class ReviewServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, store):
        self.store = store
        if ":" in address[0]:
            self.address_family = socket.AF_INET6
        super().__init__(address, ReviewHandler)

    def server_close(self):
        try:
            super().server_close()
        finally:
            self.store.close()


def make_server(db_path, host="127.0.0.1", port=0):
    if host not in LOOPBACK_HOSTS:
        raise ValueError("refusing a non-loopback bind; arrange an SSH tunnel instead")
    store = ReviewStore(db_path)
    try:
        return ReviewServer((host, port), store)
    except Exception:
        store.close()
        raise


def main():
    parser = argparse.ArgumentParser(description="Run the loopback-only prototype live review service.")
    parser.add_argument("--db", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    try:
        server = make_server(args.db, args.host, args.port)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"error: {error}\n")
    display_host = "[::1]" if args.host == "::1" else args.host
    print(f"Live review at http://{display_host}:{server.server_address[1]}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

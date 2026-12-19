"""Run against an installed client from the project's test environment."""
import hashlib
import json
import io
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

import httpx
from fastapi.testclient import TestClient
from shimmer_client import Review

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import verify_session1 as fixtures


class ReviewChecks(unittest.TestCase):
    def test_real_routes(self):
        with TemporaryDirectory() as temp:
            root = Path(temp) / "runs"
            run = fixtures._a1_fixture_run(root)
            app = fixtures._step6_server_module(root)
            app.RUNS_DIR = root
            job = dict(run_id=run.name, status="running", files=[], task="review")
            app.JOBS = [job]
            proof = secrets.token_hex(24)
            digest = hashlib.sha256(proof.encode()).hexdigest()
            with patch.dict(os.environ, SHIMMER_TOKEN_HASH=digest):
                session = TestClient(app.app)
                review = Review(session, run.name)
                with self.assertRaises(httpx.HTTPStatusError) as denied:
                    review.findings()
                self.assertIn(denied.exception.response.status_code, (401, 403))
                session.headers["Authorization"] = "Bearer " + proof
                self.assertEqual(review.status()["state"], "running")
                self.assertEqual(len(review.findings()), 2)
                self.assertEqual([doc["document_id"] for doc in review.pairs()], ["doc_alpha"])
                self.assertEqual(review.amendments(), [])
                self.assertEqual(review.amendment_refusals(), [])
                with self.assertRaises(httpx.HTTPStatusError) as absent:
                    review.deliverables()
                self.assertEqual(absent.exception.response.status_code, 404)
                folder = run / "deliverables"
                folder.mkdir(exist_ok=True)
                nested = folder / "example" / "section"
                nested.mkdir(parents=True)
                doc_url = f"/runs/{run.name}/deliverables/example"
                with self.assertRaises(httpx.HTTPStatusError) as empty:
                    review.deliverables()
                self.assertEqual(empty.exception.response.status_code, 404)
                self.assertEqual(session.get(doc_url).status_code, 404)
                cloud_url = f"/cloud/plans/{run.name}/deliverables/example"
                with patch.object(app, "_cloud") as cloud:
                    cloud.return_value.DESK.deliverable.return_value = folder / "example"
                    self.assertEqual(session.get(cloud_url).status_code, 404)
                    cloud.return_value.DESK.deliverable.assert_called_once_with(run.name, "example")
                (nested / "result.md").write_bytes(b"nested")
                with zipfile.ZipFile(io.BytesIO(session.get(doc_url).content)) as archive:
                    self.assertEqual(archive.read("section/result.md"), b"nested")
                (folder / "summary.md").write_bytes(b"example")
                self.assertTrue(review.deliverables().partial)
                job.update(status="completed", exit_code=0)
                marker = run / "audit" / "run_completion.json"
                finished = dict(schema_version=1, run_id=run.name, state="completed",
                                reached_end=True, exit_code=0, finished_at="2026-12-19T18:00:00Z")
                for saved, expected in (
                    ("{", "unknown"),
                    (json.dumps({k: v for k, v in finished.items() if k != "finished_at"}), "unknown"),
                    (json.dumps(dict(finished, finished_at="  ")), "unknown"),
                    (json.dumps(dict(finished, finished_at=1)), "unknown"),
                    (json.dumps(dict(finished, semantic_complete=1)), "unknown"),
                    (json.dumps(dict(finished, semantic_complete=False)), "incomplete"),
                    (json.dumps(dict(finished, run_id="other")), "unknown"),
                    (json.dumps(dict(finished, state="running")), "running"),
                    (json.dumps(dict(finished, state="stopped", semantic_complete=False)), "incomplete"),
                ):
                    marker.write_text(saved, encoding="utf8")
                    self.assertEqual(review.status()["review_coverage"], expected)
                    archive = review.deliverables()
                    self.assertFalse(archive.partial)
                    self.assertEqual(archive.review_coverage, expected)
                    self.assertFalse(archive.complete)
                marker.write_text(json.dumps(finished), encoding="utf8")
                delivery = review.deliverables()
                self.assertFalse(delivery.partial)
                self.assertTrue(delivery.complete)
                with zipfile.ZipFile(io.BytesIO(delivery.content)) as archive:
                    self.assertEqual(archive.read("summary.md"), b"example")
                refusal = dict(unit_id="u02", reason="missing source", finding_stands=True)
                event = dict(body=dict(event="AMENDMENT_REFUSED",
                                       payload=dict(doc_id="doc_alpha", items=[refusal])))
                with (run / "logs" / "agent_bus.jsonl").open("a", encoding="utf8") as bus:
                    bus.write(json.dumps(event) + "\n")
                    bus.write(json.dumps(dict(sender="checker", body=dict(
                        event="CONTRACT_VIOLATION", missing_fields=["items"]))) + "\n")
                violation, = review.contract_violations()
                self.assertEqual((violation["agent"], violation["missing_fields"]), ("checker", ["items"]))
                self.assertNotIn("doc_id", violation)
                skipped, kept = [dict(filename=x, date_source="unresolved") for x in ("a.md", "b.md")]
                (run / "audit" / "undated_documents.json").write_text(json.dumps(dict(
                    undated=[kept, skipped], excluded=[skipped], reviewed_anyway=[kept])), encoding="utf8")
                coverage = review.undated_documents()
                self.assertEqual(coverage["excluded"], [skipped])
                self.assertEqual(coverage["reviewed_anyway"], [kept])
                self.assertEqual(review.amendments(), [])
                rejected, = review.amendment_refusals()
                self.assertEqual((rejected["doc_id"], rejected["unit_id"], rejected["reason"]),
                                 ("doc_alpha", "u02", "missing source"))
                self.assertTrue(rejected["finding_stands"])
                doc = folder / "doc_alpha"
                doc.mkdir(exist_ok=True)
                change = dict(finding_unit_id="u01", proposed_text="Revised wording")
                (doc / "review_data.json").write_text(json.dumps(dict(amendments=[change])), encoding="utf8")
                proposal, = review.amendments()
                self.assertEqual((proposal["doc_id"], proposal["finding_unit_id"], proposal["proposed_text"]),
                                 ("doc_alpha", "u01", "Revised wording"))
                self.assertEqual(review.amendment_refusals(), [rejected])
                citation = review.findings()[0]["source_refs"][0]
                self.assertEqual(citation, "REF-0001")
                index = run / "audit" / "reference_index.json"
                self.assertFalse(index.exists())
                self.assertIsNone(review.document_reference(citation))
                passage = dict(ref_id=citation, document_id="doc_alpha", document_name="example.md",
                               location={"paragraph": 3}, text_excerpt="The total is 45.", input_type="context")
                empty = dict(passage, ref_id="REF-10000", text_excerpt="")
                index.write_text(json.dumps(dict(entries=[empty, passage])), encoding="utf8")
                self.assertEqual(review.document_reference(citation), passage)
                self.assertEqual(review.document_reference("REF-10000"), empty)
                with self.assertRaises(httpx.HTTPStatusError) as missing:
                    review.document_reference("REF-0002")
                self.assertEqual(missing.exception.response.status_code, 404)
                (run / "seal.json").write_text("{}", encoding="utf8")
                with self.assertRaises(httpx.HTTPStatusError) as sealed:
                    review.document_reference(citation)
                self.assertEqual(sealed.exception.response.status_code, 403)
                session.close()

    def test_reference_identity(self):
        rid = "a" * 32
        for value in (None, "", "WEB-REF-0001", "REF-0001&ref_id=REF-0002", "REF-0001\n"):
            with self.assertRaises(ValueError):
                Review(None, rid).document_reference(value)
        passage = dict(ref_id="REF-0001", document_id="example", location={}, text_excerpt="Sample")
        data = dict(run_id=rid, index_present=True, count=1, references=[passage])
        for override in (dict(run_id="b" * 32), dict(index_present=False), dict(count=True),
                         dict(count=2, references=[passage, passage]), dict(index_present=True, count=0, references=[]),
                         dict(references=[dict(passage, ref_id="REF-0002")]),
                         dict(references=[dict(passage, document_id="")]),
                         dict(references=[dict(passage, text_excerpt=None)]),
                         dict(references=[dict(passage, location=None)])):
            def respond(request):
                self.assertEqual(request.url.query, b"ref_id=REF-0001")
                return httpx.Response(200, json=dict(data, **override))
            with httpx.Client(base_url="https://example.invalid", transport=httpx.MockTransport(respond)) as session:
                with self.assertRaises(ValueError):
                    Review(session, rid).document_reference("REF-0001")

    def test_undated_partition(self):
        rid = "a" * 32
        row = dict(filename="a.md", date_source="unresolved")
        data = dict(run_id=rid, undated=[row], excluded=[row], reviewed_anyway=[],
                    undated_count=1, excluded_count=1)
        for change in (dict(undated_count=True), dict(excluded_count=2), dict(reviewed_anyway=[row]),
                       dict(excluded=[], excluded_count=0), dict(undated=[row, row], undated_count=2),
                       dict(excluded=[dict(row, date_source="other")]), dict(reviewed_anyway=None),
                       dict(excluded=[None]), dict(run_id="b"*32)):
            transport = httpx.MockTransport(lambda req: httpx.Response(200, json=dict(data, **change)))
            with httpx.Client(transport=transport, base_url="https://example.invalid") as session:
                with self.assertRaises(ValueError):
                    Review(session, rid).undated_documents()

    def test_invalid_review_lists(self):
        rid = "a" * 32
        for method, field, count in ((Review.pairs, "documents", "document_count"),
                                     (Review.contract_violations, "violations", "count"),
                                     (Review.amendments, "amendments", "count"),
                                     (Review.amendment_refusals, "refusals", "count")):
            for identity, rows, total in (("b"*32, [], 0), (rid, [], 1), (rid, [], False),
                                          (rid, [None], 1), (rid, {}, 0)):
                body = {"run_id": identity, field: rows, count: total}
                transport = httpx.MockTransport(lambda req: httpx.Response(200, json=body))
                with httpx.Client(transport=transport, base_url="https://example.invalid") as session:
                    with self.assertRaises(ValueError):
                        method(Review(session, rid))

    def test_rejects_wrong_run_and_bad_counts(self):
        rid = "a" * 32
        for body in (dict(run_id="b"*32, findings=[], count=0),
                     dict(run_id=rid, findings=[], count=1)):
            transport = httpx.MockTransport(lambda req: httpx.Response(200, json=body))
            with httpx.Client(transport=transport, base_url="https://example.invalid") as session:
                with self.assertRaises(ValueError):
                    Review(session, rid).findings()

    def test_older_server_cannot_mark_an_empty_archive_complete(self):
        rid = "a" * 32
        headers = {"X-Shimmer-Partial": "false", "X-Shimmer-Review-Coverage": "complete",
                   "Content-Disposition": f'attachment; filename="{rid}_deliverables.zip"'}
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            archive.writestr("folder/", b"")
        for payload in (data.getvalue(), b"invalid"):
            transport = httpx.MockTransport(lambda req: httpx.Response(200, content=payload, headers=headers))
            with httpx.Client(transport=transport, base_url="https://example.invalid") as session:
                with self.assertRaises(ValueError):
                    Review(session, rid).deliverables()

    def test_paths_and_redirects(self):
        with self.assertRaises(ValueError):
            Review(None, "../other")
        def redirect(req):
            self.assertEqual(req.url.host, "example.invalid")
            return httpx.Response(302, headers={"Location": "https://other.invalid/"})
        with httpx.Client(base_url="https://example.invalid", follow_redirects=True,
                          transport=httpx.MockTransport(redirect)) as session:
            with self.assertRaises(httpx.HTTPStatusError):
                Review(session, "20261218_120000__123abc").status()


if __name__ == "__main__":
    unittest.main()

# Project Shimmer Python client

Install from the repository root with `python -m pip install ./python_client`.
Python 3.9 or later is required. The client has no runtime dependencies of
its own. Supply a synchronous HTTPX-compatible session with its base URL
and authentication already set by the host application. The application
owns the session and closes it. Use a trusted local server or verified HTTPS.

```python
from shimmer_client import Review

def inspect_review(session, run_id):
    review = Review(session, run_id)
    status = review.status()
    dates = review.undated_documents()
    for doc in dates["excluded"]:
        print("Outside review", doc["filename"])
    for doc in dates["reviewed_anyway"]:
        print("Included without date", doc["filename"])
    for failure in review.contract_violations():
        print("Unusable response", failure["agent"], failure["missing_fields"])
    for doc in review.pairs():
        print(doc["document_id"], doc["undecided_count"])
    for change in review.amendments():
        print(change["doc_id"], change["finding_unit_id"], change["action"])
    for refusal in review.amendment_refusals():
        print(refusal["doc_id"], refusal["unit_id"], refusal["reason"])
    for item in review.findings():
        print(item["doc_id"], item["unit_id"], item["record_verdict"])
    if status["state"] == "stopped" and status["outcome"] == "succeeded":
        delivery = review.deliverables()
        if delivery.complete:
            return delivery.content
    return None
```

An empty date report can also mean that the server has no readable date
record. Check the intended document list separately. A failed call may
have no document identifier. Review those events at the run level.

To inspect one document citation from a finding's `source_refs`, pass its
`REF-` identifier to `review.document_reference(ref_id)`. The result includes
`document_id`, `location` and the stored `text_excerpt`. An excerpt may be
empty or clipped. Keep it private and check the source before acting.
The method returns `None` if the run has no index. An unknown citation
in an existing index raises HTTP 404. Sealed runs return HTTP 403.
Web citations (`WEB-REF-`) belong to a separate index and are rejected
before any request. No external website is contacted.

Proposals and refusals come from separate records. A finding can still
require attention when there are no proposed changes. Each request reads
the current state. For a stable comparison, wait for the review to finish.

This read-only client does not install or start a server, submit documents,
or load a model. Each method makes one request. HTTP errors propagate,
including a missing archive. Invalid identities and inconsistent responses
raise ValueError. A running review can have no findings or a partial ZIP.
The client rejects archives that contain no files, even if an older server
marks the review complete. It checks the directory without extracting files
or verifying their contents. Archive bytes stay in memory. Treat them as private.
Use `delivery.complete` to require both process success and recorded review
coverage. Older servers report unknown coverage. A complete review can
still contain errors and requires human review before sharing.

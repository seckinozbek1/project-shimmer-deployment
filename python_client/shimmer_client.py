"""Read saved Shimmer results using the caller's authenticated HTTP session."""
import io
import re
import zipfile
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Delivery:
    run_id: str
    partial: bool
    content: bytes = field(repr=False)
    review_coverage: str = "unknown"

    @property
    def complete(self) -> bool:
        return not self.partial and self.review_coverage == "complete"


class Review:
    """Bind a single run to an existing synchronous HTTPX-compatible client."""

    def __init__(self, session, run_id: str):
        if not re.fullmatch(r"[0-9a-f]{32}|[0-9]{8}_[0-9]{6}__[0-9a-f]{6}", run_id):
            raise ValueError("Invalid Shimmer run identifier")
        self._session = session
        self._run_id = run_id

    def _get(self, suffix):
        response = self._session.get("/runs/" + self._run_id + suffix, follow_redirects=False)
        response.raise_for_status()
        if response.status_code != 200:
            raise ValueError("Unexpected Shimmer response status")
        return response

    def _record(self, suffix):
        data = self._get(suffix).json()
        if not isinstance(data, dict) or data.get("run_id") != self._run_id:
            raise ValueError("Shimmer result identity mismatch")
        return data

    def status(self):
        """Return the server's current state, outcome and document progress."""
        return self._record("")

    def _rows(self, suffix, field_name, count_key="count"):
        data = self._record(suffix)
        rows = data.get(field_name)
        if (not isinstance(rows, list) or type(data.get(count_key)) is not int
                or data[count_key] != len(rows) or not all(isinstance(r, dict) for r in rows)):
            raise ValueError(f"Inconsistent Shimmer {field_name}")
        return rows

    def findings(self):
        """Return current records. An empty list alone does not imply success."""
        return self._rows("/findings", "findings")

    def document_reference(self, ref_id: str):
        """Read one stored document passage. None means there is no index yet."""
        if not isinstance(ref_id, str) or not re.fullmatch(r"REF-[0-9]{4,}", ref_id):
            raise ValueError("Expected a document reference identifier")
        data = self._record("/references?ref_id=" + ref_id)
        present, count, rows = data.get("index_present"), data.get("count"), data.get("references")
        if (type(present) is not bool or type(count) is not int or not isinstance(rows, list)
                or count != len(rows) or count != int(present)):
            raise ValueError("Inconsistent Shimmer reference index")
        if not present:
            return None
        entry = rows[0]
        if (not isinstance(entry, dict) or entry.get("ref_id") != ref_id
                or not isinstance(entry.get("document_id"), str) or not entry["document_id"].strip()
                or not isinstance(entry.get("location"), dict)
                or not isinstance(entry.get("text_excerpt"), str)):
            raise ValueError("Invalid Shimmer reference or passage")
        return entry

    def pairs(self):
        """Return per-document rule coverage, including undecided pairings."""
        return self._rows("/pairs", "documents", "document_count")

    def amendments(self):
        """Return proposed changes for documents with saved review data."""
        return self._rows("/amendments", "amendments")

    def amendment_refusals(self):
        """Return recorded reasons why a finding could not produce a change."""
        return self._rows("/amendment-refusals", "refusals")

    def contract_violations(self):
        """Return unusable agent responses. These events are not tied to a document."""
        return self._rows("/contract-violations", "violations")

    def undated_documents(self):
        """Separate undated exclusions from undated files retained for review."""
        data = self._record("/undated-documents")
        groups = {}
        for field_name in ("undated", "excluded", "reviewed_anyway"):
            records = data.get(field_name)
            if not isinstance(records, list):
                raise ValueError("Missing undated document list")
            group = {}
            for item in records:
                name = item.get("filename") if isinstance(item, dict) else None
                if not isinstance(name, str) or not name.strip() or name in group:
                    raise ValueError("Invalid undated document identity")
                group[name] = item
            groups[field_name] = group
        for key in ("undated", "excluded"):
            count = data.get(key + "_count")
            if type(count) is not int or count != len(groups[key]):
                raise ValueError("Inconsistent undated document count")
        excluded, kept = groups["excluded"], groups["reviewed_anyway"]
        if excluded.keys() & kept.keys() or (excluded | kept) != groups["undated"]:
            raise ValueError("Inconsistent undated document coverage")
        return data

    def deliverables(self) -> Delivery:
        """Return the archive in memory. Never extract or overwrite local files."""
        response = self._get("/deliverables")
        state = response.headers.get("X-Shimmer-Partial")
        if state not in ("true", "false"):
            raise ValueError("Unknown Shimmer delivery state")
        suffix = "partial" if state == "true" else "deliverables"
        expected = f'attachment; filename="{self._run_id}_{suffix}.zip"'
        if response.headers.get("Content-Disposition") != expected:
            raise ValueError("Shimmer delivery identity or state mismatch")
        try:
            with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
                if not any(not entry.is_dir() for entry in archive.infolist()):
                    raise ValueError("Shimmer archive contains no files")
        except zipfile.BadZipFile as exc:
            raise ValueError("Expected a ZIP archive") from exc
        coverage = response.headers.get("X-Shimmer-Review-Coverage", "unknown")
        if coverage not in ("complete", "incomplete", "running", "unknown"):
            coverage = "unknown"
        return Delivery(self._run_id, state == "true", response.content, coverage)

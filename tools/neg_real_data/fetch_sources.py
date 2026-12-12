"""Fetch one bill's public sources into an on-disk cache.

Every response is stored as raw bytes with its URL, time and SHA-256, and a
stored response is never fetched again, so a rerun needs no network.
"""
import argparse
import datetime
import hashlib
import html
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "Mozilla/5.0 (compatible; research-data-builder/1.0)"
BILLS = "https://bills-api.parliament.uk/api/v1"
HANSARD = "https://hansard-api.parliament.uk"


def clean_html(value):
    """The words of an HTML fragment, one line per block."""
    value = re.sub(r"(?i)<br\s*/?>|</(?:p|div|tr|li)>", "\n", value)
    for _ in range(2):      # some records escape their markup once more
        value = html.unescape(re.sub(r"<[^>]+>", "", value.replace("</td>", " ")))
    value = re.sub(r"</?(?:b|i|em|strong|span|p)\b[^>]*>", "", value)
    return "\n".join(x for x in (re.sub(r"[ \t\xa0]+", " ", y).strip() for y in value.split("\n")) if x)


class CacheError(RuntimeError):
    """A cached response is missing, or does not match its recorded digest."""


class Cache:
    def __init__(self, folder, offline=False, pause=1.0):
        self.folder = pathlib.Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.index_path = self.folder / "index.jsonl"
        self.offline = offline
        self.pause = pause
        self.index = {}
        if self.index_path.exists():
            for line in self.index_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    self.index[row["url"]] = row

    def get(self, url):
        row = self.index.get(url)
        if row:
            body = (self.folder / row["file"]).read_bytes()
            if hashlib.sha256(body).hexdigest() != row["sha256"]:
                raise CacheError("cached bytes changed: " + url)
            return body
        if self.offline:
            raise CacheError("not in the cache: " + url)
        time.sleep(self.pause)
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(request, timeout=60) as reply:
                body = reply.read()
                kind = reply.headers.get("Content-Type", "")
        except urllib.error.HTTPError as err:
            # A refusal is final: no other client, no other identity, no retry.
            raise CacheError(f"the server refused ({err.code}), stop and ask the operator: {url}") from err
        return self.put(url, body, kind)

    def put(self, url, body, kind=""):
        """Store one response."""
        name = hashlib.sha256(url.encode("utf-8")).hexdigest()[:24] + ".raw"
        (self.folder / name).write_bytes(body)
        row = {
            "url": url,
            "file": name,
            "fetched_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sha256": hashlib.sha256(body).hexdigest(),
            "bytes": len(body),
            "content_type": kind,
        }
        with self.index_path.open("a", encoding="utf-8") as out:
            out.write(json.dumps(row) + "\n")
        self.index[url] = row
        return body

    def json(self, url):
        return json.loads(self.get(url))


def amendments(cache, bill, stage):
    """Every amendment of a stage, with the full record of each."""
    base = f"{BILLS}/Bills/{bill}/Stages/{stage}/Amendments"
    listed, skip = [], 0
    while True:
        page = cache.json(f"{base}?Skip={skip}&Take=40")
        listed += page["items"]
        skip += len(page["items"])
        if not page["items"] or skip >= page["totalResults"]:
            break
    out = []
    for item in listed:
        url = f"{base}/{item['amendmentId']}"
        out.append(dict(item, detail=cache.json(url), source_url=url))
    return out


def sittings(cache, cfg):
    """The committee's Hansard sittings in date and sitting order."""
    h = cfg["hansard"]
    query = urllib.parse.urlencode({
        "queryParameters.searchTerm": h["search_term"],
        "queryParameters.house": h.get("house", "Commons"),
        "queryParameters.startDate": h["start"],
        "queryParameters.endDate": h["end"],
        "queryParameters.take": 100,
    })
    found = cache.json(f"{HANSARD}/search/debates.json?{query}")["Results"]
    out, seen = [], set()
    for row in found:
        ext = row["DebateSectionExtId"]
        if row["DebateSection"] != h["section"] or h["title_contains"] not in row["Title"] or ext in seen:
            continue
        seen.add(ext)
        url = f"{HANSARD}/debates/debate/{ext}.json"
        out.append(dict(row, source_url=url, debate=cache.json(url)))

    def start(row):
        times = [i["Value"] for i in row["debate"]["Items"] if i["ItemType"] == "Timestamp"]
        return row["SittingDate"], times[0].zfill(8) if times else ""

    out.sort(key=start)
    for n, row in enumerate(out, 1):
        row["no"] = n
    return out


def load_all(cfg, cache):
    bill = cfg["bill_id"]
    return {
        "bill": cache.json(f"{BILLS}/Bills/{bill}"),
        "stages": cache.json(f"{BILLS}/Bills/{bill}/Stages"),
        "stages_tail": cache.json(f"{BILLS}/Bills/{bill}/Stages/{cfg['committee_stage_id']}"),
        "publications": cache.json(f"{BILLS}/Bills/{bill}/Publications"),
        "before": cache.get(cfg["print_before"]["url"]),
        "after": cache.get(cfg["print_after"]["url"]),
        "report": cache.get(cfg["print_report"]["url"]) if cfg.get("print_report") else None,
        "amendments": amendments(cache, bill, cfg["committee_stage_id"]),
        "sittings": sittings(cache, cfg),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--data", required=True, help="data folder; the cache goes in its cache/ folder")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    cfg = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    cache = Cache(pathlib.Path(args.data) / "cache", offline=args.offline)
    got = load_all(cfg, cache)
    print(len(got["amendments"]), "amendments;", len(got["sittings"]), "sittings;", len(cache.index), "cached responses")
    for s in got["sittings"]:
        print(s["SittingDate"][:10], s["Title"], len(s["debate"]["Items"]), "items", len(s["debate"]["ChildDebates"]), "child debates")


if __name__ == "__main__":
    main()

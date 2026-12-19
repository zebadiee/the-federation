"""mados workshop — reference nugget-ingest API (implements shared/contract.md v2).

Single-file FastAPI reference implementation. Not the production surface: the
production ingest lives with the workshop pipeline (ATLAS ~/declanos/srv).
This file is the executable form of the contract — validation rules here ARE
the contract's invariants.

Run:  env -u PYTHONPATH uv run --with fastapi uvicorn server:app --port 8411
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError

SCHEMA_V2 = "mados.nuggets.v2"
CHANNELS = {"github", "youtube", "reddit", "web", "internal"}
PRIORITIES = {"TIER_1_UTILITY", "TIER_2_DISCOVERY"}
LIFECYCLE = ["TRIAGED", "EVIDENCE_PENDING", "ASSESSED", "MADOS_CANDIDATE"]
AUTHORITY = {"NONE", "ADVISORY", "OPERATOR"}
SHA_RE = re.compile(r"^[0-9a-f]{64}$")

app = FastAPI(title="mados nugget-ingest (contract reference)")

STORE = Path(__file__).with_name("store.jsonl")


def _err(field: str, detail: str) -> HTTPException:
    return HTTPException(status_code=422, detail={"error": detail, "field": field})


def validate_nugget(n: dict[str, Any]) -> str:
    """Enforce shared/contract.md §2. Returns the derived content-addressed id."""
    if n.get("schema") != SCHEMA_V2:
        raise _err("schema", f"must be {SCHEMA_V2}")
    sha = n.get("sha256")
    if not isinstance(sha, str) or not SHA_RE.match(sha):
        raise _err("sha256", "required, 64-hex lowercase")
    derived = f"nugget-{sha[:10]}"
    if n.get("id") != derived:
        raise _err("id", f"must be content-addressed {derived}")
    if n.get("channel") not in CHANNELS:
        raise _err("channel", f"one of {sorted(CHANNELS)}")
    if not isinstance(n.get("title"), str) or not n["title"]:
        raise _err("title", "required human label")
    src = n.get("source")
    if not isinstance(src, dict) or not (src.get("url") or src.get("native_id") or src.get("canonical_path")):
        raise _err("source", "at least one locator required")
    prov = n.get("provenance")
    auth = n.get("authority")
    if auth not in AUTHORITY:
        raise _err("authority", f"one of {sorted(AUTHORITY)}")
    if prov is None and auth != "NONE":
        raise _err("authority", "no provenance block ⇒ authority must be NONE")
    if n.get("priority") not in PRIORITIES:
        raise _err("priority", f"one of {sorted(PRIORITIES)}")
    rs = n.get("relevance_score")
    if not isinstance(rs, (int, float)) or not 0 <= rs <= 1:
        raise _err("relevance_score", "number 0..1 (advisory)")
    if n.get("lifecycle") not in LIFECYCLE:
        raise _err("lifecycle", f"one of {LIFECYCLE}")
    verdict = n.get("verdict")
    if verdict is not None:
        if not isinstance(verdict, dict) or "disposition" not in verdict:
            raise _err("verdict", "object with disposition (audit only)")
    return derived


def _load_store() -> list[dict]:
    if not STORE.exists():
        return []
    return [json.loads(line) for line in STORE.read_text().splitlines() if line.strip()]


@app.post("/v1/nuggets", status_code=201)
async def ingest_one(nugget: dict):
    try:
        validate_nugget(nugget)
    except ValidationError as e:  # pydantic-level, if ever used
        raise _err("body", e.errors()[0].get("msg", "invalid"))
    with STORE.open("a") as f:
        f.write(json.dumps(nugget, sort_keys=True) + "\n")
    return {"id": f"nugget-{nugget['sha256'][:10]}"}


@app.post("/v1/nuggets/batch", status_code=201)
async def ingest_batch(batch: list[dict]):
    if len(batch) > 500:
        raise _err("batch", "max 500 entries")
    seen: set[str] = set()
    for i, n in enumerate(batch):
        try:
            validate_nugget(n)
        except HTTPException as e:
            detail = dict(e.detail) if isinstance(e.detail, dict) else {"error": str(e.detail)}
            detail["index"] = i
            raise HTTPException(status_code=422, detail=detail)
        # all-or-nothing: reject duplicates inside one batch
        key = n["sha256"]
        if key in seen:
            raise HTTPException(status_code=422, detail={"error": "duplicate sha256 in batch", "field": "sha256", "index": i})
        seen.add(key)
    with STORE.open("a") as f:
        for n in batch:
            f.write(json.dumps(n, sort_keys=True) + "\n")
    return {"accepted": len(batch)}


@app.get("/v1/nuggets")
async def list_nuggets(channel: str | None = None, lifecycle: str | None = None, authority: str | None = None):
    rows = _load_store()
    if channel:
        rows = [r for r in rows if r.get("channel") == channel]
    if lifecycle:
        rows = [r for r in rows if r.get("lifecycle") == lifecycle]
    if authority:
        rows = [r for r in rows if r.get("authority") == authority]
    return {"count": len(rows), "nuggets": rows}


@app.get("/v1/nuggets/{nid}")
async def get_nugget(nid: str):
    for r in _load_store():
        if r.get("id") == nid:
            return r
    raise HTTPException(status_code=404, detail="not found")


class Transition(BaseModel):
    lifecycle: str
    operator: str = "operator"


@app.patch("/v1/nuggets/{nid}/lifecycle")
async def transition(nid: str, body: Transition):
    if body.lifecycle not in LIFECYCLE:
        raise _err("lifecycle", f"one of {LIFECYCLE}")
    rows = _load_store()
    idx = next((i for i, r in enumerate(rows) if r.get("id") == nid), None)
    if idx is None:
        raise HTTPException(status_code=404, detail="not found")
    if rows[idx].get("authority") != "OPERATOR":
        raise HTTPException(status_code=403, detail={"error": "only authority=OPERATOR may transition lifecycle", "field": "authority"})
    rows[idx]["lifecycle"] = body.lifecycle
    rows[idx]["lifecycle_by"] = body.operator
    STORE.write_text("\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n")
    return {"id": nid, "lifecycle": body.lifecycle}
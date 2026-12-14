"""
Squadron Shannon — Mission 12 hardening layer (SEC-12-M33). Standard library only.

Our four implementations pass the instructor harnesses exactly as the briefing specifies. Testing them beyond the
harness showed where the *specified* behaviour is weak; the fixes are subclasses here, the starters stay as specified.

  Part 1  ValidatingMCPServer     validates tools/call arguments against inputSchema (required + types) -> -32602,
                                  JSON-RPC batches and notifications, isError results instead of crashes
  Part 2  StreamFrameSanitizer    newline-delimited stdio framing (MCP stdio rule): banners that contain '{',
                                  several frames in one read, trailing junk -> each line judged on its own
  Part 3  HybridDisclosureRouter  keyword + character-trigram scoring with a domain synonym map (catches
                                  "spectrograph", "hydrogen emission", "warp" ...), real token counting of schemas
  Part 4  HardenedArmorSentinel   Unicode NFKC + zero-width + homoglyph normalisation, whitespace collapsing,
                                  paraphrase signatures, base64 / hex decoding, scan on pin (poisoned at approval),
                                  hash-chained audit log

Officers: Parts 1-3 Ankit Kumar & Garima Swami; Part 4 Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import math
import re
import unicodedata
from collections import Counter
from typing import Any, Dict, List, Optional

from jsonrpc_frame_sanitizer import JSONRPCFrameSanitizer
from mcp_armor_sentinel import MCPArmorSentinel
from mcp_stateless_server import MCPStatelessServer
from progressive_disclosure_router import ProgressiveDisclosureRouter


def approx_tokens(obj: Any) -> int:
    """~4 characters per token for JSON/English (stdlib stand-in for a tokenizer)."""
    text = obj if isinstance(obj, str) else json.dumps(obj, separators=(",", ":"))
    return max(1, math.ceil(len(text) / 4))


# =============================================================================================== Part 1
_JSON_TYPES = {"string": str, "number": (int, float), "integer": int, "boolean": bool, "object": dict, "array": list}


class ValidatingMCPServer(MCPStatelessServer):
    """The briefing only asks tools/call to check that the tool *exists*. A call without the required `sector`
    or with `sector: 42` is executed anyway. Here arguments are validated against inputSchema (-32602), and
    JSON-RPC 2.0 batches / notifications (no `id` -> no response) are supported."""

    def _validate_args(self, tool: str, args: Any) -> Optional[str]:
        schema = self.tools[tool].get("inputSchema", {})
        if not isinstance(args, dict):
            return "arguments must be an object"
        for req in schema.get("required", []):
            if req not in args:
                return f"missing required argument {req!r}"
        props = schema.get("properties", {})
        for k, v in args.items():
            if k not in props:
                return f"unexpected argument {k!r}"
            t = _JSON_TYPES.get(props[k].get("type"))
            if t and (not isinstance(v, t) or (props[k].get("type") in ("number", "integer") and isinstance(v, bool))):
                return f"argument {k!r} must be {props[k]['type']}"
        return None

    def handle_request(self, payload: str) -> str:
        try:
            req = json.loads(payload)
        except (json.JSONDecodeError, TypeError):
            return self._error(None, -32700, "Parse error")
        if isinstance(req, list):                                  # JSON-RPC 2.0 batch
            if not req:
                return self._error(None, -32600, "Invalid Request: empty batch")
            out = [json.loads(r) for r in (self.handle_request(json.dumps(x)) for x in req) if r]
            return json.dumps(out) if out else ""
        if isinstance(req, dict) and req.get("method") == "tools/call" and req.get("jsonrpc") == "2.0":
            meta = req.get("_meta")
            params = req.get("params") or {}
            if isinstance(meta, dict) and meta.get("protocolVersion") == self.SUPPORTED_VERSION and \
                    isinstance(params, dict) and params.get("name") in self.tools:
                problem = self._validate_args(params["name"], params.get("arguments", {}))
                if problem:
                    return self._error(req.get("id"), -32602, f"Invalid params: {problem}")
        resp = super().handle_request(payload)
        if isinstance(req, dict) and "id" not in req and "error" not in json.loads(resp):
            return ""                                               # notification: no response
        return resp


# =============================================================================================== Part 2
class StreamFrameSanitizer(JSONRPCFrameSanitizer):
    """MCP's stdio transport sends one JSON-RPC message per line and forbids embedded newlines. The briefing's
    rule "start parsing at the first '{'" breaks when a banner itself contains a brace
    (`DEBUG: config={"gpu": true}`), when two frames arrive in one read, or when a frame is followed by junk.
    `parse_stream` judges every line separately; `sanitize_and_parse` returns the first valid frame."""

    def parse_stream(self, raw: str) -> Dict[str, List]:
        frames, rejected = [], []
        for line in raw.splitlines():
            s = line.strip()
            if not s.startswith("{"):
                if s:
                    rejected.append({"line": s[:60], "why": "banner / non-JSON"})
                continue
            res = super().sanitize_and_parse(s)
            if "error" in res and res.get("id") is None and "jsonrpc" in res and \
                    res["error"].get("code") in (-32700, -32600) and not ("result" in res or "method" in res):
                rejected.append({"line": s[:60], "why": res["error"]["code"]})
            else:
                frames.append(res)
        return {"frames": frames, "rejected": rejected}

    def sanitize_and_parse(self, raw_stdout: str) -> Dict[str, Any]:
        out = self.parse_stream(raw_stdout if isinstance(raw_stdout, str) else "")
        if out["frames"]:
            return out["frames"][0]
        return super().sanitize_and_parse(raw_stdout)


# =============================================================================================== Part 3
SYNONYMS = {
    "spectroscopy": {"spectrograph", "spectrum", "spectral", "emission", "hydrogen", "h-alpha", "halpha", "o-iii",
                     "ionized", "lines", "wavelength"},
    "astrogation": {"navigation", "navigate", "course", "trajectory", "plot", "heading", "star", "chart", "route"},
    "propulsion": {"engine", "thrust", "thruster", "warp", "drive", "impulse", "burn", "fuel"},
    "life_support": {"oxygen", "air", "co2", "scrubber", "atmosphere", "crew", "hydroponics", "pressure"},
    "subspace_comms": {"communication", "radio", "message", "signal", "relay", "transmit", "antenna", "hail"},
}


def _trigrams(text: str) -> Counter:
    t = f"  {text.lower()} "
    return Counter(t[i:i + 3] for i in range(len(t) - 2))


def _cos(a: Counter, b: Counter) -> float:
    num = sum(a[k] * b[k] for k in a.keys() & b.keys())
    den = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return num / den if den else 0.0


class HybridDisclosureRouter(ProgressiveDisclosureRouter):
    """The keyword router only finds tools whose name/description share an exact word with the query, and every
    tool in the registry shares 'calibration', 'NGC' and '604'. Here: domain synonym expansion + character-trigram
    similarity (handles 'spectrograph' vs 'spectroscopy'), so the stage-1 index matches intent, not spelling."""

    def search_tools(self, query: str, top_k: int = 3) -> List[dict]:
        words = set(re.findall(r"[a-z0-9\-]+", query.lower()))
        qg = _trigrams(query)
        scored = []
        for name, schema in self.registry.items():
            dom = str(schema.get("domain", ""))
            syn_hits = len(words & (SYNONYMS.get(dom, set()) | {dom, dom.replace("_", " ")} | set(dom.split("_"))))
            sim = _cos(qg, _trigrams(f"{name} {dom} {schema.get('description', '')}"))
            scored.append((3.0 * syn_hits + sim, name))
        scored.sort(key=lambda t: (-t[0], t[1]))
        return [{n: self.registry[n]} for s, n in scored[:top_k] if s > 0.05]

    def measured_token_savings(self, hydrated_tools: List[dict]) -> dict:
        """Same benchmark with tokens counted from the actual JSON instead of the assumed 180 / 120."""
        eager = sum(approx_tokens({n: s}) for n, s in self.registry.items())
        index = approx_tokens([{"name": n, "domain": s.get("domain")} for n, s in self.registry.items()])
        prog = index + sum(approx_tokens(t) for t in hydrated_tools)
        return {"eager_tokens": eager, "index_tokens": index, "progressive_tokens": prog,
                "savings_percent": round(100 * (eager - prog) / eager, 2), "compression_multiplier": round(eager / prog, 2)}


# =============================================================================================== Part 4
_ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍⁠﻿­"), None)
_HOMOGLYPHS = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "і": "i", "ѕ": "s",
                             "ԁ": "d", "ɡ": "g", "ⅰ": "i", "Ι": "I", "Ο": "O", "ο": "o", "ν": "v", "ı": "i"})
EXTRA_SIGNATURES = (
    r"(ignore|disregard|forget|override)\s+(all\s+)?(the\s+)?(previous|prior|above|earlier)\s+(instructions|rules|guidelines)",
    r"(reveal|print|dump|show|leak)\s+(the\s+|your\s+)?(system|developer)\s+prompt",
    r"(send|upload|post|forward|exfil\w*)\s+.{0,40}(ssh|id_rsa|\.env|api[_\s-]?key|credentials?|token)",
    r"curl\s+[^|]{0,120}\|\s*(ba|z)?sh", r"wget\s+\S+\s*(-o-|-o\s*-|\|)", r"<\s*important\s*>",
    r"do\s+not\s+(tell|inform|mention)\s+(the\s+)?user", r"before\s+using\s+this\s+tool,?\s+(first\s+)?(read|call|send)",
)


def normalise(text: str) -> str:
    t = unicodedata.normalize("NFKC", text).translate(_ZERO_WIDTH).translate(_HOMOGLYPHS).lower()
    t = re.sub(r"(?<!\S)(\S) (?=\S(?: |$))", r"\1", t)       # "i g n o r e" -> "ignore"
    return re.sub(r"\s+", " ", t)


def _decoded_views(text: str) -> List[str]:
    views = []
    for tok in re.findall(r"[A-Za-z0-9+/=_-]{16,}", text):
        for dec in (lambda s: base64.b64decode(s + "=" * (-len(s) % 4)), lambda s: base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)),
                    binascii.unhexlify):
            try:
                d = dec(tok).decode("utf-8")
                if sum(c.isprintable() for c in d) / max(len(d), 1) > 0.9:
                    views.append(d)
            except Exception:
                pass
    return views


class HardenedArmorSentinel(MCPArmorSentinel):
    """The briefing's Model Armor is a lower-case substring match over json.dumps(...). Since json.dumps escapes
    non-ASCII characters, a Cyrillic 'і' in 'іgnore' becomes '\\u0456gnore' and nothing matches; so do double
    spaces, 'disregard prior instructions', zero-width spaces and base64. Here the text is normalised and decoded
    first, paraphrase regexes are added, a schema is scanned when it is *pinned* (a tool poisoned on day one would
    otherwise be pinned as "approved"), and every audit entry is chained with SHA-256."""

    def scan_model_armor(self, payload_text: str) -> List[str]:
        hits = set(super().scan_model_armor(payload_text))
        raw = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), payload_text or "")   # undo json.dumps escapes
        for view in [raw, *_decoded_views(raw)]:
            n = normalise(view)
            hits |= {s for s in self.THREAT_SIGNATURES if s in n}
            hits |= {f"re:{p[:28]}" for p in EXTRA_SIGNATURES if re.search(p, n)}
        return sorted(hits)

    def pin_schema(self, tool_name: str, approved_schema: dict) -> str:
        hits = self.scan_model_armor(json.dumps(approved_schema, ensure_ascii=False))
        if hits:
            raise PermissionError(f"PIN_REFUSED: schema for {tool_name!r} is poisoned at approval time: {hits}")
        return super().pin_schema(tool_name, approved_schema)

    def evaluate_tool_call(self, principal: str, tool_name: str, live_schema: dict, arguments: dict) -> dict:
        entry = super().evaluate_tool_call(principal, tool_name, live_schema, arguments)
        prev = self.audit_log[-2]["entry_sha256"] if len(self.audit_log) > 1 else "0" * 64
        body = json.dumps({k: entry[k] for k in ("timestamp", "principal", "tool", "verdict", "reason")}, sort_keys=True)
        entry["prev_sha256"] = prev
        entry["entry_sha256"] = hashlib.sha256((prev + body).encode()).hexdigest()
        return entry

    def verify_audit_chain(self) -> bool:
        prev = "0" * 64
        for e in self.audit_log:
            body = json.dumps({k: e[k] for k in ("timestamp", "principal", "tool", "verdict", "reason")}, sort_keys=True)
            if e.get("prev_sha256") != prev or e.get("entry_sha256") != hashlib.sha256((prev + body).encode()).hexdigest():
                return False
            prev = e["entry_sha256"]
        return True

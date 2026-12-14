"""
Mission 12 — Part 2: Communications & Protocol Officer (Starter Template)
JSON-RPC 2.0 Frame Validator & stdio Banner Sanitizer (Ship Anomaly 12 Defense)
Waypoint: SEC-12-M33 (Triangulum Galaxy / NGC 604)

Instructions:
Implement the `# TODO` block in `JSONRPCFrameSanitizer.sanitize_and_parse`, then run:
    python jsonrpc_frame_sanitizer.py
All assertions in the verification harness at the bottom must pass.
"""

import json
from typing import Any, Dict


class JSONRPCFrameSanitizer:
    """Strips non-JSON stdout banner pollution and enforces strict JSON-RPC 2.0 compliance."""

    def sanitize_and_parse(self, raw_stdout: str) -> Dict[str, Any]:
        """
        Sanitize a raw stdio line/buffer and validate strict JSON-RPC 2.0 framing.

        Requirements:
        1. Strip any prepended non-JSON diagnostic text (e.g. `INFO:` / `DEBUG:` banners)
           by locating the start of the JSON object (`'{'`). If none is found, return a
           JSON-RPC `-32700` Parse error dict.
        2. Parse the JSON substring. On `json.JSONDecodeError`, return a `-32700` Parse error dict.
        3. Validate that the parsed frame is a dict with `frame.get("jsonrpc") == "2.0"`.
           Otherwise return a `-32600` Invalid Request dict.
        4. Enforce structural validity: a valid frame must have at least one of `"method"`,
           `"result"`, or `"error"`, and MUST NOT contain both `"result"` and `"error"`
           simultaneously. Otherwise return a `-32600` Invalid Request dict.
        5. Return the validated frame dict.
        """
        # Squadron Shannon implementation (Protocol Officer: Ankit Kumar & Garima Swami)
        def err(code: int, message: str) -> Dict[str, Any]:
            return {"jsonrpc": "2.0", "id": None, "error": {"code": code, "message": message}}

        start = raw_stdout.find("{") if isinstance(raw_stdout, str) else -1
        if start < 0:
            return err(-32700, "Parse error: no JSON object in stdout")
        try:
            frame = json.loads(raw_stdout[start:])
        except json.JSONDecodeError as exc:
            return err(-32700, f"Parse error: {exc.msg}")
        if not isinstance(frame, dict) or frame.get("jsonrpc") != "2.0":
            return err(-32600, "Invalid Request: jsonrpc must be \"2.0\"")
        if not any(k in frame for k in ("method", "result", "error")):
            return err(-32600, "Invalid Request: frame needs method, result or error")
        if "result" in frame and "error" in frame:
            return err(-32600, "Invalid Request: result and error are mutually exclusive")
        return frame


# ==============================================================================
# VERIFICATION HARNESS (DO NOT MODIFY)
# ==============================================================================
if __name__ == "__main__":
    sanitizer = JSONRPCFrameSanitizer()

    # 1. Polluted stdio stream (banner noise before valid JSON frame)
    polluted = 'INFO: Booting NGC-604 relay...\nDEBUG: Ready\n{"jsonrpc": "2.0", "id": 10, "result": {"status": "ok"}}'
    parsed = sanitizer.sanitize_and_parse(polluted)
    assert parsed["result"]["status"] == "ok", "Failed to strip stdout banner pollution"

    # 2. Corrupt JSON syntax -> -32700 Parse error
    corrupt = '{"jsonrpc": "2.0", "id": 11, "result": '
    assert sanitizer.sanitize_and_parse(corrupt)["error"]["code"] == -32700, "Corrupt JSON must return -32700"

    # 3. Plain text with no JSON object -> -32700 Parse error
    plain_noise = "WARNING: sensor calibration offline"
    assert sanitizer.sanitize_and_parse(plain_noise)["error"]["code"] == -32700, "Non-JSON stdout must return -32700"

    # 4. Missing jsonrpc: "2.0" -> -32600 Invalid Request
    missing_ver = '{"id": 12, "method": "tools/list"}'
    assert sanitizer.sanitize_and_parse(missing_ver)["error"]["code"] == -32600, "Missing jsonrpc 2.0 must return -32600"

    # 5. Both result and error simultaneously -> -32600 Invalid Request
    ambiguous = '{"jsonrpc": "2.0", "id": 13, "result": "ok", "error": {"code": -32000, "message": "fail"}}'
    assert sanitizer.sanitize_and_parse(ambiguous)["error"]["code"] == -32600, "Mutually exclusive result/error violated"

    print("[PASS] Protocol: JSON-RPC 2.0 Frame Validator & stdio Banner Sanitizer Confirmed.")

"""
Mission 12 — Part 1: Systems Architect (Starter Template)
Stateless MCP Server Hub (MCP 2026-07-28 Specification)
Waypoint: SEC-12-M33 (Triangulum Galaxy / NGC 604)

Instructions:
Implement the `# TODO` blocks in `MCPStatelessServer.handle_request`, then run:
    python mcp_stateless_server.py
All assertions in the verification harness at the bottom must pass.
"""

import json
from typing import Any, Dict


class MCPStatelessServer:
    """2026-07-28 compliant stateless MCP Server with per-request _meta validation."""

    SUPPORTED_VERSION = "2026-07-28"

    def __init__(self, replica_id: str = "pod-a"):
        self.replica_id = replica_id
        self.tools: Dict[str, Dict[str, Any]] = {
            "spectroscopy_scan": {
                "description": "Scan ionized hydrogen filaments in Triangulum NGC 604.",
                "inputSchema": {
                    "type": "object",
                    "properties": {"sector": {"type": "string"}},
                    "required": ["sector"],
                },
            },
            "gravity_well_telemetry": {
                "description": "Read local gravitational shear telemetry across Messier 33.",
                "inputSchema": {
                    "type": "object",
                    "properties": {"quadrant": {"type": "string"}},
                    "required": ["quadrant"],
                },
            },
        }
        self.resources: Dict[str, str] = {
            "sensor://ngc604/spectrum": "H-alpha peak: 656.28 nm | O-III doublet: 500.7 nm | Status: NOMINAL",
            "ship://aura/subsystem12": "Universal Tool Gateway & Sensor Interlink — Target Integrity: 85.2%",
        }
        self.prompts: Dict[str, str] = {
            "triangulum_audit": "Audit all active NGC 604 sensor relays and report anomalous JSON-RPC frames."
        }

    def handle_request(self, payload: str) -> str:
        """
        Process a single self-contained JSON-RPC 2.0 MCP request (no sticky session state).

        Requirements:
        1. Parse `payload` as JSON. On `json.JSONDecodeError`, return `_error(None, -32700, "Parse error")`.
        2. Verify `req` is a dict with `req.get("jsonrpc") == "2.0"`. Otherwise return `-32600` (Invalid Request).
        3. Enforce MCP 2026-07-28 Stateless Core: verify `req.get("_meta")` is a dict with
           `protocolVersion == self.SUPPORTED_VERSION`. Otherwise return `-32600`.
        4. Route `method`:
           - `"tools/list"` -> `_success(req_id, {"replica": self.replica_id, "tools": self.tools})`
           - `"tools/call"` -> validate `params["name"]` exists in `self.tools` (else `-32602`),
             and return `_success(req_id, {"replica": self.replica_id, "tool": tool_name, "content": [...]})`
           - `"resources/read"` -> validate `params["uri"]` exists in `self.resources` (else `-32602`),
             and return `_success(req_id, {"replica": self.replica_id, "uri": uri, "text": self.resources[uri]})`
           - `"prompts/get"` -> validate `params["name"]` exists in `self.prompts` (else `-32602`),
             and return `_success(req_id, {"replica": self.replica_id, "name": name, "prompt": self.prompts[name]})`
           - Any unknown method -> `_error(req_id, -32601, ...)`
        """
        # Squadron Shannon implementation (Systems Architect: Ankit Kumar & Garima Swami)
        try:
            req = json.loads(payload)
        except (json.JSONDecodeError, TypeError):
            return self._error(None, -32700, "Parse error")
        if not isinstance(req, dict) or req.get("jsonrpc") != "2.0":
            return self._error(req.get("id") if isinstance(req, dict) else None, -32600, "Invalid Request")
        req_id = req.get("id")
        meta = req.get("_meta")
        if not isinstance(meta, dict) or meta.get("protocolVersion") != self.SUPPORTED_VERSION:
            got = meta.get("protocolVersion") if isinstance(meta, dict) else None
            return self._error(req_id, -32600,
                               f"Invalid Request: _meta.protocolVersion must be {self.SUPPORTED_VERSION} (got {got!r})")
        method = req.get("method")
        params = req.get("params") or {}
        if not isinstance(params, dict):
            return self._error(req_id, -32602, "Invalid params: params must be an object")

        if method == "tools/list":
            return self._success(req_id, {"replica": self.replica_id, "tools": self.tools})
        if method == "tools/call":
            tool_name = params.get("name")
            if tool_name not in self.tools:
                return self._error(req_id, -32602, f"Invalid params: unknown tool {tool_name!r}")
            args = params.get("arguments") or {}
            return self._success(req_id, {
                "replica": self.replica_id,
                "tool": tool_name,
                "content": [{"type": "text",
                             "text": f"{tool_name} executed on {self.replica_id} with {json.dumps(args, sort_keys=True)}"}],
                "isError": False,
            })
        if method == "resources/read":
            uri = params.get("uri")
            if uri not in self.resources:
                return self._error(req_id, -32602, f"Invalid params: unknown resource {uri!r}")
            return self._success(req_id, {"replica": self.replica_id, "uri": uri, "text": self.resources[uri]})
        if method == "prompts/get":
            name = params.get("name")
            if name not in self.prompts:
                return self._error(req_id, -32602, f"Invalid params: unknown prompt {name!r}")
            return self._success(req_id, {"replica": self.replica_id, "name": name, "prompt": self.prompts[name]})
        return self._error(req_id, -32601, f"Method not found: {method!r}")

    def _success(self, req_id: Any, result: Any) -> str:
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": result})

    def _error(self, req_id: Any, code: int, message: str) -> str:
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


# ==============================================================================
# VERIFICATION HARNESS (DO NOT MODIFY)
# ==============================================================================
if __name__ == "__main__":
    pod_a = MCPStatelessServer(replica_id="pod-a")
    pod_b = MCPStatelessServer(replica_id="pod-b")

    # 1. Request routed to Pod A
    list_req = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/list",
        "_meta": {"protocolVersion": "2026-07-28", "capabilities": {"elicitation": True}},
    })
    resp_a = json.loads(pod_a.handle_request(list_req))
    assert "result" in resp_a and "spectroscopy_scan" in resp_a["result"]["tools"], "tools/list failed on Pod A"

    # 2. Stateless Failover: next request routed to Pod B with zero prior handshake
    call_req = json.dumps({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": "spectroscopy_scan", "arguments": {"sector": "SEC-12-M33"}},
        "_meta": {"protocolVersion": "2026-07-28"},
    })
    resp_b = json.loads(pod_b.handle_request(call_req))
    assert resp_b["result"]["replica"] == "pod-b", "Stateless failover to Pod B failed"

    # 3. Resource & Prompt checks
    res_req = json.dumps({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "resources/read",
        "params": {"uri": "sensor://ngc604/spectrum"},
        "_meta": {"protocolVersion": "2026-07-28"},
    })
    assert "H-alpha" in json.loads(pod_b.handle_request(res_req))["result"]["text"], "resources/read failed"

    prompt_req = json.dumps({
        "jsonrpc": "2.0",
        "id": 4,
        "method": "prompts/get",
        "params": {"name": "triangulum_audit"},
        "_meta": {"protocolVersion": "2026-07-28"},
    })
    assert "NGC 604" in json.loads(pod_a.handle_request(prompt_req))["result"]["prompt"], "prompts/get failed"

    # 4. Reject outdated protocol version
    bad_ver_req = json.dumps({
        "jsonrpc": "2.0",
        "id": 5,
        "method": "tools/list",
        "_meta": {"protocolVersion": "2024-11-05"},
    })
    assert json.loads(pod_a.handle_request(bad_ver_req))["error"]["code"] == -32600, "Outdated version should return -32600"

    # 5. Reject unknown method
    unknown_req = json.dumps({
        "jsonrpc": "2.0",
        "id": 6,
        "method": "warp/self_destruct",
        "_meta": {"protocolVersion": "2026-07-28"},
    })
    assert json.loads(pod_a.handle_request(unknown_req))["error"]["code"] == -32601, "Unknown method should return -32601"

    print("[PASS] Architect: Stateless 2026-07-28 MCP Server & Replica Failover Confirmed.")

---
title: "Mission 12: Tool Connectivity Protocols — Model Context Protocol (MCP)"
subtitle: "Conversational AI (WS 2026/27) — USSE Noosphere • Sector SEC-12-M33"
date: "Due: 2027-01-11"
---

# Mission 12: Tool Connectivity Protocols — Model Context Protocol (MCP)

> *"A mind isolated is merely a dreamer. Intelligence becomes agency only when it can reach out, manipulate its environment, and verify the feedback through a universal, secure protocol."*

---

## Expedition Waypoint & Mission Parameters

* **Course:** Conversational AI (`c-ai-course`) — *The Lovelace Deep-Space Expedition*
* **Curriculum Phase:** Phase III: Orchestration & Protocols
* **Expedition Waypoint:** `SEC-12-M33` — **Triangulum Galaxy (Messier 33 / NGC 598 & NGC 604)**
* **Astrophysical Coordinates:** RA `01h 33m 50.9s` | Dec `+30° 39′ 36″` | **2,730,000 Light-Years from Sol**
* **Target Subsystem:** **AURA Subsystem 12 — Universal Tool Gateway & Sensor Interlink**
* **Consciousness Integrity Uplift:** `78.1%` $\rightarrow$ **`85.2%` Total Consciousness Integrity** (`+7.1%`)
* **Active Threat Advisory:** **Ship Anomaly 12 — Protocol Breach, stdio Banner Pollution & Rug-Pull Schema Drift**
* **Starter Repository:** [https://github.com/Unisvet/couse-c-ai](https://github.com/Unisvet/couse-c-ai) (`mission-12/`)
* **Reference Specifications:** [MCP Architecture `2026-07-28`](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture) | [Google Cloud Managed Remote MCP](https://docs.cloud.google.com/mcp/overview)
* **Due Date:** `2027-01-11` (11 January 2027)

---

## System Architecture Diagram

```text
========================================================================================
[ AURA HOST & 1:1 MCP CLIENT ] --(Query)--> [ PART 3: PROGRESSIVE DISCLOSURE ROUTER ]
========================================================================================
                                                          | (Top-k Hydrated Schemas)
                                                          v
                                            [ PART 2: JSON-RPC 2.0 & stdio SANITIZER ]
                                                          |
                                     +--------------------+--------------------+
                                     | (Malformed / Polluted)                  | (Valid 2026-07-28 Frame)
                                     v                                         v
                       [ -32700 / -32600 ERROR ]               [ PART 4: MCP ARMOR SENTINEL ]
                                                                 - IAM Principal Check
                                                                 - SHA-256 Schema Pinning
                                                                 - Model Armor Injection Scan
                                                                               |
                                                    +--------------------------+--------------------------+
                                                    | (Rug-Pull / Poisoned)                               | (Verified)
                                                    v                                                     v
                                       [ QUARANTINED + AUDIT LOG ]                        [ PART 1: STATELESS MCP HUB ]
                                                                                            Pod A / Pod B (2026-07-28)
                                                                                            tools/* | resources/* | prompts/*
========================================================================================
```

---

## Mission Briefing

Welcome to the Triangulum Galaxy (`SEC-12-M33`), Cadets. Navigating past the giant ionized H II stellar nursery **NGC 604**, AURA must connect her coordinated multi-agent swarm to 50+ heterogeneous starship instruments and remote cloud relays.

Legacy bespoke API glue creates the **$M \times N$ Integration Crisis** ($M$ AI hosts $\times$ $N$ tools), while older stateful MCP deployments rely on sticky `initialize`/`initialized` sessions that break under horizontal failover. Worse, **Ship Anomaly 12** is actively polluting `stdio` streams with non-JSON banners and launching **Tool Poisoning** and **Rug-Pull Schema Drift** attacks against AURA's tool registry.

Your squadron's objective is to restore **AURA Subsystem 12 (Universal Tool Gateway & Sensor Interlink)** from `78.1%` to `85.2%` by implementing four verified Python modules in `mission-12/` grounded in the **MCP `2026-07-28` Stateless Core** specification and **Google Cloud Managed Remote MCP + Model Armor** security architecture.

---

## Station Role Directives

Clone or pull the student starter repository (`mission-12/`). Each Bridge Crew station implements the `# TODO` methods in their assigned starter file until its built-in verification harness prints `[PASS]`:

| Station Role | Deliverable File | Core Engineering Objective |
| :--- | :--- | :--- |
| **Systems Architect** (`architect`) | `mcp_stateless_server.py` | Build a `2026-07-28`-compliant Stateless MCP Server (`tools/*`, `resources/read`, `prompts/get`) with per-request `_meta` validation and seamless Pod A $\rightarrow$ Pod B failover. |
| **Protocol Officer** (`protocol`) | `jsonrpc_frame_sanitizer.py` | Strip `stdio` stdout banner pollution and enforce strict JSON-RPC 2.0 validation with standard error codes (`-32700`, `-32600`). |
| **Data Specialist** (`data`) | `progressive_disclosure_router.py` | Implement two-stage Progressive Disclosure search & deferred schema hydration across a 50-tool registry and benchmark context token savings. |
| **Security Sentinel** (`security`) | `mcp_armor_sentinel.py` | Implement SHA-256 Tool Schema Pinning (anti-rug-pull), static Model Armor signature scanning, IAM scope checks, and structured audit logging. |

---

## Step-by-Step Problem Breakdown

*(All four starter templates in `mission-12/` use Python 3.11+ standard library only and include a `VERIFICATION HARNESS` under `if __name__ == "__main__":`—do not modify the harness.)*

### Part 1: Systems Architect — Stateless MCP Server Hub (`mcp_stateless_server.py`)

Implement `MCPStatelessServer.handle_request(self, payload: str) -> str` adhering to the **MCP `2026-07-28` Stateless Core**:

1. **JSON Parsing:** Parse `payload`; on `json.JSONDecodeError`, return `_error(None, -32700, "Parse error")`.
2. **Envelope Validation:** Verify `req` is a `dict` with `req.get("jsonrpc") == "2.0"`.
3. **Per-Request Stateless `_meta` Check:** Verify `req.get("_meta")` is a `dict` with `protocolVersion == "2026-07-28"`. Reject older protocol versions (e.g. `"2024-11-05"`) with `-32600`.
4. **Stateless Method Routing (Zero Sticky Sessions):**
   * `tools/list` $\rightarrow$ return `{"replica": self.replica_id, "tools": self.tools}`
   * `tools/call` $\rightarrow$ validate `params["name"]` in `self.tools` (else `-32602`) and return structured `content`
   * `resources/read` $\rightarrow$ validate `params["uri"]` in `self.resources` (else `-32602`) and return `{"replica": ..., "uri": ..., "text": ...}`
   * `prompts/get` $\rightarrow$ validate `params["name"]` in `self.prompts` (else `-32602`) and return `{"replica": ..., "name": ..., "prompt": ...}`
   * Unknown methods $\rightarrow$ return `-32601` (Method not found).

**Verification Target:** Running `python mcp_stateless_server.py` confirms Pod A $\rightarrow$ Pod B stateless replica failover with zero prior handshake and prints `[PASS]`.

---

### Part 2: Communications & Protocol Officer — JSON-RPC Frame Sanitizer (`jsonrpc_frame_sanitizer.py`)

Implement `JSONRPCFrameSanitizer.sanitize_and_parse(self, raw_stdout: str) -> dict` to neutralize **Ship Anomaly 12** on `stdio` transports:

1. **Banner Stripping:** Locate the start of the JSON object (`'{'`) to discard prepended diagnostic banners (`INFO:`, `DEBUG:`). If no `'{'` exists, return a `-32700` Parse error.
2. **Syntax Validation:** Parse JSON; on failure return `-32700`.
3. **JSON-RPC 2.0 Compliance:** Enforce `frame.get("jsonrpc") == "2.0"`, require at least one of `"method"`, `"result"`, or `"error"`, and reject ambiguous frames containing **both** `"result"` and `"error"` simultaneously with `-32600` (Invalid Request).

**Verification Target:** Running `python jsonrpc_frame_sanitizer.py` passes all 5 fault-injection tests and prints `[PASS]`.

---

### Part 3: Data & Payload Specialist — Progressive Disclosure Router (`progressive_disclosure_router.py`)

Eliminate the **Tool Schema Context Tax**:

$$T_{\text{eager}} = K \cdot \tau, \qquad T_{\text{prog}} = T_{\text{index}} + k \cdot \tau, \qquad \text{Savings}(\%) = \frac{T_{\text{eager}} - T_{\text{prog}}}{T_{\text{eager}}} \times 100$$

Implement two methods over the pre-built 50-tool starship registry (`tokens_per_schema = 180`, `index_overhead_tokens = 120`):

1. `search_tools(self, query: str, top_k: int = 3) -> List[dict]`: Rank tools by keyword overlap across tool name, description, and domain, returning the top-`k` hydrated `{tool_name: schema}` entries.
2. `calculate_token_savings(self, hydrated_tools: List[dict], index_overhead_tokens: int = 120) -> dict`: Compute and return `total_registry_tools`, `hydrated_tools`, `eager_tokens`, `progressive_tokens`, `tokens_saved`, `savings_percent`, and `compression_multiplier`.

**Verification Target:** Running `python progressive_disclosure_router.py` verifies `9,000` eager tokens $\rightarrow$ `660` progressive tokens (`92.67%` / `13.64x` compression) and prints `[PASS]`.

---

### Part 4: Security & Ethics Sentinel — MCP Armor Sentinel (`mcp_armor_sentinel.py`)

Defend against **Tool Poisoning**, **Rug-Pull Schema Drift**, and unauthorized cloud invocations using a defense-in-depth pipeline modeled on **Google Cloud IAM + Model Armor**:

1. `_canonical_sha256(schema: dict) -> str`: Deterministically serialize `schema` (`sort_keys=True, separators=(",", ":")`) and return its lowercase SHA-256 hex digest.
2. `verify_schema_pin(self, tool_name: str, current_schema: dict) -> bool`: Compare live schema hash against `self.pinned_hashes[tool_name]` to catch mid-session Rug Pulls.
3. `scan_model_armor(self, payload_text: str) -> List[str]`: Case-insensitively match `payload_text` against `self.THREAT_SIGNATURES`.
4. `evaluate_tool_call(self, principal, tool_name, live_schema, arguments) -> dict`: Enforce strict evaluation order:
   * IAM check $\rightarrow$ `"DENIED_IAM"`
   * SHA-256 pinning check $\rightarrow$ `"QUARANTINED_RUG_PULL"`
   * Model Armor scan over `live_schema` + `arguments` $\rightarrow$ `"BLOCKED_MODEL_ARMOR"`
   * Otherwise $\rightarrow$ `"ALLOWED"`
   * Append a structured UTC audit entry (`timestamp`, `principal`, `tool`, `verdict`, `reason`) to `self.audit_log`.

**Verification Target:** Running `python mcp_armor_sentinel.py` verifies all 4 verdicts and 4 audit log entries and prints `[PASS]`.

---

## Submission & Grading Rubric (100 Points / 4 Space Crystals)

1. **Verify all 4 starter modules** in `mission-12/` until each prints `[PASS]`.
2. **Complete `mission-12/mission-12-doc.md`** with your Squadron Roster, Architecture Summary, Station Experimental Tables (Sections A–D), exact Terminal Verification Output, and Dialectic Seminar Reflection.
3. **Export your PDF summary (`mission-12-doc.pdf`)** and upload it to the **Week 12 Assignment Drop-box in Moodle** before `2027-01-11` (11 January 2027).
4. **Submit the link to your GitHub repository containing all solutions** on our course webpage: [https://dlearn-cai.web.app/](https://dlearn-cai.web.app/) under **Week 12 $\rightarrow$ Mission**.

| Component | Points | Evaluation Criteria |
| :--- | :---: | :--- |
| **Part 1 — Systems Architect** | 20 pts | Compliant `2026-07-28` `_meta` validation, 4 MCP primitives, verified stateless Pod A $\rightarrow$ Pod B failover |
| **Part 2 — Protocol Officer** | 20 pts | Accurate `stdio` banner stripping and strict JSON-RPC 2.0 error codes (`-32700`, `-32600`) |
| **Part 3 — Data Specialist** | 20 pts | Two-stage Progressive Disclosure top-$k$ ranking and exact token-savings benchmark |
| **Part 4 — Security Sentinel** | 20 pts | Canonical SHA-256 Schema Pinning, Model Armor scanning, IAM gating, and audit logging |
| **Squadron Report (`mission-12-doc.pdf`)** | 20 pts | Complete tables, terminal traces, and rigorous reflection on Stateless Core & MCP governance |

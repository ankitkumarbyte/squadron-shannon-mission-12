# Mission 12: Triangulum Tool Gateway — Stateless MCP, JSON-RPC Hygiene, Progressive Disclosure & MCP Armor

**Squadron Shannon** · 14013 Conversational AI · BTU Cottbus-Senftenberg · WS 2026/27 · Waypoint `SEC-12-M33`
Instructor reference repo: <https://github.com/Unisvet/couse-c-ai> (`mission-12/`)

Documentation: [`mission-12-doc.md`](mission-12-doc.md) → [`mission-12-doc.pdf`](mission-12-doc.pdf) (Moodle upload; code + tests PDF in `submission/`).

## Results at a glance

| Part | Briefing implementation (harness `[PASS]`) | Beyond the harness (our hardening) |
|---|---|---|
| 1 Stateless server | 4 primitives, `_meta` 2026-07-28, -32600/-32601/-32602, Pod A → B | real 2-process stdio failover (Pod A killed, Pod B answers with no handshake); `inputSchema` validation: 3 bad calls that were *executed* now get -32602; batches + notifications |
| 2 Frame sanitizer | banner strip, -32700/-32600, result XOR error | line-by-line MCP stdio framing: **4/8 → 8/8** realistic stdout cases (brace in a banner, 2 frames per read, trailing logs) |
| 3 Progressive disclosure | 9000 → 660 tokens, 92.67 %, 13.64x | counted tokens: 66.3 % (2.96x); synonym + trigram router: precision@3 **0.267 → 1.000**, empty results 9/15 → 0/15 |
| 4 Armor sentinel | IAM → SHA-256 pin → Model Armor, 4 audit entries | red team **7/16 → 16/16** detected, 0/12 false positives; scan-on-pin, hash-chained audit log; NFC/NFD pin mismatch documented |

## Files (`docs/weeks/week-12/problem_set/`)

| File | Station | Officers |
|---|---|---|
| `mcp_stateless_server.py`, `mcp_stdio_server.py` | Systems Architect | Ankit Kumar & Garima Swami |
| `jsonrpc_frame_sanitizer.py` | Communications & Protocol Officer | Ankit Kumar & Garima Swami |
| `progressive_disclosure_router.py` | Data & Payload Specialist | Ankit Kumar & Garima Swami |
| `mcp_armor_sentinel.py` | Security & Ethics Sentinel | Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni |
| `mcp_hardening.py`, `m12_experiments.py`, `results/` | hardening + measurements | Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni |

## Quick start

```bash
cd docs/weeks/week-12/problem_set
python mcp_stateless_server.py && python jsonrpc_frame_sanitizer.py && python progressive_disclosure_router.py && python mcp_armor_sentinel.py
python m12_experiments.py                 # writes results/m12_experiments.{json,txt}
cd ../../../.. && pip install pytest && python -m pytest -q    # 21 tests
```

## Tooling note
Developed with an AI coding agent (Claude Code) instead of Antigravity. No API keys are needed for this mission.

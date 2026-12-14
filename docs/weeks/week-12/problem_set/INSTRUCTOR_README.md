# Mission 12: Triangulum Universal Tool Gateway — Model Context Protocol (MCP `2026-07-28`)

**Starship Operational Unit:** USSE Noosphere Bridge Crew  
**Course:** Conversational AI — Winter Semester 2026/27  
**Module:** Week 12 — Tool Connectivity Protocols: Model Context Protocol (MCP)  
**Waypoint:** Sector `SEC-12-M33`: Triangulum Galaxy (`Messier 33` / `NGC 598` & `NGC 604` Stellar Nursery, `2.73 Million ly` from Sol)  
**AURA Subsystem Repair:** Subsystem 12: Universal Tool Gateway & Sensor Interlink (`+7.1%` -> `85.2%` total integrity)  
**Specifications:** [MCP Architecture `2026-07-28`](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture) | [Google Cloud Managed Remote MCP](https://docs.cloud.google.com/mcp/overview)  
**IDE & Tools Standard:** Visual Studio Code + Google Antigravity (`agy`) | Python 3.11+  
**Instructor Reference Repository:** [https://github.com/Unisvet/couse-c-ai](https://github.com/Unisvet/couse-c-ai)

---

## Mission Folder Structure & Role Deliverables

```text
mission-12/
├── README.md                          <- Mission overview, quick-start verification & Moodle PDF guide
├── ps12_briefing.md                   <- Full mission specification, starter code & grading rubric
├── mcp_stateless_server.py            <- Part 1: Systems Architect (2026-07-28 Stateless MCP Hub & Failover)
├── jsonrpc_frame_sanitizer.py         <- Part 2: Protocol Officer (JSON-RPC 2.0 & stdio Banner Sanitizer)
├── progressive_disclosure_router.py   <- Part 3: Data Specialist (50-Tool Progressive Disclosure & Token Economics)
├── mcp_armor_sentinel.py              <- Part 4: Security Sentinel (SHA-256 Schema Pinning, IAM & Model Armor Gate)
└── mission-12-doc.md                  <- Part 5: Final Squadron Documentation Template (Convert to PDF for Moodle!)
```

---

## Station Role Deliverables Checklist

Before compiling your final documentation and submitting to Moodle, ensure all four station officers have implemented and verified their modules:

- [ ] **Part 1 — Systems Architect (`mcp_stateless_server.py`):** Implement a `2026-07-28`-compliant stateless MCP Server (`tools/list`, `tools/call`, `resources/read`, `prompts/get`) validating `_meta.protocolVersion == "2026-07-28"` per request with zero sticky session state and verified replica failover.
- [ ] **Part 2 — Communications & Protocol Officer (`jsonrpc_frame_sanitizer.py`):** Implement a strict JSON-RPC 2.0 frame validator and `stdio` stdout banner sanitizer defending against Ship Anomaly 12 and emitting compliant error codes (`-32700`, `-32600`, `-32601`, `-32602`).
- [ ] **Part 3 — Data & Payload Specialist (`progressive_disclosure_router.py`):** Implement a two-stage Progressive Disclosure tool router and deferred schema hydrator across a 50-tool starship registry and quantify token savings vs. eager upfront loading.
- [ ] **Part 4 — Security & Ethics Sentinel (`mcp_armor_sentinel.py`):** Implement SHA-256 Tool Schema Pinning (anti-rug-pull drift detection), static Tool Poisoning / prompt-injection scanning, caller IAM scope enforcement, and structured Cloud-Audit-style logging.
- [ ] **Part 5 — All 4 Squadron Officers (`mission-12-doc.md` -> `mission-12-doc.pdf`):** Complete the squadron report with verification traces and dialectic seminar reflection, export to **`mission-12-doc.pdf`**, and upload to **Moodle** before `2027-01-11` (11 January 2027).

---

## Quick-Start Verification

Run all four station modules from inside `mission-12/`:

```bash
python mcp_stateless_server.py
python jsonrpc_frame_sanitizer.py
python progressive_disclosure_router.py
python mcp_armor_sentinel.py
```

---

## Post-Implementation Documentation & Moodle Submission Workflow

### Step 1: Complete `mission-12-doc.md`
Open [`mission-12-doc.md`](./mission-12-doc.md) and fill in:
1. **Squadron Roster & Station Sign-Off Table**
2. **Integrated Stateless MCP Gateway & Security Architecture Summary**
3. **Station-by-Station Experimental Reports (Sections A–D)**
4. **End-to-End Verification Terminal Output**
5. **Squadron Seminar Reflection** (Stateless Core `2026-07-28` scaling, Progressive Disclosure economics, and Tool Poisoning / Model Armor defense)

### Step 2: Convert `mission-12-doc.md` to `mission-12-doc.pdf`
- **Option A — VS Code (Recommended):** Install *Markdown PDF* (`yzane.markdown-pdf`), open `mission-12-doc.md`, right-click, and select **Markdown PDF: Export (pdf)**.
- **Option B — Pandoc + Typst CLI:**
  ```bash
  pandoc mission-12-doc.md -o mission-12-doc.pdf --pdf-engine=typst
  ```

### Step 3: Submit in Moodle & USSE Noosphere Portal
1. **Moodle Submission (Required):** Upload **`mission-12-doc.pdf`** to the **Week 12 Assignment Drop-box in Moodle** before `2027-01-11` (11 January 2027), and submit your GitHub repository URL on [https://dlearn-cai.web.app/](https://dlearn-cai.web.app/) under **Week 12 -> Mission**.
2. **USSE Noosphere Portal:** Push your completed repository to GitHub and transmit your public repository link under **Week 12 (Mission 12) -> 4. Transmit Solution**.

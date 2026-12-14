"""
Mission 12 — Part 3: Data & Payload Specialist (Starter Template)
Progressive Disclosure Tool Router & Context Economics Benchmark
Waypoint: SEC-12-M33 (Triangulum Galaxy / NGC 604)

Instructions:
Implement the `# TODO` blocks in `search_tools` and `calculate_token_savings`, then run:
    python progressive_disclosure_router.py
All assertions in the verification harness at the bottom must pass.
"""

from typing import Dict, List


class ProgressiveDisclosureRouter:
    """Two-stage deferred schema hydrator eliminating the Tool Schema Context Tax."""

    def __init__(self, full_registry: Dict[str, dict], tokens_per_schema: int = 180):
        self.registry = full_registry
        self.tokens_per_schema = tokens_per_schema

    def search_tools(self, query: str, top_k: int = 3) -> List[dict]:
        """
        Rank tools in `self.registry` by relevance to `query` (e.g., keyword overlap
        against tool name, description, and domain) and return at most `top_k` hydrated
        tool dictionaries of the form `{tool_name: schema}` sorted by descending relevance.
        """
        # Squadron Shannon implementation (Data Specialist: Ankit Kumar & Garima Swami)
        # Stage 1: score every tool from its lightweight index entry (name, description, domain) only.
        import re
        q = {t for t in re.findall(r"[a-z0-9]+", query.lower()) if len(t) > 1}
        if not q or top_k <= 0:
            return []
        scored = []
        for name, schema in self.registry.items():
            name_toks = set(re.findall(r"[a-z0-9]+", name.lower().replace("_", " ")))
            desc_toks = set(re.findall(r"[a-z0-9]+", str(schema.get("description", "")).lower()))
            dom_toks = set(re.findall(r"[a-z0-9]+", str(schema.get("domain", "")).lower().replace("_", " ")))
            score = 2.0 * len(q & name_toks) + 2.0 * len(q & dom_toks) + 1.0 * len(q & desc_toks)
            if score > 0:
                scored.append((score, name))
        scored.sort(key=lambda t: (-t[0], t[1]))      # deterministic: score, then name
        # Stage 2: hydrate only the winners' full schemas.
        return [{name: self.registry[name]} for _, name in scored[:top_k]]

    def calculate_token_savings(self, hydrated_tools: List[dict], index_overhead_tokens: int = 120) -> dict:
        """
        Quantify context token savings of Progressive Disclosure vs. Eager Upfront Loading.

        Formulas:
        - eager_tokens       = len(self.registry) * self.tokens_per_schema
        - progressive_tokens = index_overhead_tokens + len(hydrated_tools) * self.tokens_per_schema
        - tokens_saved       = max(0, eager_tokens - progressive_tokens)
        - savings_percent    = round((tokens_saved / max(eager_tokens, 1)) * 100.0, 2)
        - compression_multiplier = round(eager_tokens / max(progressive_tokens, 1), 2)

        Return a dict containing keys:
        `total_registry_tools`, `hydrated_tools`, `eager_tokens`, `progressive_tokens`,
        `tokens_saved`, `savings_percent`, `compression_multiplier`.
        """
        eager = len(self.registry) * self.tokens_per_schema
        progressive = index_overhead_tokens + len(hydrated_tools) * self.tokens_per_schema
        saved = max(0, eager - progressive)
        return {
            "total_registry_tools": len(self.registry),
            "hydrated_tools": len(hydrated_tools),
            "eager_tokens": eager,
            "progressive_tokens": progressive,
            "tokens_saved": saved,
            "savings_percent": round((saved / max(eager, 1)) * 100.0, 2),
            "compression_multiplier": round(eager / max(progressive, 1), 2),
        }


def build_starship_50_tool_registry() -> Dict[str, dict]:
    domains = ["spectroscopy", "astrogation", "propulsion", "life_support", "subspace_comms"]
    registry: Dict[str, dict] = {}
    for i in range(50):
        dom = domains[i % len(domains)]
        registry[f"{dom}_tool_{i:02d}"] = {
            "domain": dom,
            "description": f"Execute {dom.replace('_', ' ')} calibration #{i} in Triangulum NGC 604.",
            "inputSchema": {"type": "object", "properties": {"target": {"type": "string"}}},
        }
    return registry


# ==============================================================================
# VERIFICATION HARNESS (DO NOT MODIFY)
# ==============================================================================
if __name__ == "__main__":
    registry = build_starship_50_tool_registry()
    router = ProgressiveDisclosureRouter(registry, tokens_per_schema=180)

    hydrated = router.search_tools("spectroscopy calibration NGC 604", top_k=3)
    report = router.calculate_token_savings(hydrated)

    assert len(hydrated) == 3, f"Expected 3 hydrated tools, got {len(hydrated)}"
    assert all("spectroscopy" in next(iter(item.keys())) for item in hydrated), "Top-3 tools should match spectroscopy domain"
    assert report["eager_tokens"] == 9000, "Eager token tax for 50 tools * 180 should be 9000"
    assert report["progressive_tokens"] == 660, "Progressive token tax (120 + 3*180) should be 660"
    assert report["savings_percent"] > 90.0, "Expected >90% token savings"

    print(
        f"[PASS] Data: Progressive Disclosure Confirmed "
        f"(Eager={report['eager_tokens']} tok -> Progressive={report['progressive_tokens']} tok | "
        f"Saved {report['savings_percent']}% / {report['compression_multiplier']}x)."
    )

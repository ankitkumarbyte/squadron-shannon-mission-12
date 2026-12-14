"""
Real stdio transport for our stateless MCP server: a separate OS process that reads one JSON-RPC message per line
from stdin and writes one per line to stdout — and, like many real servers, pollutes stdout with log banners
(Ship Anomaly 12). Used by m12_experiments.py to test Pod A -> Pod B failover across two real processes.

    python mcp_stdio_server.py pod-a [--noisy] [--validating]
"""

import sys

from mcp_hardening import ValidatingMCPServer
from mcp_stateless_server import MCPStatelessServer


def main() -> None:
    replica = sys.argv[1] if len(sys.argv) > 1 else "pod-a"
    noisy = "--noisy" in sys.argv
    server = (ValidatingMCPServer if "--validating" in sys.argv else MCPStatelessServer)(replica_id=replica)
    if noisy:
        print(f"INFO: Booting NGC-604 relay {replica}...", flush=True)
        print('DEBUG: config={"gpu": false, "replica": "%s"}' % replica, flush=True)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        if noisy:
            print(f"DEBUG: handling {len(line)} bytes", flush=True)
        resp = server.handle_request(line)
        if resp:
            print(resp, flush=True)


if __name__ == "__main__":
    main()

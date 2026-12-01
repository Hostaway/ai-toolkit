#!/usr/bin/env python3
"""Build the plugin ZIP to upload at https://platform.openai.com/plugins.

The OAuth client goes only into the ZIP's mcp.json: OpenAI reads it from
extensions["com.openai"].auth, which the Agent Plugins schema does not allow
in the repository's mcp.json.
https://developers.openai.com/plugins/build/plugins#configure-mcp-authentication
"""

import argparse
import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGED = ("plugin.json", "mcp.json", "skills", "LICENSE")
STAGING_MCP_URL = "https://mcp.staging.hostaway.dev/mcp"

# Pre-registered public client on Hydra: PKCE, no secret. Endpoints and
# scopes come from OAuth discovery.
OPENAI_AUTH = {
    "type": "oauth",
    "client": {"mode": "provided", "clientId": "chatgpt", "tokenEndpointAuthMethod": "none"},
}


def check(mcp):
    servers = mcp.get("mcpServers", {})
    if len(servers) != 1:
        yield f"expected exactly one MCP server, found {len(servers)}"
    for name, server in servers.items():
        if server.get("type") != "streamable-http":
            yield f"server {name} must be streamable-http"
        if not server.get("url", "").startswith("https://"):
            yield f"server {name} must use an HTTPS URL"
        if server.get("headers"):
            yield f"server {name} has headers, which OpenAI rejects"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--env", choices=("prod", "staging"), default="prod")
    env = parser.parse_args().env

    mcp = json.loads((ROOT / "mcp.json").read_text())
    errors = list(check(mcp))
    if errors:
        sys.exit("\n".join(f"error: mcp.json: {e}" for e in errors))

    for server in mcp["mcpServers"].values():
        if env == "staging":
            server["url"] = STAGING_MCP_URL
        server["extensions"] = {"com.openai": {"auth": OPENAI_AUTH}}

    # Tracked files only; files directly under skills/ (README.md) are not skills.
    files = subprocess.run(
        ["git", "ls-files", "--", *PACKAGED], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.split()
    files = [f for f in files if not (f.startswith("skills/") and f.count("/") == 1)]

    plugin = json.loads((ROOT / "plugin.json").read_text())
    suffix = "-staging" if env == "staging" else ""
    zip_path = ROOT / "dist" / f"{plugin['name']}-{plugin['version']}-openai{suffix}.zip"
    zip_path.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for f in files:
            if f == "mcp.json":
                archive.writestr(f, json.dumps(mcp, indent=2) + "\n")
            else:
                archive.write(ROOT / f, f)

    print(f"Built {zip_path.relative_to(ROOT)}: {', '.join(files)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build the plugin ZIP to upload at https://platform.openai.com/plugins
("Upload new or existing plugin"), for ChatGPT and Codex.

The ZIP holds the Agent Plugins package at its root:
  plugin.json   manifest
  mcp.json      MCP server, plus the OpenAI OAuth settings
  skills/       one folder per skill, each with a SKILL.md
  LICENSE

The OAuth settings go only into the ZIP's mcp.json. OpenAI reads them from
mcpServers.<name>.extensions["com.openai"].auth, but the published Agent
Plugins schema (https://agent-plugins.org/schemas/1.0.0/mcp.schema.json) has
`additionalProperties: false` on a streamable-http server, and the "chatgpt"
client only has ChatGPT's redirect URI. The repository's mcp.json stays
schema-valid for other Agent Plugins clients.

Docs: https://developers.openai.com/plugins/build/plugins#configure-mcp-authentication
      https://developers.openai.com/plugins/deploy/submission

--env staging points the ZIP's mcp.json at the staging MCP server, whose
OAuth discovery leads to the staging Hydra (hydra-auth.hostaway.eu). Upload
it as a separate plugin: it gets its own callback URL and domain challenge.
"""

import argparse
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

# Pre-registered OAuth client for ChatGPT on Hydra (hydra-auth.hostaway.com).
# "none": public client with PKCE, so the portal does not ask for a secret.
# Endpoints and scopes are left to OAuth discovery
# (https://mcp.hostaway.com/.well-known/oauth-protected-resource).
OPENAI_CLIENT_ID = "chatgpt"
OPENAI_TOKEN_AUTH_METHOD = "none"

# Prod uses the URL in the repository's mcp.json.
STAGING_MCP_URL = "https://mcp.staging.hostaway.dev/mcp"

PACKAGED = ("plugin.json", "mcp.json", "skills", "LICENSE")
# CONTRIBUTING.md: every manifest carries the same version and endpoint.
OTHER_MANIFESTS = (
    ".claude-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
    "gemini-extension.json",
)

SEMVER = re.compile(r"\d+\.\d+\.\d+")
FRONT_MATTER = re.compile(r"---\n(.*?)\n---\n", re.S)
FRONT_MATTER_KEY = re.compile(r"^([A-Za-z_-]+):", re.M)

# Fixed metadata, so the same content always gives the same ZIP.
ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
ZIP_FILE_MODE = 0o644


def git(cwd, *args):
    result = subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True
    )
    return result.stdout


def repo_root():
    script_dir = Path(__file__).resolve().parent
    return Path(git(script_dir, "rev-parse", "--show-toplevel").strip())


def parse_args(root):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--env", choices=("prod", "staging"), default="prod")
    parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="package uncommitted changes in the packaged files",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=root / "dist",
        metavar="DIR",
        help="output directory (default: <repo root>/dist)",
    )
    return parser.parse_args()


def uncommitted_changes(root):
    return git(root, "status", "--porcelain", "--", *PACKAGED).rstrip("\n")


def packaged_files(root):
    """Tracked files only: no .DS_Store, no untracked drafts."""
    files = git(root, "ls-files", "-z", "--", *PACKAGED).split("\0")
    return sorted(f for f in files if f and not is_loose_skills_file(f))


def is_loose_skills_file(path):
    # Files directly under skills/ are not skills (e.g. skills/README.md).
    parts = Path(path).parts
    return parts[0] == "skills" and len(parts) == 2


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def server_urls(manifest, key):
    return [server.get(key) for server in manifest.get("mcpServers", {}).values()]


def check_versions(root, plugin):
    version = plugin.get("version", "")
    if not SEMVER.fullmatch(str(version)):
        yield f"plugin.json: version {version!r} is not semver"
    for other in OTHER_MANIFESTS:
        other_version = load_json(root / other).get("version")
        if other_version != version:
            yield f"{other}: version {other_version} differs from plugin.json {version}"


def check_mcp(root, mcp):
    servers = mcp.get("mcpServers", {})
    if len(servers) != 1:
        yield f"mcp.json: expected exactly one MCP server, found {len(servers)}"

    urls = {
        "mcp.json": server_urls(mcp, "url"),
        ".mcp.json": server_urls(load_json(root / ".mcp.json"), "url"),
        "gemini-extension.json": server_urls(
            load_json(root / "gemini-extension.json"), "httpUrl"
        ),
    }
    if len({tuple(u) for u in urls.values()}) != 1:
        yield f"MCP endpoint differs between manifests: {urls}"

    for name, server in servers.items():
        if server.get("type") != "streamable-http":
            yield f"mcp.json: server {name} must be streamable-http"
        if not str(server.get("url", "")).startswith("https://"):
            yield f"mcp.json: server {name} must use an HTTPS URL"
        # Public submission rejects non-empty server headers.
        if server.get("headers"):
            yield f"mcp.json: server {name} has headers; OpenAI rejects them"


def check_skills(root, files):
    skills = sorted({Path(f).parts[1] for f in files if f.startswith("skills/")})
    if not skills:
        yield "skills/: the ZIP needs at least one skill"
    for skill in skills:
        skill_md = f"skills/{skill}/SKILL.md"
        text = (root / skill_md).read_text(encoding="utf-8") if skill_md in files else ""
        front = FRONT_MATTER.match(text)
        keys = set(FRONT_MATTER_KEY.findall(front.group(1))) if front else set()
        missing = {"name", "description"} - keys
        if missing:
            yield f"{skill_md}: front matter is missing {sorted(missing)}"


def openai_mcp_json(mcp, env):
    """The ZIP's mcp.json: the repository's, plus the OpenAI OAuth client."""
    for server in mcp["mcpServers"].values():
        if env == "staging":
            server["url"] = STAGING_MCP_URL
        server.setdefault("extensions", {})["com.openai"] = {
            "auth": {
                "type": "oauth",
                "client": {
                    "mode": "provided",
                    "clientId": OPENAI_CLIENT_ID,
                    "tokenEndpointAuthMethod": OPENAI_TOKEN_AUTH_METHOD,
                },
            }
        }
    return (json.dumps(mcp, indent=2) + "\n").encode()


def write_zip(zip_path, entries):
    """Write {name: bytes} at the ZIP root, replacing any existing file."""
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w") as archive:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, date_time=ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # Unix, so external_attr holds the mode
            info.external_attr = ZIP_FILE_MODE << 16
            archive.writestr(info, entries[name])


def print_listing(zip_path):
    with zipfile.ZipFile(zip_path) as archive:
        for info in archive.infolist():
            print(f"{info.file_size:>8}  {info.filename}")


def main():
    root = repo_root()
    args = parse_args(root)

    # Only committed content goes in the ZIP, unless --allow-dirty.
    dirty = uncommitted_changes(root)
    if dirty and not args.allow_dirty:
        sys.exit(
            "error: uncommitted changes in packaged files "
            f"(use --allow-dirty to package them anyway):\n{dirty}"
        )
    if dirty:
        print("warning: packaging uncommitted changes", file=sys.stderr)

    files = packaged_files(root)
    plugin = load_json(root / "plugin.json")
    mcp = load_json(root / "mcp.json")

    errors = [
        *check_versions(root, plugin),
        *check_mcp(root, mcp),
        *check_skills(root, files),
    ]
    if errors:
        sys.exit("\n".join(f"error: {error}" for error in errors))

    entries = {name: (root / name).read_bytes() for name in files}
    entries["mcp.json"] = openai_mcp_json(mcp, args.env)

    suffix = "-staging" if args.env == "staging" else ""
    zip_name = f"{plugin['name']}-{plugin['version']}-openai{suffix}.zip"
    zip_path = args.out.resolve() / zip_name
    write_zip(zip_path, entries)

    print(f"Built {zip_path} ({args.env})")
    print_listing(zip_path)


if __name__ == "__main__":
    main()

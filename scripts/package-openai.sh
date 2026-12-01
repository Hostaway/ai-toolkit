#!/usr/bin/env bash
# Build the plugin ZIP to upload at https://platform.openai.com/plugins
# ("Upload new or existing plugin"), for ChatGPT and Codex.
#
# The ZIP holds the Agent Plugins package at its root:
#   plugin.json   manifest
#   mcp.json      MCP server, plus the OpenAI OAuth settings added below
#   skills/       one folder per skill, each with a SKILL.md
#   LICENSE
#
# The OAuth settings go only into the ZIP's mcp.json. OpenAI reads them from
# mcpServers.<name>.extensions["com.openai"].auth, but the published Agent
# Plugins schema does not allow `extensions` on a server, and the "chatgpt"
# client only has ChatGPT's redirect URI. The repository's mcp.json stays
# schema-valid for other Agent Plugins clients.
#
# Docs: https://developers.openai.com/plugins/build/plugins#configure-mcp-authentication
#       https://developers.openai.com/plugins/deploy/submission
#
# --env staging points the ZIP's mcp.json at the staging MCP server, whose
# OAuth discovery leads to the staging Hydra (hydra-auth.hostaway.eu). Upload
# it as a separate plugin: it gets its own callback URL and domain challenge.
#
# Usage: scripts/package-openai.sh [--env prod|staging] [--allow-dirty] [--out DIR]

set -euo pipefail

# Pre-registered OAuth client for ChatGPT on Hydra (hydra-auth.hostaway.com).
# "none": public client with PKCE, so the portal does not ask for a secret.
# Endpoints and scopes are left to OAuth discovery
# (https://mcp.hostaway.com/.well-known/oauth-protected-resource).
OPENAI_CLIENT_ID="chatgpt"
OPENAI_TOKEN_AUTH_METHOD="none"

# Prod uses the URL in the repository's mcp.json.
STAGING_MCP_URL="https://mcp.staging.hostaway.dev/mcp"

PACKAGED=(plugin.json mcp.json skills LICENSE)

env_name="prod"
allow_dirty=false
root="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
out_dir="$root/dist"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --env) env_name="${2:-}"; shift 2 || { echo "error: --env needs a value" >&2; exit 2; } ;;
    --allow-dirty) allow_dirty=true; shift ;;
    --out) out_dir="${2:-}"; shift 2 || { echo "error: --out needs a value" >&2; exit 2; } ;;
    -h|--help) sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

case "$env_name" in
  prod) mcp_url_override=""; suffix="" ;;
  staging) mcp_url_override="$STAGING_MCP_URL"; suffix="-staging" ;;
  *) echo "error: --env must be prod or staging, not '$env_name'" >&2; exit 2 ;;
esac

cd "$root"

for tool in python3 zip; do
  command -v "$tool" >/dev/null || { echo "error: $tool is required" >&2; exit 1; }
done

# Only committed content goes in the ZIP, unless --allow-dirty.
if [[ -n "$(git status --porcelain -- "${PACKAGED[@]}")" ]]; then
  if [[ "$allow_dirty" == true ]]; then
    echo "warning: packaging uncommitted changes" >&2
  else
    echo "error: uncommitted changes in packaged files (use --allow-dirty to package them anyway):" >&2
    git status --short -- "${PACKAGED[@]}" >&2
    exit 1
  fi
fi

staging="$(mktemp -d)"
trap 'rm -rf "$staging"' EXIT

# Tracked files only: no .DS_Store, no untracked drafts.
git ls-files -z -- "${PACKAGED[@]}" | while IFS= read -r -d '' file; do
  # Files directly under skills/ are not skills (e.g. skills/README.md).
  [[ "$file" == skills/*/* || "$file" != skills/* ]] || continue
  mkdir -p "$staging/$(dirname "$file")"
  cp "$file" "$staging/$file"
done

# Check the manifests agree, add the OpenAI auth, and check the package.
version="$(
  python3 -I - "$root" "$staging" "$OPENAI_CLIENT_ID" "$OPENAI_TOKEN_AUTH_METHOD" "$mcp_url_override" <<'PY'
import json, pathlib, re, sys

root, staging = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
client_id, auth_method, url_override = sys.argv[3], sys.argv[4], sys.argv[5]
errors = []

def load(path):
    return json.loads(path.read_text())

plugin = load(staging / "plugin.json")
version = plugin.get("version", "")
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    errors.append(f"plugin.json: version {version!r} is not semver")

# CONTRIBUTING.md: every manifest carries the same version and endpoint.
for other in (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json", "gemini-extension.json"):
    other_version = load(root / other).get("version")
    if other_version != version:
        errors.append(f"{other}: version {other_version} differs from plugin.json {version}")

mcp_path = staging / "mcp.json"
mcp = load(mcp_path)
servers = mcp.get("mcpServers", {})
if len(servers) != 1:
    errors.append(f"mcp.json: expected exactly one MCP server, found {len(servers)}")
urls = {
    "mcp.json": [s.get("url") for s in servers.values()],
    ".mcp.json": [s.get("url") for s in load(root / ".mcp.json")["mcpServers"].values()],
    "gemini-extension.json": [s.get("httpUrl") for s in load(root / "gemini-extension.json")["mcpServers"].values()],
}
if len({tuple(u) for u in urls.values()}) != 1:
    errors.append(f"MCP endpoint differs between manifests: {urls}")

for name, server in servers.items():
    if url_override:
        server["url"] = url_override
    if server.get("type") != "streamable-http":
        errors.append(f"mcp.json: server {name} must be streamable-http")
    if not str(server.get("url", "")).startswith("https://"):
        errors.append(f"mcp.json: server {name} must use an HTTPS URL")
    # Public submission rejects non-empty server headers.
    if server.get("headers"):
        errors.append(f"mcp.json: server {name} has headers; OpenAI rejects them")
    server.setdefault("extensions", {})["com.openai"] = {
        "auth": {
            "type": "oauth",
            "client": {
                "mode": "provided",
                "clientId": client_id,
                "tokenEndpointAuthMethod": auth_method,
            },
        }
    }
mcp_path.write_text(json.dumps(mcp, indent=2) + "\n")

skills = sorted(p for p in (staging / "skills").iterdir() if p.is_dir())
if not skills:
    errors.append("skills/: the ZIP needs at least one skill")
for skill in skills:
    skill_md = skill / "SKILL.md"
    text = skill_md.read_text() if skill_md.exists() else ""
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    keys = set(re.findall(r"^([A-Za-z_-]+):", front.group(1), re.M)) if front else set()
    missing = {"name", "description"} - keys
    if missing:
        errors.append(f"{skill_md.relative_to(staging)}: front matter is missing {sorted(missing)}")

if errors:
    print("\n".join(f"error: {e}" for e in errors), file=sys.stderr)
    sys.exit(1)
print(version)
PY
)"

name="$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["name"])' "$staging/plugin.json")"
mkdir -p "$out_dir"
zip_path="$out_dir/$name-$version-openai$suffix.zip"
rm -f "$zip_path"
# Files at the ZIP root, no extra attributes.
(cd "$staging" && zip -qrX "$zip_path" .)

echo "Built $zip_path ($env_name)"
unzip -l "$zip_path"

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Generate the plugin manifests from metadata/plugin.yaml and build the OpenAI ZIP.

  scripts/build.py manifests             write every manifest and the Codex plugin
  scripts/build.py check                 fail if a generated file is out of date
  scripts/build.py openai                build dist/<name>-<version>-openai.zip
  scripts/build.py claude-ai             print the Claude Connectors Directory listing

The Claude and Codex plugins are committed, because both apps install them from this
repository. The manifests for the OpenAI directory (plugin.json and mcp.json, in the Agent
Plugins format) exist only in the ZIP, because the directory reads nothing else.
https://developers.openai.com/plugins/deploy/submission#manifest-fields
"""

import argparse
import json
import re
import subprocess
import sys
import textwrap
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
METADATA = ROOT / "metadata" / "plugin.yaml"
# The Claude Code plugin, the folder submitted to the Claude plugin directory. It holds
# only what Claude Code installs, because the directory rejects scripts, build files,
# CLAUDE.md and AGENTS.md. The skills live here, and the OpenAI ZIP takes them from here.
PLUGIN = "plugins/hostaway"
# The Codex plugin, all generated. Codex would also install the Claude plugin, but then it
# signs in as claude-code, and Hydra refuses its callback URL.
CODEX_PLUGIN = "plugins/hostaway-codex"
AGENT_PLUGINS = "https://agent-plugins.org/schemas/1.0.0"

# Category titles accepted by the OpenAI dashboard.
OPENAI_CATEGORIES = {
    "Productivity", "Creativity", "Developer Tools", "Business & Operations",
    "Data & Analytics", "Communication", "Education & Research", "Security",
    "Finance", "Healthcare", "Travel", "Entertainment", "Other",
}


# --- Manifests -------------------------------------------------------------

def drop_empty(d):
    return {k: v for k, v in d.items() if v not in (None, "", [], {})}


def publisher(m):
    """Fields that the Claude and OpenAI plugin manifests share."""
    return {key: m[key] for key in ("author", "homepage", "repository", "license")}


def openai_interface(m):
    """Listing fields that the Codex plugin and the OpenAI ZIP share."""
    links, listing = m.get("links") or {}, m["clients"]["openai"]["listing"]
    return drop_empty({
        "displayName": m["display_name"],
        "shortDescription": listing["short_description"],
        "longDescription": listing["long_description"],
        "developerName": listing["developer_name"],
        "category": listing["category"],
        "websiteURL": links.get("website"),
        "supportURL": links.get("support"),
        "privacyPolicyURL": links.get("privacy_policy"),
        "termsOfServiceURL": links.get("terms_of_service"),
        "defaultPrompt": listing.get("default_prompts"),
    })


def mcp_config(m, client):
    """Return .mcp.json, which Claude Code and Codex read in the same format."""
    return {
        "mcpServers": {
            m["mcp"]["server"]: {
                "type": "http",
                "url": m["mcp"]["url"],
                "oauth": {
                    "clientId": client["oauth_client_id"],
                    "callbackPort": client["oauth_callback_port"],
                },
            }
        }
    }


def render(m):
    """Return {path: manifest} for every manifest committed in the repository."""
    links, claude = m.get("links") or {}, m["clients"]["claude_code"]
    return {
        f"{PLUGIN}/.mcp.json": mcp_config(m, claude),
        # No mcpServers or skills keys: Claude Code finds .mcp.json and skills/ on its own,
        # and the Claude directory rejects a manifest that names .mcp.json.
        f"{PLUGIN}/.claude-plugin/plugin.json": drop_empty({
            "name": m["name"],
            "displayName": m["display_name"],
            "version": m["version"],
            "description": claude["description"],
            **publisher(m),
            "keywords": m["keywords"],
            "icon": m.get("icon"),
            "supportUrl": links.get("support"),
            "privacyPolicyUrl": links.get("privacy_policy"),
            "termsOfServiceUrl": links.get("terms_of_service"),
        }),
        # The Claude directory accepts known fields only, so no $schema or displayName.
        ".claude-plugin/marketplace.json": {
            "name": m["name"],
            "description": claude["marketplace"]["description"],
            "owner": {"name": m["author"]["name"]},
            "plugins": [{
                "name": m["name"],
                "description": claude["description"],
                "version": m["version"],
                "author": {"name": m["author"]["name"]},
                "source": f"./{PLUGIN}",
                "category": claude["marketplace"]["category"],
                "homepage": m["homepage"],
            }],
        },
        f"{CODEX_PLUGIN}/.mcp.json": mcp_config(m, m["clients"]["codex"]),
        f"{CODEX_PLUGIN}/.codex-plugin/plugin.json": {
            "name": m["name"],
            "version": m["version"],
            "description": m["description"],
            **publisher(m),
            "keywords": m["keywords"],
            "skills": "./skills/",
            "mcpServers": "./.mcp.json",
            "interface": openai_interface(m),
        },
        # Codex reads this file before .claude-plugin/marketplace.json.
        ".agents/plugins/marketplace.json": {
            "name": m["name"],
            "interface": {"displayName": m["display_name"]},
            "plugins": [{
                "name": m["name"],
                "source": {"source": "local", "path": f"./{CODEX_PLUGIN}"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": m["clients"]["openai"]["listing"]["category"],
            }],
        },
    }


def dump(manifest):
    return json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"


def generated_files(m):
    """Return {path: bytes} for every generated file committed in the repository."""
    files = {path: dump(manifest).encode() for path, manifest in render(m).items()}
    # Each plugin folder is installed on its own, so it needs its own copy of the licence.
    for plugin in (PLUGIN, CODEX_PLUGIN):
        files[f"{plugin}/LICENSE"] = (ROOT / "LICENSE").read_bytes()
    # Codex reads skills only from inside its plugin folder, so it gets a copy.
    for path in plugin_files(f"{PLUGIN}/skills"):
        files[path.replace(PLUGIN, CODEX_PLUGIN, 1)] = (ROOT / path).read_bytes()
    return files


def plugin_files(folder):
    """Return the path of every file in a folder, without macOS .DS_Store files."""
    return sorted(
        p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob("*")
        if p.is_file() and p.name != ".DS_Store"
    )


# --- OpenAI ZIP --------------------------------------------------------------

def render_openai(m):
    """Return (plugin.json, mcp.json) for the OpenAI ZIP."""
    o = m["clients"]["openai"]
    plugin = {
        "$schema": f"{AGENT_PLUGINS}/plugin.schema.json",
        "name": m["name"],
        "version": m["version"],
        "description": m["description"],
        **publisher(m),
        "keywords": m["keywords"],
    }
    plugin["extensions"] = {"com.openai": drop_empty({
        "interface": drop_empty({
            **openai_interface(m),
            "logo": o.get("icon"),
            "composerIcon": o.get("icon"),
        }),
        "review": o.get("review"),
    })}

    # Public client: PKCE, no secret. Endpoints and scopes come from OAuth discovery.
    auth = {
        "type": "oauth",
        "client": {"mode": "provided", "clientId": o["oauth_client_id"],
                   "tokenEndpointAuthMethod": "none"},
    }
    mcp = {
        "$schema": f"{AGENT_PLUGINS}/mcp.schema.json",
        "mcpServers": {m["mcp"]["server"]: {
            "type": "streamable-http",
            "url": m["mcp"]["url"],
            "extensions": {"com.openai": {"auth": auth}},
        }},
    }
    return plugin, mcp


def build_openai(m):
    plugin, mcp = render_openai(m)
    # Skills come from the plugin folder; the ZIP stores them at its root. The icon keeps its path.
    paths = ["LICENSE", f"{PLUGIN}/skills"]
    icon = (m["clients"]["openai"].get("icon") or "").removeprefix("./")
    if icon:
        paths.append(icon)
    # Tracked files only.
    tracked = subprocess.run(
        ["git", "ls-files", "--", *paths], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.split()
    files = {f.removeprefix(f"{PLUGIN}/"): f for f in tracked}
    if icon and icon not in files:
        sys.exit(f"error: icon {icon} is not committed")

    zip_path = ROOT / "dist" / f"{m['name']}-{m['version']}-openai.zip"
    zip_path.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("plugin.json", dump(plugin))
        archive.writestr("mcp.json", dump(mcp))
        for arc, src in sorted(files.items()):
            archive.write(ROOT / src, arc)
    names = ["plugin.json", "mcp.json", *sorted(files)]
    print(f"Built {zip_path.relative_to(ROOT)}: {', '.join(names)}")


# --- Claude Connectors Directory -------------------------------------------------

def print_claude_ai(m):
    """Print the values to enter at claude.ai/directory/manage, step by step."""
    c, links = m["clients"]["claude_ai"], m.get("links") or {}
    listing = c["listing"]

    def field(label, value, limit=None):
        if value in (None, "", []):
            print(f"  {label}: (not set)")
            return
        if isinstance(value, bool):
            value = "Yes" if value else "No"
        if isinstance(value, list):
            value = "\n".join(f"- {v}" for v in value)
        count = f" ({len(value)}/{limit})" if limit else ""
        if "\n" in value or len(value) > 80:
            print(f"  {label}{count}:")
            print(textwrap.indent(value, "    "))
        else:
            print(f"  {label}{count}: {value}")

    print("Claude Connectors Directory: https://claude.ai/directory/manage")
    print("\n1. Connection")
    field("Server URL", m["mcp"]["url"])
    print("\n2. Tools")
    print("  Synced from the server: every tool needs a title and readOnlyHint or destructiveHint.")
    print("\n3. Listing")
    field("Server name", m["display_name"], 100)
    field("One-liner", listing["one_liner"], 200)
    field("Description", listing["description"], 2000)
    field("Categories", listing["categories"])
    field("Documentation URL", links.get("documentation"))
    field("Privacy policy URL", links.get("privacy_policy"))
    field("Support contact", links.get("support"))
    field("Icon", m.get("icon"))
    field("URL slug (permanent)", listing["slug"])
    print("\n4. Use cases")
    field("Primary use cases", c["use_cases"])
    field("Prerequisites", c["prerequisites"])
    field("Reads or writes data", c["data_access"])
    print("\n5. Company")
    field("Company name", m["author"]["name"])
    field("Website", links.get("website"))
    field("Primary contact", c["company"]["contact"])
    print("\n6. Authentication")
    field("OAuth client ID", c["oauth_client_id"])
    print("  OAuth client secret: none, claude-ai is a public client.")
    print("  Redirect URI to register on Hydra: https://claude.ai/api/mcp/auth_callback")
    print("\n7. Data handling")
    field("Underlying API", c["data_handling"]["api"])
    field("Personal health data", c["data_handling"]["personal_health_data"])
    field("Sponsored content", c["data_handling"]["sponsored_content"])


def claude_ai_warnings(m):
    """Fields the Claude directory listing requires but metadata/plugin.yaml leaves empty."""
    c, links = m["clients"]["claude_ai"], m.get("links") or {}
    for key in ("documentation", "privacy_policy", "support"):
        if not links.get(key):
            yield f"links.{key} is empty: the Claude directory requires it"
    if not m.get("icon"):
        yield "icon is empty: the Claude directory requires it"
    if not c["listing"]["categories"]:
        yield "clients.claude_ai.listing.categories is empty: choose 1 to 5"
    if not c["company"]["contact"]:
        yield "clients.claude_ai.company.contact is empty: the portal asks for a primary contact"


# --- Validation ----------------------------------------------------------------

def png_size(path):
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def errors(m):
    """Problems that make a manifest invalid. Each yields a message."""
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", m["name"]) or len(m["name"]) > 64:
        yield "name: use lowercase letters, digits and single hyphens, at most 64 characters"
    if not isinstance(m["version"], str) or not re.fullmatch(r"\d+\.\d+\.\d+", m["version"]):
        yield 'version: use a quoted semantic version, such as "1.0.0"'
    if len(m["display_name"]) > 30:
        yield "display_name: at most 30 characters"

    links = m.get("links") or {}
    urls = {
        "author.url": m["author"].get("url"), "homepage": m["homepage"],
        "repository": m["repository"], "mcp.url": m["mcp"]["url"],
        **{f"links.{k}": v for k, v in links.items()},
    }
    for key, url in urls.items():
        if url and not url.startswith("https://"):
            yield f"{key}: must be an HTTPS URL"

    icons = {
        "icon": (m.get("icon"), PLUGIN),
        "clients.openai.icon": (m["clients"]["openai"].get("icon"), "."),
    }
    for key, (icon, folder) in icons.items():
        if not icon:
            continue
        path = ROOT / folder / icon
        if not icon.startswith("./"):
            yield f"{key}: use a path that starts with ./"
        elif not path.is_file():
            yield f"{key}: {path.relative_to(ROOT)} does not exist"
        elif (size := png_size(path)) is None:
            yield f"{key}: must be a PNG"
        elif size[0] != size[1] or not 512 <= size[0] <= 2048:
            yield f"{key}: must be square, 512 to 2048 px (is {size[0]}x{size[1]})"
        elif path.stat().st_size >= 2 * 1024 * 1024:
            yield f"{key}: must be under 2 MB"

    listing = m["clients"]["openai"]["listing"]
    short = listing["short_description"]
    if len(short) > 30 or "\n" in short:
        yield f"clients.openai.listing.short_description: one line, at most 30 characters (is {len(short)})"
    if len(listing["long_description"]) > 4000:
        yield "clients.openai.listing.long_description: at most 4000 characters"
    if len(listing["developer_name"]) > 80:
        yield "clients.openai.listing.developer_name: at most 80 characters"
    prompts = listing.get("default_prompts") or []
    if len(prompts) > 3 or len(set(prompts)) != len(prompts) or any(len(p) > 128 for p in prompts):
        yield "clients.openai.listing.default_prompts: at most 3, unique, at most 128 characters each"
    if listing["category"] not in OPENAI_CATEGORIES:
        yield f"clients.openai.listing.category: one of {', '.join(sorted(OPENAI_CATEGORIES))}"
    if len(m["keywords"]) > 25:
        yield "keywords: at most 25"

    claude_ai = m["clients"]["claude_ai"]["listing"]
    if len(claude_ai["one_liner"]) > 200:
        yield "clients.claude_ai.listing.one_liner: at most 200 characters"
    if len(claude_ai["description"]) > 2000:
        yield "clients.claude_ai.listing.description: at most 2000 characters"
    if len(claude_ai["categories"]) > 5:
        yield "clients.claude_ai.listing.categories: at most 5"
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", claude_ai["slug"]):
        yield "clients.claude_ai.listing.slug: use lowercase letters, digits and single hyphens"


def openai_warnings(m):
    """Fields the OpenAI review requires but a package upload accepts without."""
    links = m.get("links") or {}
    for key in ("website", "support", "privacy_policy", "terms_of_service"):
        if not links.get(key):
            yield f"links.{key} is empty: OpenAI review requires it"
    if not m["clients"]["openai"].get("icon"):
        yield "clients.openai.icon is empty: OpenAI review requires an app icon"
    review = m["clients"]["openai"].get("review") or {}
    cases = review.get("test_cases") or {}
    if len(cases.get("positive") or []) != 5 or len(cases.get("negative") or []) != 3:
        yield "clients.openai.review.test_cases: initial review needs 5 positive and 3 negative cases"
    if not review.get("demo_recording_url"):
        yield "clients.openai.review.demo_recording_url is empty: OpenAI review requires it"


# --- CLI -------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("manifests", help="write every manifest and the Codex plugin")
    commands.add_parser("check", help="fail if a generated file is out of date")
    commands.add_parser("openai", help="build the OpenAI ZIP")
    commands.add_parser("claude-ai", help="print the Claude Connectors Directory listing")
    args = parser.parse_args()

    m = yaml.safe_load(METADATA.read_text())
    if problems := list(errors(m)):
        sys.exit("\n".join(f"error: metadata/plugin.yaml: {p}" for p in problems))

    if args.command == "openai":
        for w in openai_warnings(m):
            print(f"warning: {w}", file=sys.stderr)
        build_openai(m)
        return
    if args.command == "claude-ai":
        print_claude_ai(m)
        sys.stdout.flush()
        for w in claude_ai_warnings(m):
            print(f"warning: {w}", file=sys.stderr)
        return

    stale = []
    files = generated_files(m)
    for path, content in files.items():
        target = ROOT / path
        if target.exists() and target.read_bytes() == content:
            continue
        if args.command == "check":
            stale.append(path)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            print(f"wrote {path}")
    # The whole Codex folder is generated: a file left there belongs to a removed skill.
    for path in plugin_files(CODEX_PLUGIN):
        if path in files:
            continue
        if args.command == "check":
            stale.append(path)
        else:
            (ROOT / path).unlink()
            print(f"removed {path}")
    if stale:
        sys.exit(
            "error: out of date with metadata/plugin.yaml or plugins/hostaway/skills: " + ", ".join(stale)
            + "\nRun scripts/build.py manifests and commit the result."
        )


if __name__ == "__main__":
    main()

# Contributing

This repository holds the plugin packaging and agent skills for the Hostaway MCP
server. The server itself is developed separately by Hostaway, so issues with tool
behaviour or data are best reported through Hostaway support.

* [Reporting issues](#reporting-issues)
* [Prerequisites](#prerequisites)
* [How the repository works](#how-the-repository-works)
* [Common tasks](#common-tasks)
* [Reference](#reference)
* [Pull requests](#pull-requests)

## Reporting issues

* **Bugs**: open a [bug report](https://github.com/Hostaway/ai-toolkit/issues/new?template=bug_report.yml).
* **Ideas**: open an [enhancement request](https://github.com/Hostaway/ai-toolkit/issues/new?template=enhancement.yml).
* **Security**: follow [SECURITY.md](SECURITY.md). Do not open a public issue.

## Prerequisites

* [uv](https://docs.astral.sh/uv/getting-started/installation/): runs
  `scripts/build.py` and installs its only dependency (PyYAML) on first run.
* [Claude Code](https://code.claude.com/docs): to test the plugin locally and to run
  `claude plugin validate`.

## How the repository works

Every AI tool reads its own manifest, but most of the content is the same: name,
version, description, endpoint and listing links. That content is written once, in
[`metadata/plugin.yaml`](metadata/plugin.yaml), and `scripts/build.py` generates every
manifest from it.

| Path | What it is | Edit by hand? |
| --- | --- | --- |
| `metadata/plugin.yaml` | Source of truth for every manifest and directory listing | Yes |
| `scripts/build.py` | Generates the manifests, builds the OpenAI ZIP, prints the Claude listing | Yes |
| `plugins/hostaway/` | The Claude Code plugin, submitted to the Claude plugin directory | See below |
| `plugins/hostaway/skills/` | Agent skills, one folder per skill, for every AI tool | Yes |
| `plugins/hostaway/README.md`, `plugins/hostaway/assets/` | Plugin readme and icon | Yes |
| `plugins/hostaway/.claude-plugin/plugin.json`, `plugins/hostaway/.mcp.json` | Claude Code plugin and its MCP server | No, generated |
| `plugins/hostaway/LICENSE` | Copy of `LICENSE` | No, generated |
| `.claude-plugin/marketplace.json` | Claude Code marketplace, points at `plugins/hostaway` | No, generated |
| `assets/hostaway-logo-1024.png` | OpenAI logo, included in the OpenAI ZIP | Yes |
| `plugin.json`, `mcp.json` | Agent Plugins: ChatGPT, Codex, Kiro | No, generated |
| `gemini-extension.json` | Gemini CLI | No, generated |
| `dist/` | OpenAI ZIP output, not committed | No |

The generated files are committed because Claude Code and Gemini install the plugin
straight from this repository. CI runs `scripts/build.py check` on every pull
request and fails if a generated file differs from `metadata/plugin.yaml`.

The ChatGPT and Claude directories do not read this repository:

* **OpenAI** takes a ZIP uploaded at
  [platform.openai.com/plugins](https://platform.openai.com/plugins), built by
  `scripts/build.py openai`.
* **Claude** takes a listing entered by hand at
  [claude.ai/directory/manage](https://claude.ai/directory/manage), printed by
  `scripts/build.py claude-ai`.

### Why the Claude Code plugin is in a subfolder

The Claude plugin directory accepts scripts and build files only from verified
organisations. It also rejects `CLAUDE.md` and `AGENTS.md`, and any file that the
plugin's text names in a shell command. So we submit `plugins/hostaway/` on its own and
keep the tooling outside it. Inside that folder:

* Add only Markdown, the generated manifests, the licence and PNG images.
* Never name `scripts/build.py` or another command, so keep build instructions in this
  file.

## Common tasks

### Change the name, description, links or endpoint

1. Edit [`metadata/plugin.yaml`](metadata/plugin.yaml).
2. Run `scripts/build.py manifests`. It checks each value against the directory
   limits, such as the 30-character OpenAI subtitle, the OpenAI categories and the
   icon size, before it writes anything.
3. Commit `metadata/plugin.yaml` and the regenerated manifests together.

### Release a new version

1. Raise `version` in `metadata/plugin.yaml`. Keep it quoted, such as `"0.2.0"`.
2. Run `scripts/build.py manifests` and commit.
3. Upload a new ZIP to OpenAI (see below). OpenAI needs a new version number for every
   package upload.

### Add a skill

1. Create `plugins/hostaway/skills/<name>/SKILL.md`, with `name` and `description` in
   the front matter.
2. Name only tools that the Hostaway MCP server exposes.
3. Add the skill to the table in
   [`plugins/hostaway/skills/README.md`](plugins/hostaway/skills/README.md).

Claude Code picks up the skills folder on its own, and the OpenAI ZIP copies it, so no
manifest changes are needed.

### Test locally in Claude Code

```bash
claude --plugin-dir plugins/hostaway                 # load this checkout as a plugin
claude plugin validate plugins/hostaway --strict     # check the plugin manifest and skills
claude plugin validate . --strict                    # check the marketplace
```

In Claude Code, run `/mcp` to sign in.

### Publish to ChatGPT and Codex

1. Run `scripts/build.py openai`. It writes `dist/hostaway-<version>-openai.zip`, with
   `plugin.json`, `mcp.json`, `LICENSE`, the skills from `plugins/hostaway/` and the icon
   set in `clients.openai.icon`, using only files tracked by git. It prints a warning for each field the OpenAI review requires and
   `metadata/plugin.yaml` does not set yet.
2. Upload the ZIP at [platform.openai.com/plugins](https://platform.openai.com/plugins).
3. In **Metadata & Skills → Review information**, enter the reviewer credentials. They
   never go in the ZIP.

### Publish to the Claude Connectors Directory

1. Run `scripts/build.py claude-ai`. It prints the listing in the portal's step order,
   with character counts against each limit, and a warning for each required field
   that is still empty.
2. Enter the values at [claude.ai/directory/manage](https://claude.ai/directory/manage).
   The OAuth client secret is entered there only.

See [Claude: Submit a connector to the directory](https://claude.com/docs/connectors/building/submission).

### Publish to the Claude plugin directory

Submit the `plugins/hostaway` folder, not the repository root.

## Reference

### OAuth clients

The endpoint `https://mcp.hostaway.com/mcp` accepts only OAuth tokens from Hostaway's
authorization server (`hydra-auth.hostaway.com`). Each AI tool signs in with its own
client on that server:

| AI tool | Client | Where it is set |
| --- | --- | --- |
| Claude Code | `claude-code`, public, callback `http://localhost:19876/callback` | `plugins/hostaway/.mcp.json` |
| ChatGPT and Codex | `chatgpt`, public with PKCE, no client secret | OpenAI ZIP only |
| Claude (web, desktop and mobile) | `claude-ai`, client secret held by Anthropic | Claude developer portal |
| Gemini | None yet | — |

All client ids live in `metadata/plugin.yaml`. Authorization and token endpoints and
scopes come from OAuth discovery, starting at
`https://mcp.hostaway.com/.well-known/oauth-protected-resource`.

### Why `mcp.json` and `.mcp.json`

Agent Plugins requires the root `mcp.json` filename and its transport name
(`streamable-http`). Claude Code reads `plugins/hostaway/.mcp.json` with its own
transport name (`http`).

### What the OpenAI ZIP adds

The ZIP's `plugin.json` and `mcp.json` are the repository's files with an
`extensions["com.openai"]` block added, built from the `clients.openai` section of
`metadata/plugin.yaml`:

* In `plugin.json`: the directory listing (`interface`: subtitle, description,
  category, listing links, starter prompts, icon) and the review material (`review`: test cases, demo
  recording). See
  [OpenAI: Manifest fields](https://developers.openai.com/plugins/deploy/submission#manifest-fields).
* In `mcp.json`: the `chatgpt` OAuth client. See
  [OpenAI: Configure MCP authentication](https://developers.openai.com/plugins/build/plugins#configure-mcp-authentication).

```json
"extensions": {
  "com.openai": {
    "auth": {
      "type": "oauth",
      "client": { "mode": "provided", "clientId": "chatgpt", "tokenEndpointAuthMethod": "none" }
    }
  }
}
```

These blocks are in the ZIP only, for three reasons:

* The Agent Plugins schema does not allow `extensions` on an MCP server, so the
  repository's `mcp.json` stays valid for other Agent Plugins clients.
* The `chatgpt` client accepts only ChatGPT's callback URL, so other clients that read
  the repository cannot use it.
* The listing and review material matter only to the OpenAI directory.

## Pull requests

* Do not edit the generated manifests by hand: change `metadata/plugin.yaml` and run
  `scripts/build.py manifests`.
* Skills must name only tools that the Hostaway MCP server exposes.
* Never commit OAuth client secrets, reviewer credentials, access tokens or other
  credentials.

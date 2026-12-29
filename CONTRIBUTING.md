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

The plugin supports two platforms, Claude and OpenAI (ChatGPT and Codex). Each reads
its own manifests, but most of the content is the same: name, version, description,
endpoint and listing links. That content is written once, in
[`metadata/plugin.yaml`](metadata/plugin.yaml), and `scripts/build.py` generates all the
manifests from it.

| Path | What it is | Edit by hand? |
| --- | --- | --- |
| `metadata/plugin.yaml` | Source of truth for every manifest and directory listing | Yes |
| `scripts/build.py` | Generates the manifests, builds the OpenAI ZIP, prints the Claude listing | Yes |
| `plugins/hostaway/` | The Claude Code plugin, submitted to the Claude plugin directory | See below |
| `plugins/hostaway/skills/` | Agent skills, one folder per skill, for Claude and OpenAI | Yes |
| `plugins/hostaway/README.md`, `plugins/hostaway/assets/` | Plugin readme and icon | Yes |
| `plugins/hostaway/.claude-plugin/plugin.json`, `plugins/hostaway/.mcp.json` | Claude Code plugin and its MCP server | No, generated |
| `plugins/hostaway/LICENSE` | Copy of `LICENSE` | No, generated |
| `.claude-plugin/marketplace.json` | Claude Code marketplace, points at `plugins/hostaway` | No, generated |
| `plugins/hostaway-codex/` | The Codex plugin, with a copy of the skills | No, generated |
| `.agents/plugins/marketplace.json` | Codex marketplace, points at `plugins/hostaway-codex` | No, generated |
| `assets/hostaway-logo-1024.png` | OpenAI logo, included in the OpenAI ZIP | Yes |
| `dist/` | OpenAI ZIP output, not committed | No |

The Claude and Codex plugins are committed because both apps read them straight from this
repository. CI runs `scripts/build.py check` on every pull request and fails if a
generated file is out of date.

The OpenAI directory and the Claude Connectors Directory do not read this repository:

* **OpenAI** takes a ZIP uploaded at
  [platform.openai.com/plugins](https://platform.openai.com/plugins), built by
  `scripts/build.py openai`.
* **Claude** takes a listing entered by hand at
  [claude.ai/directory/manage](https://claude.ai/directory/manage), printed by
  `scripts/build.py claude-ai`.

### Why the Claude Code plugin is in a subfolder

The Claude plugin directory accepts scripts and build files only from verified
organisations. It also rejects `CLAUDE.md` and `AGENTS.md`, and it checks the words in
every file. So we submit `plugins/hostaway/` on its own and keep the tooling outside it.
The path of a submission cannot change, so do not move or rename the folder.

[AGENTS.md](AGENTS.md#the-claude-code-plugin-folder) lists what may go in it. In short:
only Markdown, the generated manifests, the licence and PNG images, with no install
steps, commands or names of settings files in the text.

### Why Codex has its own plugin folder

Codex can also install the Claude plugin, but then it signs in with the `claude-code`
client, and Hydra refuses the callback URL that Codex uses. So Codex gets its own folder,
with the `codex` client. Codex reads `.agents/plugins/marketplace.json` before
`.claude-plugin/marketplace.json`, so it finds the right one. Claude Code does not read
`.agents/`.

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
3. **Claude plugin directory**: merge to the branch the submission follows. The
   directory picks up the new commit and checks it, with no new submission. Follow the
   result at [claude.ai/directory/manage](https://claude.ai/directory/manage).
4. **OpenAI**: upload a new ZIP (see below). OpenAI needs a new version number for every
   package upload.
5. **Claude Connectors Directory**: if the listing texts changed, enter them again by
   hand (see below).

### Add a skill

1. Create `plugins/hostaway/skills/<name>/SKILL.md`, with `name` and `description` in
   the front matter.
2. Name only tools that the Hostaway MCP server exposes.
3. Add the skill to the table in
   [`plugins/hostaway/README.md`](plugins/hostaway/README.md).

4. Run `scripts/build.py manifests` to copy the skill to `plugins/hostaway-codex/`, and
   commit both. Do the same when you change or remove a skill.

Claude Code picks up the skills folder on its own, and the OpenAI ZIP copies it, so no
manifest changes are needed.

### Test locally in Claude Code

```bash
claude --plugin-dir plugins/hostaway                 # load this checkout as a plugin
claude plugin validate plugins/hostaway --strict     # check the plugin manifest and skills
claude plugin validate . --strict                    # check the marketplace
```

In Claude Code, run `/mcp` to sign in.

### Test locally in Codex

```bash
codex plugin marketplace add .       # use this checkout as a marketplace
codex plugin add hostaway@hostaway   # install the plugin from it
codex mcp login hostaway             # sign in
```

Codex installs a copy of the plugin. After a change, run the second command again.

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
   For the OAuth client, enter only the client id `claude-ai`: there is no client secret.

See [Claude: Submit a connector to the directory](https://claude.com/docs/connectors/building/submission).

### Publish to the Claude plugin directory

Submit the `plugins/hostaway` folder, not the repository root, at
[claude.ai/directory/manage](https://claude.ai/directory/manage). See
[Claude: Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist).

## Reference

### OAuth clients

The endpoint `https://mcp.hostaway.com/mcp` accepts only OAuth tokens from Hostaway's
authorization server (`hydra-auth.hostaway.com`). Each AI tool signs in with its own
client on that server:

| AI tool | Client | Where it is set |
| --- | --- | --- |
| Claude Code | `claude-code`, public, callback `http://localhost:19876/callback` | `plugins/hostaway/.mcp.json` |
| ChatGPT | `chatgpt`, public with PKCE, no client secret | OpenAI ZIP only |
| Codex | `codex`, public, no client secret, callback `http://127.0.0.1:<port>/callback/C5opNup0dvmW` | `plugins/hostaway-codex/.mcp.json` |
| Claude (web, desktop and mobile) | `claude-ai`, public, no client secret | Claude developer portal |

Codex derives the last part of its callback from the server URL, and Hydra accepts any
port. The OpenAI ZIP holds one client id, `chatgpt`, which does not accept this callback.

All client ids live in `metadata/plugin.yaml`. Authorization and token
endpoints and scopes come from OAuth discovery, starting at
`https://mcp.hostaway.com/.well-known/oauth-protected-resource`.

### Why `mcp.json` and `.mcp.json`

OpenAI reads `mcp.json` at the root of the ZIP, in the Agent Plugins format, with the
transport name `streamable-http`. Claude Code and Codex each read the `.mcp.json` in their
own plugin folder, with the transport name `http`.

### What is in the OpenAI manifests

The ZIP's `plugin.json` and `mcp.json` hold the shared values plus an
`extensions["com.openai"]` block, built from the `clients.openai` section of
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

## Pull requests

* Do not edit the generated manifests by hand: change `metadata/plugin.yaml` and run
  `scripts/build.py manifests`.
* Skills must name only tools that the Hostaway MCP server exposes.
* Never commit OAuth client secrets, reviewer credentials, access tokens or other
  credentials.

# Agent instructions

## Manifests are generated

Every plugin manifest is generated from [`metadata/plugin.yaml`](metadata/plugin.yaml):
`plugin.json`, `mcp.json`, `gemini-extension.json`, `.claude-plugin/marketplace.json`,
`plugins/hostaway/.claude-plugin/plugin.json` and `plugins/hostaway/.mcp.json`. The
script also copies `LICENSE` to `plugins/hostaway/LICENSE`.

* Never edit those JSON files by hand. Change `metadata/plugin.yaml` instead.
* After every change to `metadata/plugin.yaml`, run `scripts/build.py manifests` and
  commit the YAML and the regenerated JSON files together.
* Before committing, run `scripts/build.py check`. CI runs the same check and fails
  the pull request if a manifest is out of date.
* If the script rejects a value (subtitle length, category, icon size), fix the value
  in `metadata/plugin.yaml`; do not work around the check.

## Directory listings

* OpenAI (ChatGPT, Codex): `scripts/build.py openai` builds the ZIP in `dist/`. Its
  warnings list the fields the OpenAI review still needs.
* Claude Connectors Directory: `scripts/build.py claude-ai` prints the values to enter
  by hand at claude.ai/directory/manage.

## Never commit secrets

OAuth client secrets and reviewer credentials go in the OpenAI and Anthropic portals
only, never in this repository or in the ZIP.

## The Claude Code plugin folder

`plugins/hostaway/` is the folder submitted to the Claude plugin directory. The
directory rejects scripts, build files, `CLAUDE.md`, `AGENTS.md` and any file that the
plugin's text names in a shell command. So:

* Put nothing in `plugins/hostaway/` but Markdown, the generated manifests, the
  licence and PNG images.
* Never name `scripts/build.py` or another command in a file inside it.

## Skills

Put each skill in `plugins/hostaway/skills/<name>/SKILL.md` and add it to the table in
[`plugins/hostaway/skills/README.md`](plugins/hostaway/skills/README.md). Skills must
name only tools that the Hostaway MCP server exposes.

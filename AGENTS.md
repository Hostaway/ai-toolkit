# Agent instructions

## Manifests are generated

Every plugin manifest is generated from [`metadata/plugin.yaml`](metadata/plugin.yaml):
`plugin.json`, `mcp.json`, `.mcp.json`, `.claude-plugin/plugin.json`,
`.claude-plugin/marketplace.json`, `.cursor-plugin/plugin.json` and
`gemini-extension.json`.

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

## Skills

Put each skill in `skills/<name>/SKILL.md` and add it to the table in
[`skills/README.md`](skills/README.md). Skills must name only tools that the Hostaway
MCP server exposes.

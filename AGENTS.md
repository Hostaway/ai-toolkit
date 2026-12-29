# Agent instructions

## Manifests are generated

This repository supports two platforms: Claude and OpenAI (ChatGPT and Codex). Their
manifests are generated from [`metadata/plugin.yaml`](metadata/plugin.yaml):

* Claude, committed: `.claude-plugin/marketplace.json`,
  `plugins/hostaway/.claude-plugin/plugin.json` and `plugins/hostaway/.mcp.json`. The
  script also copies `LICENSE` to `plugins/hostaway/LICENSE`.
* Codex, committed: `.agents/plugins/marketplace.json` and the whole
  `plugins/hostaway-codex/` folder, with copies of the skills and of `LICENSE`.
* OpenAI directory, not committed: `plugin.json` and `mcp.json`, written only into the ZIP.

When you change them:

* Never edit those JSON files by hand. Change `metadata/plugin.yaml` instead.
* Never edit anything in `plugins/hostaway-codex/`. Change `metadata/plugin.yaml`, or the
  skill in `plugins/hostaway/skills/`.
* After every change to `metadata/plugin.yaml` or to a skill, run
  `scripts/build.py manifests` and commit the change and the regenerated files together.
* Before committing, run `scripts/build.py check`. CI runs the same check and fails
  the pull request if a generated file is out of date.
* If the script rejects a value (subtitle length, category, icon size), fix the value
  in `metadata/plugin.yaml`; do not work around the check.

## Directory listings

* OpenAI (ChatGPT, Codex): `scripts/build.py openai` builds the ZIP in `dist/`. Its
  warnings list the fields the OpenAI review still needs.
* Claude Connectors Directory: `scripts/build.py claude-ai` prints the values to enter
  by hand at claude.ai/directory/manage.

## Never commit secrets

The OAuth clients (`claude-code`, `claude-ai`, `chatgpt` and `codex`) are public: they
have a client id and no client secret. Do not ask for a secret or add a field for one.

Reviewer credentials go in the OpenAI and Anthropic portals only, never in this
repository or in the ZIP.

## The Claude Code plugin folder

`plugins/hostaway/` is the folder submitted to the Claude plugin directory. Do not move
or rename it: the path of a submission cannot change. The directory rejects scripts,
build files, `CLAUDE.md` and `AGENTS.md`, and it checks the words in every file. So:

* Put nothing in `plugins/hostaway/` but Markdown, the generated manifests, the
  licence and PNG images.
* Write no install steps, shell or slash commands, package manager names, environment
  variables, hook names or Claude Code options in it. Do not name settings or agent
  files, such as `.mcp.json` or `CLAUDE.md`. Setup steps go in the help article, and
  commands in the root `README.md` or `CONTRIBUTING.md`.
* Put web addresses only in its `README.md`, its `LICENSE` and the generated manifests,
  never in a skill. Write links as plain `[text](target)`.

## Skills

Put each skill in `plugins/hostaway/skills/<name>/SKILL.md` and add it to the table in
[`plugins/hostaway/README.md`](plugins/hostaway/README.md). Then run
`scripts/build.py manifests`, which copies it to the Codex plugin. Skills must name only
tools that the Hostaway MCP server exposes.

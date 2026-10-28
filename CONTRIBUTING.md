# Contributing

Thanks for your interest in the Hostaway MCP Server plugin.

This repository holds the plugin packaging and agent skills. The MCP server itself
is developed separately by Hostaway, so issues with tool behavior or data are best
reported through Hostaway support.

## Reporting issues

* **Bugs**: open a [bug report](https://github.com/Hostaway/ai-toolkit/issues/new?template=bug_report.yml).
* **Ideas**: open an [enhancement request](https://github.com/Hostaway/ai-toolkit/issues/new?template=enhancement.yml).
* **Security**: follow [SECURITY.md](SECURITY.md). Do not open a public issue.

## Pull requests

* Keep the manifests aligned: an endpoint change touches `.mcp.json`, `mcp.json` and
  `gemini-extension.json`; a version or description change touches every manifest.
* Put each skill in `skills/<name>/SKILL.md`, with `name` and `description` in the
  front matter, and add it to the table in [`skills/README.md`](skills/README.md).
* Skills must name only tools that the Hostaway MCP server exposes.
* Never commit access tokens or other credentials.

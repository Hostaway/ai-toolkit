<h1 align="center">Hostaway MCP Server</h1>

<p align="center">
  <b>The official Model Context Protocol (MCP) server and agent skills for Hostaway: give your AI tools access to your listings, reservations, calendar and finance data.</b>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-0052CC" alt="License: Apache 2.0"></a>
  <img src="https://img.shields.io/badge/Status-In_development-F5A623" alt="Status: In development">
  <a href="https://modelcontextprotocol.io"><img src="https://img.shields.io/badge/Model_Context_Protocol-compatible-000000?logo=modelcontextprotocol&logoColor=white" alt="Model Context Protocol compatible"></a>
</p>

---

> [!IMPORTANT]
> **This project is in development and is not yet publicly available.** This repository
> is a placeholder for the plugin packaging and skills. The public endpoint, sign-in
> and install links will be added here when they are ready.

The **Hostaway MCP Server** connects MCP-compatible AI tools, such as Claude, ChatGPT,
Codex, Cursor and Gemini, to your Hostaway account. Once connected, you can ask your AI
tool about your properties in plain language, and it calls the right Hostaway
operations for you.

With the Hostaway MCP Server, you will be able to:

* **Find and review listings**: search by name, amenities or property type, and read details such as check-in times and custom fields.
* **Check reservations and availability**: see bookings by arrival, departure or stay dates, and see open nights, prices and minimum stays on the calendar.
* **Understand performance**: revenue, occupancy, owner statements and expenses per listing or per reservation.

## Contents

* [Supported tools](#supported-tools)
* [Plugin packaging and compatibility](#plugin-packaging-and-compatibility)
* [Development setup](#development-setup)
* [Roadmap](#roadmap)
* [Security](#security)
* [Support and feedback](#support-and-feedback)

---

## Supported tools

All tools are **read-only**. Tool names and parameters may change while the server is in development.

| Area | Tools |
| --- | --- |
| **Listings** | `listListings` · `getListing` · `listAmenities` · `listPropertyTypes` · `listCustomFields` |
| **Reservations and calendar** | `listReservations` · `getCalendar` |
| **Finance** | `getListingFinancials` · `listReservationFinancials` · `getOccupancy` · `listFinanceFormulas` · `listOwnerStatements` · `listExpenses` |

Every tool runs with the signed-in user's Hostaway permissions.

---

## Plugin packaging and compatibility

This repository publishes the same MCP server and skills in several package formats, so each client can use its own discovery and install flow:

| Format | Manifest and configuration | Shared components |
| --- | --- | --- |
| [Agent Plugins v1](https://agent-plugins.org/) (OpenAI Codex, ChatGPT, Kiro) | [`plugin.json`](plugin.json) and [`mcp.json`](mcp.json) | [`skills/`](skills/) |
| Claude Code plugin | [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) and [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) | [`.mcp.json`](.mcp.json) and [`skills/`](skills/) |
| Cursor plugin | [`.cursor-plugin/plugin.json`](.cursor-plugin/plugin.json) | [`.mcp.json`](.mcp.json) and [`skills/`](skills/) |
| Gemini extension | [`gemini-extension.json`](gemini-extension.json) | MCP server configuration embedded in the manifest |

Both `mcp.json` and `.mcp.json` are intentional. Agent Plugins requires the root `mcp.json` filename and its portable transport vocabulary (`streamable-http`). Claude Code and Cursor read `.mcp.json` with their own vocabulary (`http`). When you change the endpoint, update both files and `gemini-extension.json`. The OpenAI
OAuth client is in neither file: see [Packaging for ChatGPT and Codex](#packaging-for-chatgpt-and-codex).

See [`skills/README.md`](skills/README.md) for the available skills.

### Packaging for ChatGPT and Codex

The OpenAI plugin directory takes the Agent Plugins package as a ZIP, uploaded at
[platform.openai.com/plugins](https://platform.openai.com/plugins). To build it:

```bash
scripts/package_openai.py                # production: mcp.hostaway.com
scripts/package_openai.py --env staging  # staging: mcp.staging.hostaway.dev
```

Upload the staging ZIP as a separate plugin: it gets its own callback URL and domain
verification challenge, and the `chatgpt` client on the staging Hydra
(`hydra-auth.hostaway.eu`).

The script writes `dist/hostaway-<version>-openai.zip`, with `plugin.json`, `mcp.json`,
`skills/` and `LICENSE` at the root of the ZIP. It packages only files tracked by git,
and checks that `mcp.json` has a single HTTPS streamable-http server with no headers.
The Claude Code and Cursor configuration (`.mcp.json`, `.claude-plugin/`,
`.cursor-plugin/`) is not in the ZIP.

**The OAuth client is added at build time.** The ZIP's `mcp.json` is the repository's
`mcp.json` with one block added to the server: the OAuth client that ChatGPT uses with
Hostaway's authorization server. That client is `chatgpt`, a pre-registered public
client with PKCE and no client secret (see
[OpenAI: Configure MCP authentication](https://developers.openai.com/plugins/build/plugins#configure-mcp-authentication)):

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

Do not add this block to the repository's `mcp.json`. The script adds it to the ZIP's copy
only, for two reasons:

* The Agent Plugins schema does not allow `extensions` on a server, so the repository's
  file stays valid for other Agent Plugins clients.
* The `chatgpt` client accepts only ChatGPT's callback URL, so other clients that read
  the repository cannot use it.

To change the client, edit `OPENAI_AUTH` in [`scripts/package_openai.py`](scripts/package_openai.py).
Authorization and token endpoints and scopes come from OAuth discovery, starting at
`https://mcp.hostaway.com/.well-known/oauth-protected-resource`.

---

## Development setup

Every manifest points at `https://mcp.hostaway.com/mcp`, which accepts only OAuth tokens
from Hostaway's authorization server (`hydra-auth.hostaway.com`).

Claude Code signs in with the pre-registered public client `claude-code` and the
callback `http://localhost:19876/callback` (see [`.mcp.json`](.mcp.json)). Run `/mcp`
in Claude Code to sign in.

The Cursor and Gemini configurations do not have an OAuth client yet.

```bash
# Claude Code: load this repository as a plugin
claude --plugin-dir .

# or add it through the marketplace
claude plugin marketplace add ./
claude plugin install hostaway@hostaway
```

---

## Roadmap

* Public, Hostaway-hosted MCP endpoint
* OAuth 2.1 sign-in in place of the access token
* One-click install for Claude, ChatGPT, Cursor and VS Code
* More skills: reservations, finance, guest inbox and guest feedback
* MCP Registry listing (`server.json`)

---

## Security

MCP lets AI agents act with your account's permissions. Any MCP client or server you enable can cause an agent to take actions for you. Large language models are vulnerable to [prompt injection](https://owasp.org/www-community/attacks/PromptInjection) and related attacks, such as tool poisoning, which can instruct an agent to expose data.

To reduce risk, use only trusted MCP clients and servers, review which tools and data each agent can access, and keep your access token private.

To report a vulnerability, see [SECURITY.md](SECURITY.md).

---

## Support and feedback

Use [GitHub issues](https://github.com/Hostaway/ai-toolkit/issues) to report a bug in the plugin packaging or skills, or to suggest an improvement. For questions about your Hostaway account, contact Hostaway support.

## License

[Apache License 2.0](LICENSE)

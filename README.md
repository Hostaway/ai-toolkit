<h1 align="center">Hostaway MCP Server</h1>

<p align="center">
  <b>The official Model Context Protocol (MCP) server and agent skills for Hostaway: give your AI tools access to your listings, reservations, calendar, finance, guest messages, reviews and tasks.</b>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-0052CC" alt="License: Apache 2.0"></a>
  <img src="https://img.shields.io/badge/Status-In_development-F5A623" alt="Status: In development">
  <a href="https://modelcontextprotocol.io"><img src="https://img.shields.io/badge/Model_Context_Protocol-compatible-000000?logo=modelcontextprotocol&logoColor=white" alt="Model Context Protocol compatible"></a>
</p>

---

> [!IMPORTANT]
> **This project is in development and is not yet in the ChatGPT and Claude directories.**
> For now, you can test it in [Claude Code](#claude-code) and [Codex](#codex). The install
> links for the other AI tools will be added here when they are ready.

The **Hostaway MCP Server** connects MCP-compatible AI tools, such as Claude, ChatGPT
and Codex, to your Hostaway account. Once connected, you can ask your AI
tool about your properties in plain language, and it calls the right Hostaway
operations for you.

With the Hostaway MCP Server, you will be able to:

* **Find and review listings**: search by name, amenities or property type, and read details such as check-in times and custom fields.
* **Check reservations and availability**: see bookings by arrival, departure or stay dates, and see open nights, prices and minimum stays on the calendar.
* **Understand performance**: revenue and expenses per listing or per reservation, occupancy and owner statements per listing.
* **Follow guest messages and reviews**: read guest conversations, and see what guests praise and complain about.
* **Keep track of tasks**: see cleaning, maintenance and other tasks with their status, due date and assignee.

## Contents

* [Supported AI tools](#supported-ai-tools)
* [Supported tools](#supported-tools)
* [Skills](#skills)
* [Roadmap](#roadmap)
* [Security](#security)
* [Support and feedback](#support-and-feedback)
* [Contributing](#contributing)

---

## Supported AI tools

You sign in with your Hostaway account. Every request runs with your Hostaway
permissions, so the AI tool sees only what you can see in Hostaway.

| AI tool | How to connect | Status |
| --- | --- | --- |
| ChatGPT | Hostaway plugin in the OpenAI plugin directory | Coming soon |
| Claude (web, desktop and mobile) | Hostaway plugin (tools and skills) or connector (tools only) in the Claude directory | Coming soon |
| Claude Code | Plugin from this repository, see below | Available for testing |
| Codex | Plugin from this repository, see below | Available for testing |

### Claude Code

```bash
claude plugin marketplace add Hostaway/ai-toolkit
claude plugin install hostaway@hostaway
```

Then run `/mcp` in Claude Code and sign in with your Hostaway account.

### Codex

```bash
codex plugin marketplace add Hostaway/ai-toolkit
codex plugin add hostaway@hostaway
codex mcp login hostaway
```

The last command opens your browser to sign in with your Hostaway account.

### OAuth clients

Each AI tool signs in with its own OAuth client, because each one returns to a different
callback URL after the sign-in. All four are public clients: they have a client id and
**no client secret**.

| AI tool | Client ID | Client secret | Callback URL |
| --- | --- | --- | --- |
| Claude Code | `claude-code` | None | `http://localhost:19876/callback` |
| Claude (web, desktop, mobile and Cowork) | `claude-ai` | None | `https://claude.ai/api/mcp/auth_callback` |
| ChatGPT | `chatgpt` | None | `https://chatgpt.com/connector/oauth/<callback_id>` |
| Codex | `codex` | None | `http://127.0.0.1:<port>/callback/C5opNup0dvmW` |

You need to enter the client id only if you add the server by hand, for example as a custom
connector in Claude.

---

## Supported tools

All tools are **read-only**. Tool names and parameters may change while the server is in development.

| Area | Tools |
| --- | --- |
| **Listings** | `listListings` · `getListing` · `listAmenities` · `listPropertyTypes` · `listCustomFields` · `listListingFacts` |
| **Reservations and calendar** | `listReservations` · `getCalendar` |
| **Finance** | `getListingFinancials` · `listReservationFinancials` · `getOccupancy` · `listFinanceFormulas` · `listOwnerStatements` · `listExpenses` |
| **Guest messages and reviews** | `listConversations` · `listMessages` · `listReviews` |
| **Tasks** | `listTasks` · `getTask` · `listTaskAssignees` |

---

## Skills

Skills teach your AI tool how to use the Hostaway tools well, for example to look up a
listing's id before asking for its reservations. They are installed with the plugin
in ChatGPT, Codex, Claude and Claude Code. The Claude connector on its own does not
include them. See the [plugin README](plugins/hostaway/README.md#skills) for the list.

---

## Roadmap

* Listings in the ChatGPT and Claude directories
* The connector switched on for every Hostaway account
* More skills: reservations, finance, guest inbox and guest feedback
* MCP Registry listing (`server.json`)

---

## Security

MCP lets AI agents act with your account's permissions. Any MCP client or server you enable can cause an agent to take actions for you. Large language models are vulnerable to [prompt injection](https://owasp.org/www-community/attacks/PromptInjection) and related attacks, such as tool poisoning, which can instruct an agent to expose data.

To reduce risk, use only trusted MCP clients and servers, and review which tools and data each agent can access.

To report a vulnerability, see [SECURITY.md](SECURITY.md).

---

## Support and feedback

For questions about your Hostaway account, contact
[Hostaway support](https://support.hostaway.com/hc/en-us/requests/new). Use
[GitHub issues](https://github.com/Hostaway/ai-toolkit/issues) to report a bug in the
plugin or skills, or to suggest an improvement.

## Contributing

To change the plugin, add a skill or publish a new version, see
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache License 2.0](LICENSE)

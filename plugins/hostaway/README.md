# Hostaway plugin for Claude

Connect your Hostaway account and ask questions about your vacation rental business in plain language. See your listings, calendar and occupancy, upcoming and past reservations, revenue, expenses and owner statements, guest conversations and reviews, and cleaning and maintenance tasks. It's read-only: it looks up your data, but it cannot book, cancel, message guests or change settings. Sign in with your Hostaway login.

## Questions to try

- Summarize my guest reviews from the past 6 months: what do guests praise, and what do they complain about most?
- Which tasks are still open, and who is each one assigned to?
- Which of my listings had the most check-ins over the past year?
- Which of my listings had the highest and lowest occupancy over the past 3 months?
- What was my total revenue over the past year, which listings earned the most, and what were my biggest expenses?

## Set it up in Claude

1. In Claude, open Plugins, find Hostaway and add it.
2. Sign in with your Hostaway account.

Full steps: [https://support.hostaway.com/hc/en-us/articles/60263809676699](https://support.hostaway.com/hc/en-us/articles/60263809676699)

## What it adds

* The Hostaway MCP server at `https://mcp.hostaway.com/mcp`.
* Skills that teach Claude how to use the Hostaway tools well. See
  [`skills/README.md`](skills/README.md).

## Install

In Claude, open Plugins, find Hostaway and add it. Then sign in with your Hostaway account.

In Claude Code, run:

```
/plugin install hostaway --marketplace Hostaway/ai-toolkit
```

Then run `/mcp` and sign in with your Hostaway account.

## Support

For questions about your Hostaway account, contact
[Hostaway support](https://support.hostaway.com/hc/en-us/requests/new). To report a bug
in the plugin or its skills, open an issue at
[github.com/Hostaway/ai-toolkit](https://github.com/Hostaway/ai-toolkit/issues). 

## Licence

[Apache License 2.0](LICENSE)

# Hostaway plugin for Claude

This plugin connects Claude  to your Hostaway account through the Hostaway MCP
server, so you can ask about your listings, reservations, calendar, finance, guest
messages, reviews and tasks in plain language.

You sign in with your Hostaway account. Every request runs with your Hostaway
permissions, so Claude sees only what you can see in Hostaway. All tools are read-only.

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

Link to the help article for the full setup steps: [https://support.hostaway.com/hc/en-us/articles/60263809676699](https://support.hostaway.com/hc/en-us/articles/60263809676699)

For questions about your Hostaway account, contact
[Hostaway support](https://support.hostaway.com/hc/en-us/requests/new). To report a bug
in the plugin or its skills, open an issue at
[github.com/Hostaway/ai-toolkit](https://github.com/Hostaway/ai-toolkit/issues). 

## Licence

[Apache License 2.0](LICENSE)

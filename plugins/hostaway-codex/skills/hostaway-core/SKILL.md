---
name: hostaway-core
description: Use when the user asks about their Hostaway account (listings, reservations, calendar availability, guest messages, reviews, tasks, revenue, occupancy, owner statements or expenses) and the Hostaway MCP tools are connected.
---

# Hostaway core

Answer from the Hostaway MCP tools, never from memory. Each tool's description
explains its own filters, default dates and fields. The rules below are about using
the tools together.

The tools are read-only. If the user asks to change something, say that you cannot
and point them to the Hostaway dashboard.

## Find the right records

- Never guess an id: look it up first. When the user names a listing, start with
  `listListings`.
- Before you say that something about a listing is not recorded, check
  `listListingFacts` as well as `getListing`.

## Use the same dates everywhere

- If the user names a period, pass it explicitly to every tool you call.
- If they do not, remember that default periods differ: some tools cover the last
  calendar month, others the last 30 days. When an answer needs more than one tool,
  choose one period and pass it to all of them.
- To compare revenue with occupancy, pass the same `stay_from` and `stay_last` to
  `getListingFinancials` and `getOccupancy`. By default the first counts arrivals and
  the second counts nights.
- Always say which date range the answer covers.

## Give complete figures

- Results come in pages. Before you count, rank or add up rows, read every page or use
  the totals in the result. If you stop early, say that the answer is partial.
- Never add amounts in different currencies: give one total per currency.

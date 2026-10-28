---
name: hostaway-core
description: Use when the user asks about their Hostaway account (listings, reservations, calendar availability, revenue, occupancy, owner statements or expenses) and the Hostaway MCP tools are connected.
---

# Hostaway core

> **Preview.** This skill is a placeholder and will be expanded as the Hostaway
> MCP server's tool set settles.

Answer from the Hostaway MCP tools, never from memory. The tools are read-only.

## Find before you fetch

Never guess an id: look it up first.

1. Start with `listListings` to find the listings the user means (it supports
   fuzzy name search).
2. Use `getListing` for one listing's detail; pass `fields` to ask only for the
   columns you need.
3. Use `listReservations` for bookings and `getCalendar` for availability,
   nightly prices and minimum stays.

## Money and performance

- `getListingFinancials`: revenue and other finance formulas per listing.
- `listReservationFinancials`: the same, per reservation.
- `getOccupancy`: nights available and booked, occupancy and revenue.
- `listFinanceFormulas`: the formula names the finance tools accept.
- `listOwnerStatements` and `listExpenses`: owner statements and the expenses on them.

Finance tools default to arrivals in the last calendar month. If the user
names a period, pass it explicitly, and say which date range you used.

## Catalogues

`listAmenities`, `listPropertyTypes` and `listCustomFields` return the ids that
the listing filters take.

# Financial News Triage Methodology

## Purpose

The first analysis layer helps editors sort incoming events by topic and editorial urgency. It is a deterministic keyword ruleset, not an AI fact-checker, market-impact model, price forecast, or trading system.

## Output

Each annotation is linked to the immutable source \`event_id\` and includes:
- matched topics (for example central-bank policy, inflation, employment, regulation, energy, geopolitics, corporate events);
- potentially relevant markets;
- editorial priority from 1 to 5;
- exact matched terms;
- current verification status;
- explicit limitations.

## Important distinction

\`editorial_priority\` means how quickly a human editor should review the item. It does **not** estimate the size or direction of a market move. A high-priority headline can be inaccurate, stale, already priced in, or irrelevant to a particular instrument.

## Review sequence

1. Confirm publisher identity and canonical article URL.
2. Compare the item with independent primary sources.
3. Check the original timestamp and whether it is updated or corrected.
4. Separate observed facts, official statements, forecasts, and opinions.
5. Record conflicting evidence.
6. Human reviewer changes verification status; analysis code never verifies an event.
7. Only verified and schema-valid events may enter the Mina-Trading-Lab read-only bridge.

## Known limitations

- English and Arabic keyword rules are supported in the first pass; Arabic dialects, transliteration, context, and domain-specific terms remain incomplete.
- Keyword matching can miss context, negation, sarcasm, and related vocabulary.
- Terms such as "SEC" can appear in unrelated contexts; source and article context must be reviewed.
- Market tags are candidate relevance, not a claim of causation.
- No sentiment, price direction, expected return, or trading recommendation is generated.

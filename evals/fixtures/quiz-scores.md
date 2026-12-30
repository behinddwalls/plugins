# Quiz scores

## Background & Justification

A paper sheet lets the host run a quiz in one room without a screen. Now two
rooms play together. The second room has to wait for someone to carry the sheet.

## Target

The host enters Blue's 7 points for round 4 in the scorebook. The scorebook
owns each score: `round`, `team` and `points`. Both displays read it directly.
See the [round example](#round-example).

```mermaid
flowchart LR
  H[Host] -->|1. Enter points| S[Scorebook]
  S -->|2. Copy| J[Copy job]
  J -->|3. Show score| D[Both displays]
```

Figure 1. The copy job feeds both displays.

## Rehearsal

During rehearsal only, a copy job sends scorebook entries to the old display.
The host compares it with the paper sheet before switching both rooms over.

## Scoring rules

A tie stays a tie. Room order never breaks it.

## Round example

```json
{"round": 4, "team": "Blue", "points": 7, "sheetRow": 12}
```

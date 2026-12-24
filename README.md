# Audiobooks

An app for tracking what you're reading, listening to and want to read next, and
for generating new audiobook chapters in your own custom voice, with proof that
no word was skipped.

It grew out of a working experiment: narrating a full novel (Frank Herbert's
*Dune*, 48 chapters) with a cloned voice on Fish Audio.

## Status

| Phase | Covers | State |
|---|---|---|
| 0. Voice and narration experiment | Voice, text extraction, chapter 1 pilot | Done, full book not rendered yet |
| 1. Design | UI/UX mockups | In progress |
| 2. Technical | Stack, architecture, development | After the design is agreed |

## Where things are

- [docs/narration-workflow.md](docs/narration-workflow.md): how to go from voice samples to a finished chapter, step by step
- [docs/decisions.md](docs/decisions.md): what was decided, why, and what is still open
- [docs/design.md](docs/design.md): the design phase, screens and the rules behind them
- [prototype/](prototype/): the scripts used in the experiment

## What never goes in this repository

This repository is public. Book text, narrated audio, API keys and voice IDs stay
out of it, and `.gitignore` blocks the usual file types. Keys go in `.env`
(copy `.env.example`).

Only clone a voice you own or have permission to use. *Dune* is still under
copyright, so narration of it is for private listening only.

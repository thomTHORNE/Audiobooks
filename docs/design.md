# Design phase

Second round of mockups, 24 December 2026. The first round's screens and flows, redrawn
in the desert art deco look of the project's inspiration board. Not agreed yet.

**Mockups:** https://claude.ai/artifact/FiYy8jMrBJhGn6kGvtzWWo
(private to the project owner until shared from the canvas)

The mockups use sample data. Chapter lengths, word counts and costs for *Dune* are
the real ones from the experiment. Passages shown on screen come from
*Frankenstein*, which is in the public domain.

## What the app has to do

1. Show what you're reading, listening to and want to read next.
2. Always answer "where do I continue from?" at a glance.
3. Make new chapters in your own voice, for any EPUB you own.
4. Prove that no word or sentence was skipped, and make it quick to fix if one was.

## The main idea

**The chapter number is the sign.** The number you're at is the biggest thing on
the screen, like a platform number at a station.

**One chapter strip for everything.** Each chapter is a block, as wide as the
chapter is long. The same strip shows what you've heard, where you are, what's
ready, what's being made and what needs a look. Tracking and making audio are two
views of the same book, not two apps.

## The look

Desert art deco: sand, rust and night, built from three shapes (a circle, an arch and a
straight edge). It comes from 13 pictures on the project's inspiration board. Everything
in the mockups is drawn from scratch. None of the pictures, or other designers' marks in
them, are used.

| Picture | What it became |
|---|---|
| Sun and bowl | First run, the opener for each book part, the app's mark |
| Cut-out letter R | Cover initials for books without a cover |
| Tall "04." | Our own set of numerals, used for every chapter number |
| Four corner pieces | "You are here", the selected cover, the active menu item |
| Mark in dark grain | Opening screen, app icon, desktop menu |
| Gold rays | Studio: one ray per piece of audio, lit once every word in it is checked |
| Wave rings | Player: the ring fills as the chapter plays, and moves while it does |
| Rust gateway | Colors for the light screens, and slate blue for problems |
| Sandstone window | Now: one tall opening with the current chapter in it |
| Amber lamp | Colors for the dark screens |
| Worn strips | Texture in the chapter strip and on covers |
| Orange glow | Top of the book page |
| Glowing sheets | Swiping through covers in Library |

**Color**

| Name | Value | Use |
|---|---|---|
| Sand | `#E9DCC8` | Page |
| Bone | `#F6EEE1` | Fields |
| Ink | `#211A1B` | Text and lines |
| Rust | `#9C4526` | Main step by day, chapters already heard |
| Lamp | `#F0A45A` | Main step by night, where you are |
| Clay | `#B98D65` | Ready to hear |
| Dusk | `#3E5663` | Needs a look |
| Night | `#17130F` | Listening screens |

**Type:** Jost for everything you read. The numerals are drawn as shapes, not a font.

**Grain and glow** go behind numbers and covers. Never behind the words in Read along,
the lists in Studio, or Check the chapters.

## Screens

| Phone | Desktop | When things go wrong |
|---|---|---|
| Now | Books | First run, nothing added |
| Library: to read, current, finished | Book page with the full chapter table | Words missing on import |
| Book page | Check the chapters after import | Fish credit runs out mid-batch |
| Update page | Studio: progress piece by piece | A new voice on a half-made book |
| Add a book | Voices: compare two versions | |
| Opening screen | Settings | |
| Start of a book part | | |
| Player | | |
| Read along, day and night | | |
| Make chapters | | |
| Studio | | |
| Fix a passage | | |

The phone is for tracking, listening and quick fixes. Checking an import and
comparing voices are laid out for a bigger screen.

## How "never skip a word" shows up

| Step | What the app does | What you see |
|---|---|---|
| Import | Compares every word in the EPUB with the chapters | "0 words lost", and a list of everything that was changed |
| Mismatch | Blocks making audio until it's settled | The exact place, and where the text could go |
| Lock | Freezes the text | "Lock the text" |
| Making | Tracks every piece separately | One block and one ray per piece, solid and lit once it's checked |
| Audio check | Compares what was spoken with the text | "1,874 of 1,874 words spoken" |
| Failure | Tries again, then asks | The missing words marked in place, with one button to make that passage again |

A chapter is only "Ready" once its audio has passed.

## Rules the screens follow

- One lit thing per screen: rust by day or amber by night marks the main step.
- Where you are is always held by four corners, so it doesn't depend on color.
- Slate blue is only for something that needs you. Red would disappear next to rust.
- Texture shows how finished a chapter is: bare, speckled, then clean once it has passed.
- Every button that spends money says how much.
- Making audio stops at a monthly limit you set.
- Nothing already made is lost when a run stops.
- A book keeps the voice it started with unless you change it.
- Chapters are always numbered, even when the book has no numbers. When a book has
  its own (*Frankenstein* has letters, then chapters), the book's name comes first
  and the position second: "Chapter 5, part 9 of 28".

## Assumptions to confirm

1. One person uses it. No sharing, no accounts for others.
2. It works on both phone and desktop.
3. Paper and e-books are tracked by hand. The app is not an e-book reader.
4. Chapters are "Ready" when the checks pass, without a separate approval by ear.
5. The working name is "Audiobooks", and the mark is a first sketch.

## Carried into the technical phase

- Confirm that speech-to-text is accurate enough to judge missing words, especially
  invented names. The whole audio check depends on it, and it is untested.
- Follow the spoken sentence in Read along. Fish documents word timings; not tried.
- Read any EPUB, not one.
- Show spending from our own count or from Fish's balance.
- Close the gaps listed in [narration-workflow.md](narration-workflow.md#known-gaps-in-the-scripts).

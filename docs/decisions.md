# Decisions

## Settled

**1. Narrate with Fish Audio.** *(21 December 2026)*
The voice sounded right and handled the names in *Dune* without help, at the
lowest cost of the services that were close to ElevenLabs in quality.

| For all of *Dune* | Rate per 1M | One pass |
|---|---|---|
| Fish `s3-pro` | $15 (bytes) | about $17 |
| ElevenLabs v4 Turbo | $40 (characters) | about $44 |
| ElevenLabs v4 / Multilingual v2 | $80 (characters) | about $88 |

"For now" was part of the decision, so the app should not assume Fish forever.

**2. Pay as you go, not a subscription.**
Fish's subscription credits don't pay for API use, and a book is a one-off cost.

**3. Tune the voice in the Fish dashboard.**
The app does not train voices. It takes a voice ID, and each new version of the
voice is a new ID.

**4. Never skip a word or a sentence.**
Completeness is checked by code at every step, and a failed check stops the run.

**5. Number every chapter.**
It must always be clear where to continue from.

**6. Work on `main`.** *(24 December 2026)*

**7. Design first, then technical.**
Mockups cover the whole experience before a stack is chosen.

**8. The look comes from the inspiration board.** *(24 December 2026)*
Desert art deco, warm and grainy, in place of the first round's cool, flat look.
Details are in [design.md](design.md#the-look).

**9. Mobile only, for the Samsung Galaxy Z Fold8.** *(24 December 2026)*
No desktop app. The app is used on both of the phone's screens, so it is an Android app
with a folded and an open layout. The regular Fold8, not the Ultra, whose cover screen
is much narrower.

## Proposed, not yet confirmed

- Zero-padded file names that carry the total, such as `Dune_Ch07_of_48.mp3`.
- Record the voice ID, model and text hash with every chunk.
- Audition each new voice ID on a fixed set of passages before spending on a book.
- Render about 5 chapters at a time, and check them before going on.
- Lock one voice per book. Changing it part-way is audible.

## Open

| Question | Options | Suggestion |
|---|---|---|
| Model for the full *Dune* run | `s3-pro` at about $17, or `s3-pro-free` under fair-use limits that Fish doesn't state | `s3-pro` |
| Bitrate | 192 kbps (about 1.7 GB for *Dune*) or 128 kbps (about 1.1 GB) | 128 kbps |
| Delivery | MP3 per chapter, one M4B with chapter markers, or both | Both |
| *Dune* appendices | Leave out, or add about 1.5 hours | No strong view |

## Considered and set aside

| Option | Why not |
|---|---|
| ElevenLabs Creator, $22 a month | Several months of quota for one book. Its own pages disagree on the monthly allowance (121k credits or 275k characters), which was never resolved |
| ElevenLabs Free | 10k credits a month and no voice cloning |
| Coqui XTTS-v2 | Weights are licensed for non-commercial use only |
| Tortoise TTS | Slow and dated |
| Gecko | An annotation tool, not text-to-speech |
| Newer open models (Qwen3-TTS, VoxCPM2) | Possible later, but need a rented GPU and more upkeep |

One advantage ElevenLabs does have: a professional voice clone can be created
through its API. On Fish that is web-only.

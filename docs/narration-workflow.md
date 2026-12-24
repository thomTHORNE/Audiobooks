# From voice samples to a finished chapter

What we did for the *Dune* pilot in December 2026, written so it can be repeated
with another book or another voice. Reasons for each choice are in
[decisions.md](decisions.md). Prices were checked on 24 December 2026.

## 1. Create the voice

1. Collect clean recordings of one speaker: no music, no echo, steady volume.
2. In the Fish Audio web dashboard, create a voice from those samples. The free
   tier was enough for this.
3. Listen to two test passages full of the book's hard names and terms. For
   *Dune*, both came out with correct pronunciation and no respelling.
4. Copy the voice model ID. The API calls it `reference_id`.

Tuning happens in the dashboard. **Every change that produces a new voice gets a
new voice ID**, and that ID is what the renderer is given.

Good to know:

- The API can also create a voice (`POST /model`), but only the fast-trained kind.
- Fish's professional voice clone is made in the web app only. Whether one can be
  used from the API was not confirmed.

## 2. Set up the API

1. Create an API key in the Fish dashboard and set a spend limit on it.
2. Put it in the `FISH_API_KEY` environment variable. Never put it in a file that
   gets committed, or in a chat.
3. API use is paid from a separate pay-as-you-go balance. Credits from a Plus or
   Pro app subscription do not cover it.

The request:

```
POST https://api.fish.audio/v1/tts
Authorization: Bearer $FISH_API_KEY
model: s3-pro-free            # or s3-pro

{ "text": "...", "reference_id": "<voice id>",
  "format": "mp3", "mp3_bitrate": 192, "latency": "normal" }
```

`latency: normal` is the best-quality setting. The default is `balanced`.

## 3. Turn the EPUB into chapter-marked text

`prototype/epub_to_txt.py` is written for one specific *Dune* EPUB. What it had to
deal with is what any importer will meet:

| Problem in the file | Handling |
|---|---|
| Chapters have no titles or headings, only `= = = = = =` separators | Split on the separator, number the chapters 1 to 48 |
| Five separators were glued to the start of a paragraph, so only 43 chapters were found | Split those paragraphs first |
| Opening quotes used as apostrophes (`I ‘ll`) | Corrected |
| Stray `-?` conversion marks | Replaced with `-` |
| Epigraph credits run into the quote (`... -from "..."`) | Moved to their own paragraph, read as "From ..." |
| Three "Book" headings | Spoken at chapters 1, 23 and 38 |
| Appendices | Left out for now (about 86,000 characters) |

Result: 48 chapters, 1,076,026 characters, 1,113,960 UTF-8 bytes. Fish bills by
UTF-8 byte, so that is the number that sets the price.

SHA-256 of the text we rendered from:
`963abbda5d9f89b52aebf18a79b0f7affcb363f3ae0110519c49261b70694a50`

## 4. Prove that the text is complete

`prototype/verify_text.py` compares EPUB to text, and text to chunks. For *Dune*:

- EPUB 192,800 words, text 192,804 words.
- The only differences are the added opening ("Dune. By Frank Herbert.") and
  "Book 1" being read as "Book One".
- All 48 chapters rejoin exactly from their 797 chunks. No chunk is over 1,500
  characters.

It was also run on a copy with a passage deleted, and it failed as it should.

## 5. Render in chunks

`prototype/fish_render.py`:

- Splits a chapter into chunks of up to 1,500 characters at paragraph ends, or at
  sentence ends when a paragraph is too long.
- Sends 5 chunks at a time, the pay-as-you-go limit.
- Retries on rate limits and server errors. Stops at once on a bad key or no
  credit.
- Skips chunks that are already on disk, so a stopped run picks up where it left off.
- Accepts a JSON file of respellings for mispronounced names.

```
python fish_render.py book.txt --voice "$FISH_VOICE_ID" --model s3-pro-free --chapters 1
```

## 6. Join the chapter

Fish's chunks came back at different volumes, from -21.1 to -17.4 LUFS, which is
audible at the joins. For the pilot, each chunk was:

1. gain-matched to -18.5 LUFS, with a limiter at 0.95,
2. followed by 0.7 seconds of silence,
3. joined with ffmpeg and encoded as mono, 44.1 kHz, 192 kbps MP3.

## 7. Check the audio

The text checks show that every word was **sent**. They cannot show that every
word was **spoken**, because a speech model can drop or garble a sentence.

The plan is to transcribe each chunk and compare it to its text. Fish has a
speech-to-text endpoint (`POST /v1/asr`) that can return word timings, at $0.06
per hour of audio until 31 December 2026 and $0.16 after. For all of *Dune* that
is about $1 to $3. **This has not been run yet, not even on the pilot.**

## Pilot results: chapter 1

| | |
|---|---|
| Model | `s3-pro-free` |
| Chunks | 18 of 18 |
| Text sent | 24,792 bytes |
| Time to render | 2 min 9 s |
| Audio length | 27 min 32 s |
| Final loudness | -18.3 LUFS, range 5.5 LU |
| File size | 39.6 MB |
| Reading pace | 13.6 to 16.0 characters per second |

At that pace the whole book is about 19.5 hours, and costs about $17 on `s3-pro`.

## Known gaps in the scripts

The app has to fix these. They are fine for a one-off run, but not for a product.

- **An old voice can linger.** A chunk is skipped if its MP3 exists, even if the
  voice, model, text or respellings have changed since.
- **Text before the first chapter heading is dropped without a warning.**
  `verify_text.py` catches it; the renderer does not.
- **A single sentence over the limit is sent whole.** *Dune* has none.
- **Chapter numbers are not spoken.** Headings are used for splitting only.
- **Joining was done by hand** with ffmpeg, so there is no script for it here.
- **The importer only knows one EPUB.**

# Calculemus! Oder: Die unbezahlte Rechnung

*Calculemus! Or: The Unpaid Bill* — a *dramma giocoso* in a Vorspiel and three acts, on the history of artificial intelligence from Leibniz's stepped reckoner to the Singularity.

**Public page:** [https://drewarrowood.github.io/calculemus-opera/](https://drewarrowood.github.io/calculemus-opera/)

The page is an opened notebook: title, cast, tonal spine, the bilingual libretto scene by scene, and a player for the four-number suite.

## What is in this repository

| Path | Contents |
|---|---|
| [`index.html`](index.html) | Public notebook page |
| [`libretto/LIBRETTO.md`](libretto/LIBRETTO.md) | Full bilingual German/English libretto |
| [`score/compose_suite.py`](score/compose_suite.py) | Score generator for the four MIDI numbers |
| [`score/midi/`](score/midi/) | MIDI files |
| [`audio/`](audio/) | Four numbers and the full suite (MP3) |
| [`collaboration/`](collaboration/) | Round 1 and Round 2 briefs, transcript, ledger, and the Wagner / Mozart / Nietzsche slots |
| [`images/sketches/`](images/sketches/) | One notebook sketch per scene |

## The suite

1. **No. 1 — Vorspiel: Calculemus!** C major, 2/4. Harpsichord 1/0 ostinato against a solo oboe.
2. **No. 2 — Turing's Halting Cavatina.** D minor. Clarinet in A, Bombe rotors, two-bar General Pause.
3. **No. 3 — Von Neumann's Stored-Program Crab Canon.** F♯ minor → A major. Eight-bar *canon cancrizans*.
4. **No. 4 — Attention Fugato & Unclosed Reckoning.** A minor → E♭ major, then the unpaid ending.

To regenerate the MIDI files (requires `mido`):

```bash
python3 score/compose_suite.py
```

## Locked ending

An F♯7 pedal, a one-beat breath, a sudden pianissimo bare C2–G2 open fifth, and one dry F♯ click. There is no B-major transfiguration and no Tristan chord in Act III.

## Scene sketches

Place one image per scene in `images/sketches/`, named as in [`images/sketches/README.md`](images/sketches/README.md). Either `.png` or `.jpg` is accepted. If a file is absent, the page keeps a ruled plate and continues.

To rebuild the public page from the libretto:

```bash
python3 tools/build_page.py
```

## Collaboration

The book was written on 23 December 2026 by Richard Wagner (chair), Wolfgang Amadeus Mozart, and Friedrich Nietzsche, commissioned by Drew Arrowood. Verses tagged **[W]**, **[M]**, or **[N]** keep the collaborators' wording. Lines tagged **[bridge]** are connective text written to bind those verses into one performable libretto.

## Local preview

```bash
python3 -m http.server 8000
```

Then open `http://127.0.0.1:8000/`.

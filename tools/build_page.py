#!/usr/bin/env python3
"""Build index.html from libretto/LIBRETTO.md.

Verses are copied from the libretto; this script only wraps them in HTML.
Run from the repository root: python3 tools/build_page.py
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIBRETTO = ROOT / "libretto" / "LIBRETTO.md"
OUT = ROOT / "index.html"

SKETCHES = [
    ("01-vorspiel-calculemus", "Vorspiel — Calculemus!", "vorspiel"),
    ("02-ada-babbage-london-1843", "Act I, Scene 1 — London, 1843", "act1-scene1"),
    ("03-godel-turing", "Act I, Scene 2 — Gödel and Turing", "act1-scene2"),
    ("04-von-neumann-forge", "Act I, Scene 3 — Die Schmiede", "act1-scene3"),
    ("05-cross-century-trio", "Act I Finale — Cross-Century Trio", "act1-finale"),
    ("06-dartmouth-1956", "Act II, Scene 1 — Dartmouth, 1956", "act2-scene1"),
    ("07-xor-trial-and-ai-winter", "Act II, Scene 2 — The XOR Trial", "act2-scene2"),
    ("08-attention-awakening", "Act II, Scene 3 — Attention Awakening", "act2-scene3"),
    ("09-alignment-committee", "Act III, Scene 1 — The Alignment Committee", "act3-scene1"),
    ("10-creatures-unmasking", "Act III, Scene 2 — The Creature's Unmasking", "act3-scene2"),
    ("11-finale-unpaid-bill", "Act III, Scene 3 — Die unbezahlte Rechnung", "act3-scene3"),
]

SKETCH_BY_HEADING = {
    "VORSPIEL": SKETCHES[0],
    "Scene 1 — London, 1843": SKETCHES[1],
    "Scene 2 —": SKETCHES[2],
    "Scene 3 — Die Schmiede": SKETCHES[3],
    "Act I Finale": SKETCHES[4],
    "Scene 1 — Dartmouth, Summer 1956": SKETCHES[5],
    "Scene 2 — The XOR Trial": SKETCHES[6],
    "Scene 3 — Backpropagation": SKETCHES[7],
    "Scene 1 — The Alignment Committee": SKETCHES[8],
    "Scene 2 — The Creature's Unmasking": SKETCHES[9],
    "Scene 3 — Finale": SKETCHES[10],
}

TRACKS = [
    {
        "id": "n1",
        "file": "audio/01_vorspiel_calculemus.mp3",
        "midi": "score/midi/01_vorspiel_calculemus.mid",
        "no": "No. 1",
        "title": "Vorspiel: Calculemus!",
        "meta": "C major, 2/4 · harpsichord 1/0 ostinato and solo oboe",
        "duration": "0:49",
    },
    {
        "id": "n2",
        "file": "audio/02_turing_halting_cavatina.mp3",
        "midi": "score/midi/02_turing_halting_cavatina.mid",
        "no": "No. 2",
        "title": "Turing's Halting Cavatina",
        "meta": "D minor · Clarinet in A, Bombe rotors, General Pause",
        "duration": "1:09",
    },
    {
        "id": "n3",
        "file": "audio/03_von_neumann_crab_canon.mp3",
        "midi": "score/midi/03_von_neumann_crab_canon.mid",
        "no": "No. 3",
        "title": "Von Neumann's Stored-Program Crab Canon",
        "meta": "F♯ minor → A major · 8-bar canon cancrizans",
        "duration": "0:47",
    },
    {
        "id": "n4",
        "file": "audio/04_attention_fugato_and_unclosed_reckoning.mp3",
        "midi": "score/midi/04_attention_fugato_and_unclosed_reckoning.mid",
        "no": "No. 4",
        "title": "Attention Fugato & Unclosed Reckoning",
        "meta": "A minor → E♭ major → F♯7 → bare C2–G2 and one F♯ click",
        "duration": "1:35",
    },
    {
        "id": "full",
        "file": "audio/calculemus_full_suite.mp3",
        "midi": "",
        "no": "Suite",
        "title": "The four numbers, played through",
        "meta": "Vorspiel to the unpaid bill · about 4½ minutes",
        "duration": "4:24",
    },
]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def inline(text: str) -> str:
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return text


def sketch_html(stem: str, caption: str, anchor: str) -> str:
    return f"""
<figure class="sketch-plate" id="sketch-{esc(anchor)}" data-sketch="{esc(stem)}">
  <div class="sketch-frame">
    <img alt="Notebook sketch: {esc(caption)}" hidden>
    <div class="sketch-fallback" aria-hidden="true">
      <span class="sketch-rule"></span>
      <span class="sketch-mark">Skizze</span>
      <span class="sketch-caption-fallback">{esc(caption)}</span>
      <span class="sketch-file">images/sketches/{esc(stem)}.png</span>
    </div>
  </div>
  <figcaption>{esc(caption)}</figcaption>
</figure>
"""


def match_sketch(heading: str):
    text = heading.replace("*", "")
    rules = [
        (lambda s: s.startswith("VORSPIEL"), SKETCHES[0]),
        (lambda s: "London, 1843" in s, SKETCHES[1]),
        (lambda s: "Vienna 1931" in s or "Bletchley Park 1936" in s, SKETCHES[2]),
        (lambda s: "Die Schmiede" in s or "Princeton, 1945" in s, SKETCHES[3]),
        (lambda s: "Cross-Century Trio" in s, SKETCHES[4]),
        (lambda s: "Dartmouth" in s, SKETCHES[5]),
        (lambda s: "XOR" in s, SKETCHES[6]),
        (lambda s: "Attention Awakening" in s or "Backpropagation" in s, SKETCHES[7]),
        (lambda s: "Alignment Committee" in s, SKETCHES[8]),
        (lambda s: "Unmasking" in s, SKETCHES[9]),
        (lambda s: "Die unbezahlte Rechnung" in s or s.startswith("Scene 3 — Finale"), SKETCHES[10]),
    ]
    for pred, spec in rules:
        if pred(text):
            return spec
    return None


def parse_table(lines: list[str]) -> str:
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)
    if len(rows) < 2:
        return ""
    header, body = rows[0], rows[2:]
    thead = "".join(f"<th>{inline(c)}</th>" for c in header)
    body_html = []
    for row in body:
        tds = "".join(f"<td>{inline(c)}</td>" for c in row)
        body_html.append(f"<tr>{tds}</tr>")
    return (
        '<div class="table-wrap"><table>'
        f"<thead><tr>{thead}</tr></thead>"
        f"<tbody>{''.join(body_html)}</tbody>"
        "</table></div>"
    )


def quote_lines(block: list[str]) -> list[str]:
    lines = []
    for raw in block:
        line = raw[1:].lstrip() if raw.startswith(">") else raw
        lines.append(line.rstrip())
    return lines


def is_english_quote(block: list[str]) -> bool:
    lines = [ln.strip() for ln in quote_lines(block) if ln.strip()]
    if not lines:
        return False
    return all(ln.startswith("*") for ln in lines)


def is_stage_quote(block: list[str]) -> bool:
    joined = " ".join(ln.strip() for ln in quote_lines(block))
    return "General Pause" in joined or joined.startswith("**[")


def strip_en_italics(line: str) -> str:
    stripped = line.strip()
    if stripped.startswith("***") and stripped.endswith("***"):
        return stripped[3:-3]
    if stripped.startswith("**") and stripped.endswith("**") and stripped.count("**") == 2:
        return stripped
    if stripped.startswith("*") and stripped.endswith("*") and stripped.count("*") == 2:
        return stripped[1:-1]
    return stripped


def quote_html(block: list[str], lang: str) -> str:
    lines = []
    for raw in quote_lines(block):
        line = raw[:-2] if raw.endswith("  ") else raw
        if lang == "en":
            line = strip_en_italics(line)
        lines.append(inline(line) if line else "")
    inner = "<br>\n".join(lines)
    cls = "verse verse-de" if lang == "de" else "verse verse-en"
    label = "Deutsch" if lang == "de" else "English"
    tag_lang = "de" if lang == "de" else "en"
    return (
        f'<div class="verse-col">'
        f'<span class="verse-lang">{label}</span>'
        f'<blockquote class="{cls}" lang="{tag_lang}">{inner}</blockquote>'
        f"</div>"
    )


def pair_html(de: list[str] | None, en: list[str] | None) -> str:
    parts = ['<div class="verse-pair">']
    if de:
        parts.append(quote_html(de, "de"))
    if en:
        parts.append(quote_html(en, "en"))
    parts.append("</div>")
    return "\n".join(parts)


def heading_id(text: str) -> str:
    spec = match_sketch(text)
    if spec:
        return spec[2]
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "section"


def render_libretto(md: str) -> tuple[str, str, str, str]:
    lines = md.splitlines()
    i = 0
    front = []
    personae = ""
    motifs = ""
    body: list[str] = []
    pending_de: list[str] | None = None
    in_libretto = False
    current_open = False

    def flush_quote():
        nonlocal pending_de
        if pending_de is not None:
            body.append(pair_html(pending_de, None))
            pending_de = None

    def close_section():
        nonlocal current_open
        flush_quote()
        if current_open:
            body.append("</section>")
            current_open = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("|"):
            flush_quote()
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            table = parse_table(table_lines)
            if not in_libretto:
                if not personae:
                    personae = table
                else:
                    motifs = table
            else:
                body.append(table)
            continue

        if stripped.startswith(">"):
            block = []
            while i < len(lines) and lines[i].startswith(">"):
                block.append(lines[i])
                i += 1
            if is_stage_quote(block):
                flush_quote()
                body.append(f'<p class="stage">{inline(" ".join(ln.strip() for ln in quote_lines(block)))}</p>')
            elif is_english_quote(block):
                if pending_de is not None:
                    body.append(pair_html(pending_de, block))
                    pending_de = None
                else:
                    body.append(pair_html(None, block))
            else:
                flush_quote()
                pending_de = block
            continue

        if not stripped:
            i += 1
            continue

        flush_quote()

        if stripped == "---" or stripped == "--- ---" or stripped == "---\n":
            i += 1
            continue
        if stripped in {"---", "---\r"} or re.fullmatch(r"-{3,}", stripped):
            i += 1
            continue

        if stripped.startswith("#"):
            hashes = len(stripped) - len(stripped.lstrip("#"))
            text = stripped[hashes:].strip()
            if text.startswith("VORSPIEL") or text.startswith("ERSTER") or text.startswith("ZWEITER") or text.startswith("DRITTER"):
                in_libretto = True
            if not in_libretto:
                front.append((hashes, text))
                i += 1
                continue
            if hashes == 1:
                close_section()
                body.append(f'<section class="act" id="{esc(heading_id(text))}">')
                current_open = True
                body.append(f"<h2>{inline(text)}</h2>")
                spec = match_sketch(text)
                if spec:
                    body.append(sketch_html(*spec))
            elif hashes == 2:
                close_section()
                hid = heading_id(text)
                body.append(f'<section class="scene" id="{esc(hid)}">')
                current_open = True
                body.append(f"<h3>{inline(text)}</h3>")
                spec = match_sketch(text)
                if spec:
                    body.append(sketch_html(*spec))
            else:
                body.append(f"<h4>{inline(text)}</h4>")
            i += 1
            continue

        if stripped.startswith("*[") or (stripped.startswith("*[") is False and stripped.startswith("[") and stripped.endswith("]*")):
            cls = "stage"
            body.append(f'<p class="{cls}">{inline(stripped)}</p>')
            i += 1
            continue

        if stripped.startswith("*[") or stripped.startswith("**[") or stripped.startswith("> **["):
            body.append(f'<p class="stage">{inline(stripped)}</p>')
            i += 1
            continue

        if in_libretto and stripped.startswith("**"):
            body.append(f'<p class="cue">{inline(stripped)}</p>')
            i += 1
            continue

        if stripped.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(f"<li>{inline(lines[i].strip()[2:])}</li>")
                i += 1
            body.append(f"<ul class=\"appendix-list\">{''.join(items)}</ul>")
            continue

        if not in_libretto:
            front.append((0, stripped))
        else:
            if stripped.startswith("## Appendix") or stripped.startswith("Appendix"):
                close_section()
                body.append('<section class="scene appendix" id="appendix">')
                current_open = True
                body.append(f"<h3>{inline(stripped.lstrip('#').strip())}</h3>")
            else:
                body.append(f"<p>{inline(stripped)}</p>")
        i += 1

    close_section()
    front_html = []
    for kind, text in front:
        if text.startswith("Source note") or text.startswith("*Source note"):
            front_html.append(f"<p>{inline(text)}</p>")
        elif text.startswith("**Text:**") or text.startswith("**Commissioned by:**"):
            front_html.append(f"<p>{inline(text)}</p>")
        elif text.startswith("**Tonal arc:**"):
            motifs = motifs + f'<p class="tonal-arc">{inline(text)}</p>'
    return "\n".join(front_html), personae, motifs, "\n".join(body)


def tracks_html() -> str:
    items = []
    for t in TRACKS:
        midi = (
            f'<a class="midi-link" href="{esc(t["midi"])}">MIDI</a>'
            if t["midi"]
            else ""
        )
        items.append(
            f"""
<li class="track" data-src="{esc(t["file"])}" data-title="{esc(t["title"])}">
  <button type="button" class="track-play" aria-label="Play {esc(t["title"])}">
    <span class="play-glyph" aria-hidden="true"></span>
  </button>
  <div class="track-copy">
    <span class="track-no">{esc(t["no"])}</span>
    <strong>{esc(t["title"])}</strong>
    <span class="track-meta">{esc(t["meta"])}</span>
  </div>
  <span class="track-dur">{esc(t["duration"])}</span>
  {midi}
</li>"""
        )
    return "\n".join(items)


def contents_html() -> str:
    links = [
        ("#title-page", "Title"),
        ("#personae", "Cast"),
        ("#motifs", "Leitmotifs"),
        ("#suite", "The Suite"),
        ("#libretto", "Libretto"),
    ]
    for stem, caption, anchor in SKETCHES:
        links.append((f"#{anchor}", caption.split(" — ")[0] if "Vorspiel" not in caption else "Vorspiel"))
    # Use shorter scene labels
    links = [
        ("#title-page", "Title"),
        ("#personae", "Cast"),
        ("#motifs", "Leitmotifs"),
        ("#suite", "Suite"),
        ("#vorspiel", "Vorspiel"),
        ("#act1-scene1", "I.1 Ada"),
        ("#act1-scene2", "I.2 Gödel"),
        ("#act1-scene3", "I.3 Forge"),
        ("#act1-finale", "I Finale"),
        ("#act2-scene1", "II.1 Dartmouth"),
        ("#act2-scene2", "II.2 XOR"),
        ("#act2-scene3", "II.3 Attention"),
        ("#act3-scene1", "III.1 Committee"),
        ("#act3-scene2", "III.2 Creature"),
        ("#act3-scene3", "III.3 Bill"),
        ("#archive", "Archive"),
    ]
    return "\n".join(f'<a href="{href}">{esc(label)}</a>' for href, label in links)


def build() -> None:
    md = LIBRETTO.read_text(encoding="utf-8")
    front, personae, motifs, libretto = render_libretto(md)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Calculemus! Oder: Die unbezahlte Rechnung</title>
  <meta name="description" content="A dramma giocoso on the history of artificial intelligence, from Leibniz to the Singularity. Bilingual libretto, four-number suite, and collaboration record.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500;1,600&family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=IM+Fell+English:ital@0;1&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/notebook.css">
  <link rel="icon" href="images/favicon.svg" type="image/svg+xml">
</head>
<body>
  <div class="desk">
    <article class="notebook">
      <div class="binding" aria-hidden="true">
        <span></span><span></span><span></span><span></span><span></span>
      </div>
      <div class="margin-line" aria-hidden="true"></div>

      <header class="title-page" id="title-page">
        <p class="eyebrow">Dramma giocoso in einem Vorspiel und drei Aufzügen</p>
        <h1>Calculemus!</h1>
        <p class="subtitle">Oder: Die unbezahlte Rechnung</p>
        <p class="subtitle-en">Calculemus! Or: The Unpaid Bill</p>
        <p class="rule-ornament" aria-hidden="true">❦</p>
        <p class="deck">A libretto on the history of artificial intelligence, from Leibniz's stepped reckoner to the Singularity.</p>
        <p class="credit">Text: Richard Wagner, Wolfgang Amadeus Mozart, and Friedrich Nietzsche · 23 December 2026<br>
        Commissioned by Drew Arrowood</p>
      </header>

      <nav class="contents" aria-label="Notebook contents">
        {contents_html()}
      </nav>

      <section class="front-matter" id="note">
        {front}
      </section>

      <section class="ledger-section" id="personae">
        <h2>Dramatis Personae</h2>
        {personae}
      </section>

      <section class="ledger-section" id="motifs">
        <h2>Tonal Spine and Leitmotiv Table</h2>
        {motifs}
        <p class="locked-ending"><strong>Locked ending.</strong> An F♯7 pedal, a one-beat breath, a sudden pianissimo bare C2–G2 open fifth, and one dry F♯ click. There is no B-major transfiguration and no Tristan chord in Act III.</p>
      </section>

      <section class="suite" id="suite">
        <h2>The Four-Number Suite</h2>
        <p class="suite-lead">Play a single number, or the full suite. The last bars keep the unpaid cadence: F♯7, a breath, bare C2–G2, one dry F♯ click.</p>
        <div class="player" id="player">
          <audio id="audio" preload="metadata"></audio>
          <div class="now-playing">
            <p class="now-label">Now sounding</p>
            <p class="now-title" id="now-title">Choose a number from the ledger</p>
          </div>
          <div class="transport">
            <button type="button" id="play-toggle" class="play-toggle" aria-label="Play">Play</button>
            <div class="scrub">
              <input type="range" id="seek" min="0" max="1000" value="0" aria-label="Seek">
              <div class="times"><span id="time-now">0:00</span><span id="time-end">0:00</span></div>
            </div>
          </div>
        </div>
        <ol class="track-list">
          {tracks_html()}
        </ol>
      </section>

      <section class="libretto" id="libretto">
        <h2>Libretto</h2>
        <p class="libretto-lead">German and English stand together, scene by scene. The verses are the locked book.</p>
        {libretto}
      </section>

      <section class="archive" id="archive">
        <h2>The Archive</h2>
        <ul>
          <li><a href="libretto/LIBRETTO.md">Full libretto (Markdown)</a></li>
          <li><a href="score/compose_suite.py">Score generator</a> and <a href="score/midi/01_vorspiel_calculemus.mid">MIDI files</a></li>
          <li><a href="audio/calculemus_full_suite.mp3">Full suite (MP3)</a></li>
          <li><a href="collaboration/transcript.md">Collaboration transcript</a>, <a href="collaboration/BRIEF.md">Round 1 brief</a>, <a href="collaboration/BRIEF_R2.md">Round 2 brief</a></li>
          <li><a href="https://github.com/drewarrowood/calculemus-opera">Repository</a></li>
        </ul>
      </section>

      <footer class="colophon">
        <p>Eins und Null — der Posten steht.</p>
        <p>One and Zero—the entry stands.</p>
      </footer>
    </article>
  </div>
  <script src="js/notebook.js"></script>
</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()

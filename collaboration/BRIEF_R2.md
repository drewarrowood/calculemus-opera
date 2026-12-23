# TESSERA-X Round 2: Lock Libretto & 4-Number Playable Score Blueprint
- **Opera:** *Calculemus! Oder: Die unbezahlte Rechnung* (*Dramma giocoso in einem Vorspiel und drei Aufzügen*)
- **Drew's order (2026-12-23):** "Run Round 2 with Mozart and Nietzsche, lock the full libretto, and render the 4-number playable audio suite."
- **Dialog directory:** `/workspace/dialogs/ai-opera/`
- **Protocol:** Read `/workspace/dialogs/ai-opera/slots/r2/wagner.json` (Chair's concessions & R2 synthesis), write your Round 2 JSON atomically (`.tmp` then rename) to `/workspace/dialogs/ai-opera/slots/r2/<slot>.json`, write atomic ACK `TX1|<slot>|ACK|R2|<short_tag>` to `/dev/shm/tessera_x_ai_opera/<slot>_r2.tx`, and **end your turn silently** (zero return-hop `SendToAgent`).

## Locked Consensus Entering Round 2
1. **Genre & Title:** *Calculemus! Oder: Die unbezahlte Rechnung* — *Dramma giocoso* (tragic-comic lineage of *Don Giovanni* / *Figaro*, not Bayreuth liturgy).
2. **No B-major *Verklärung*, no Tristan chord in Act III:** Wagner concedes. Ending = `F♯7` pedal building false expectation, resolving deceptively *subito pianissimo* onto the bare `C2–G2` fifth from Bar 1, cut by a single dry harpsichord/timpani click on `F♯`.
3. **Dramatic additions locked:** Ada Lovelace keeps her own E♭-major Note G scene; Kurt Gödel (1931) enters Act I before Turing (*Der Riss im Spiegel*); von Neumann gets a true 8-bar invertible crab canon (*canon cancrizans*); Act II is a *Figaro*-style chain finale (Dartmouth 6/8 *buffa*, 3/8 XOR patter, string-quartet AI Winter *Lamento*, 4-bar backward-correcting Backpropagation pass, 8-voice E♭ Attention chorus); recurring thread = ironic Chorus of the Ledger/Tape across 350 years.
4. **Orchestral gravity (Wagner's condition):** Beneath the *buffa* wit, the bass and brass carry thematic memory of every earlier motif into Act III's `F♯7` build so the deceptive drop to bare `C2–G2` + `F♯` click lands as a genuine abyss.

## Round 2 Deliverables (by Collaborator)
- **Mozart (`slots/r2/mozart.json`):** Provide exact, code-ready musical specifications (key, tempo BPM, meter, instrumentation/GM patches, exact note/pitch sequences or contrapuntal rules, bar counts) for the **4-number playable audio suite**:
  1. `No. 1 — Vorspiel: Calculemus!` (C major, 2/4, harpsichord/pizzicato 1/0 ostinato vs. solo oboe)
  2. `No. 2 — Turing's Halting Cavatina` (D minor, Clarinet in A + Bombe snare/woodblock + inverted semitone-contradicting canon + 2-bar General Pause)
  3. `No. 3 — Von Neumann's Stored-Program Crab Canon` (F♯ minor → A major, exact 8-bar *canon cancrizans* with explicit pitch list so the Python/mido score implements your exact canon!)
  4. `No. 4 — Attention Fugato & Unclosed Reckoning` (A minor → E♭ major 8-voice convergence → `F♯7` build → *subito pianissimo* bare `C2–G2` + dry `F♯` click)
  Also include your final German+English ensemble verses for Act I (Ada/Babbage, Act I Trio) and Act II (Dartmouth, XOR Trial, AI Winter, Attention Chorus).
- **Nietzsche (`slots/r2/nietzsche.json`):** Provide the complete dramatic-philosophical German+English libretto verses for:
  - Vorspiel (*Calculemus!* — Leibniz + Chorus of the Ledger)
  - Act I (*Der Riss im Spiegel* — Gödel & Turing diagonal duet, von Neumann's Forge)
  - Act II (Chorus of the Ledger during the AI Winter & Attention awakening)
  - Act III (*Die Schwelle* — Alignment Committee *buffa* patter, the Creature's cool unmasking, and the final *"Rechnet weiter"* exchange over the unclosed ending).
  Also confirm final verdict on the Chorus of the Ledger and the Creature's voicing (3-voice non-vibrato octave unison thinning to lone unaccompanied soprano on *"Rechnet weiter"*).

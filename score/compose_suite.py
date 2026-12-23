#!/usr/bin/env python3
"""Calculemus! Oder: Die unbezahlte Rechnung — 4-number playable suite.
Scores follow Mozart's Round 2 blueprints (collaboration/slots/r2/mozart.json) + Wagner's orchestral weight in No. 4.
Run from the repository root: python3 score/compose_suite.py
(writes score/midi/*.mid and prints verification results)
"""
import json, os, random
import mido

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
MIDI = os.path.join(BASE, "midi")
os.makedirs(MIDI, exist_ok=True)
TPQ = 480
random.seed(1849)

MZ = json.load(open(os.path.join(ROOT, "collaboration/slots/r2/mozart.json")))["playable_audio_suite_blueprints"]

NAMES = {"C":0,"C#":1,"Db":1,"D":2,"D#":3,"Eb":3,"E":4,"F":5,"F#":6,"Gb":6,"G":7,"G#":8,"Ab":8,"A":9,"A#":10,"Bb":10,"B":11}
def n(p):
    if isinstance(p, int): return p
    i = 2 if p[1] in "#b" else 1
    return 12 * (int(p[i:]) + 1) + NAMES[p[:i]]

class Track:
    def __init__(self, name, ch, prog=None):
        self.name, self.ch, self.prog = name, ch, prog
        self.ev = []  # (tick, order, msg)
    def add(self, beat, msg, order=1):
        self.ev.append((int(round(beat * TPQ)), order, msg))
    def note(self, start, dur, pitch, vel, gate=0.9):
        p = n(pitch); vel = max(1, min(127, int(vel)))
        self.add(start, mido.Message("note_on", channel=self.ch, note=p, velocity=vel), 1)
        self.add(start + dur * gate, mido.Message("note_off", channel=self.ch, note=p, velocity=0), 0)
    def cc(self, beat, ctrl, val):
        self.add(beat, mido.Message("control_change", channel=self.ch, control=ctrl, value=int(val)), 0)
    def to_mid(self):
        t = mido.MidiTrack(); t.append(mido.MetaMessage("track_name", name=self.name))
        if self.prog is not None:
            t.append(mido.Message("program_change", channel=self.ch, program=self.prog))
        last = 0
        for tick, _, msg in sorted(self.ev, key=lambda e: (e[0], e[1])):
            msg = msg.copy(time=tick - last); last = tick; t.append(msg)
        return t

def all_sound_off(tracks, beat):
    for tr in tracks:
        tr.cc(beat, 120, 0)

def save(path, tracks, bpm, title, timesig=(4, 4), end_beat=None):
    mid = mido.MidiFile(ticks_per_beat=TPQ)
    meta = mido.MidiTrack(); mid.tracks.append(meta)
    meta.append(mido.MetaMessage("track_name", name=title))
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    meta.append(mido.MetaMessage("time_signature", numerator=timesig[0], denominator=timesig[1]))
    for tr in tracks:
        mid.tracks.append(tr.to_mid())
    mid.save(path)
    return mid

def hum(v, amt=6):
    return v + random.randint(-amt, amt)

# ---------------------------------------------------------------- No. 1
def no1():
    bp = MZ["no_1_vorspiel_calculemus"]
    bpm = bp["tempo_bpm"]; BAR = 2  # 2/4
    # 32 bars of Mozart + 8-bar coda reprise (Bruecken) so the number reaches ~50 s
    TOTAL = 44
    hps = Track("Harpsichord 1/0", 0, 6)
    piz = Track("Pizzicato strings", 1, 45)
    tmp = Track("Muted timpani", 2, 47)
    obo = Track("Solo oboe", 3, 68)
    bsn = Track("Bassoon", 4, 70)
    cel = Track("Cellos (low fifth colour)", 5, 42)
    ost = bp["structural_sections"][0]["harpsichord_1bar_ostinato_16ths"]
    bass2 = bp["structural_sections"][0]["pizzicato_2bar_bass_quarters"]  # C3 G2 C3 REST
    def machine(bar_from, bar_to, vel_h=70, vel_p=72, vel_t=60, pizz_low=True):
        for bar in range(bar_from, bar_to):
            b0 = bar * BAR
            for i, p in enumerate(ost):
                if p != "REST":
                    hps.note(b0 + i * 0.25, 0.25, p, hum(vel_h, 5), gate=0.45)
            # 2-bar bass pattern
            for q in range(2):
                idx = (bar % 2) * 2 + q
                p = bass2[idx]
                if p != "REST":
                    low = p[:-1] + str(int(p[-1]) - 1) if pizz_low else p  # C2 / G1 region per the C2–G2 reckoner
                    piz.note(b0 + q, 1, low, hum(vel_p, 4), gate=0.5)
                    tmp.note(b0 + q, 0.5, low, hum(vel_t, 4), gate=0.6)
    machine(0, 8, 64, 70, 58)
    machine(8, 24, 58, 64, 50)
    machine(24, 32, 70, 74, 62)
    machine(32, 43, 66, 70, 58)
    # oboe: Mozart's exact melody, bars 9-24, mp espressivo, legato
    mel = bp["structural_sections"][1]["oboe_melody_notes_with_beats"]
    t = 8 * BAR
    obo.cc(t, 11, 80)
    phr = 0
    for p, d in mel:
        if p != "REST":
            swell = 72 + int(10 * (phr % 8) / 8)
            obo.note(t, d, p, hum(swell, 4), gate=0.95)
            obo.cc(t, 11, 70 + int(18 * (phr % 6) / 5))
        phr += 1
        t += d
    assert abs(t - 24 * BAR) < 1e-6, t
    # bassoon buffa chatter bars 25-32: C-Eb-D-G-C eighths, C minor against C major
    chat = ["C3", "Eb3", "D3", "G3", "C3"]
    k = 0
    for bar in range(24, 31):
        for e in range(4):
            bsn.note(bar * BAR + e * 0.5, 0.5, chat[k % 5], hum(76, 5), gate=0.45); k += 1
    # bar 32: crisp forte staccato chord C2-G2-C4-C5, 1-beat rest
    for tr, p in ((piz, "C2"), (tmp, "G2"), (hps, "C4"), (hps, "C5"), (bsn, "C3")):
        tr.note(31 * BAR, 0.5, p, 104, gate=0.45)
    # coda bars 33-40: machine returns; oboe answers with a fragment that drifts to Eb; final bare fifth
    t = 32 * BAR
    frag = [("G5", 1.5), ("Ab5", 0.5), ("G5", 1), ("Eb5", 1), ("D5", 1), ("C5", 1.5), ("D5", 0.5), ("Eb5", 1), ("D5", 1)]
    for p, d in frag:
        obo.note(t, d, p, hum(64, 4), gate=0.95); t += d
    t += 1
    for p, d in [("C5", 1.5), ("D5", 0.5), ("Eb5", 1), ("D5", 1), ("B4", 1), ("C5", 2)]:
        obo.note(t, d, p, hum(58, 3), gate=0.95); t += d
    for bar in range(37, 43):
        for e, p in enumerate(["C3", "Eb3", "G3", "Eb3"]):
            bsn.note(bar * BAR + e * 0.5, 0.5, p, hum(70, 4), gate=0.45)
    # final bar: bare C2–G2 fifth, one beat, rest
    for tr, p in ((piz, "C2"), (cel, "G2"), (tmp, "C2"), (bsn, "C3")):
        tr.note(43 * BAR, 1, p, 92, gate=0.6)
    hps.note(43 * BAR, 0.25, "C5", 88, gate=0.45)
    save(os.path.join(MIDI, "01_vorspiel_calculemus.mid"), [hps, piz, tmp, obo, bsn, cel], bpm,
         "No. 1 - Vorspiel: Calculemus!", (2, 4))

# ---------------------------------------------------------------- No. 2
def no2():
    bp = MZ["no_2_turing_halting_cavatina"]
    bpm = bp["tempo_bpm"]; BAR = 3
    cla = Track("Clarinet in A (Turing)", 0, 71)
    vla = Track("Viola - Universal Machine", 1, 41)
    pad = Track("Low strings D-minor floor", 2, 48)
    cb = Track("Contrabass", 3, 43)
    perc = Track("Bombe rotors", 9, None)
    def rotor(bar_from, bar_to, vel=52):
        pat = [76, 77, 77, 76, 77, 37]
        for bar in range(bar_from, bar_to):
            for i, k in enumerate(pat):
                perc.note(bar * BAR + i * 0.5, 0.25, k, hum(vel if k != 37 else vel + 8, 4), gate=0.5)
    def floor(bar_from, bar_to, vel=44):
        for bar in range(bar_from, bar_to, 2):
            for p in ("D2", "A2", "D3"):
                pad.note(bar * BAR, 2 * BAR, p, vel, gate=0.99)
    rotor(0, 4, 50); floor(0, 4, 40)
    theme = bp["structural_sections"][1]["clarinet_theme_notes_with_beats"]
    def play_theme(start_bar, vel=74, transpose=0):
        t = start_bar * BAR
        for p, d in theme:
            if p != "REST":
                cla.note(t, d, n(p) + transpose, hum(vel, 4), gate=0.95)
            t += d
        return t
    floor(4, 12, 42); rotor(4, 12, 44)
    play_theme(4, 74)
    # bars 13-22: mirror canon. Clarinet restates (bars 13-20); viola enters 1 bar later in inversion
    floor(12, 22, 46); rotor(12, 22, 54)
    play_theme(12, 78)
    # inversion around D4: inv(p) = 2*62 - p ; semitone contradiction at cadential D/A targets
    notes = []
    t = 13 * BAR
    for p, d in theme:
        notes.append((t, p, d)); t += d
    for (st, p, d) in notes:
        if p == "REST":
            continue
        q = n(p); inv = 2 * n("D4") - q
        if p in ("D4",): inv += 1          # -> contradicting semitone (Eb)
        elif p in ("A4",): inv -= 1        # -> contradicting semitone
        elif p == "C#4": inv -= 1
        vla.note(st, d, inv, hum(62, 4), gate=0.92)
    # bar 22: tritone lock C4 - F#4 (both hold)
    b22 = 21 * BAR
    cla.note(b22, 2.4, "F#4", 80, gate=0.98)
    vla.note(b22, 2.4, "C4", 70, gate=0.98)
    pad.note(b22, 2.4, "C3", 48, gate=0.98)
    all_sound_off([cla, vla, pad, cb, perc], 22 * BAR)
    # bars 23-24: 2-bar GENERAL PAUSE: nothing written at all
    # bars 25-26: clarinet pp F#4 against bare C2-C3, fading
    b25 = 24 * BAR
    cla.note(b25, 5.5, "F#4", 40, gate=0.98)
    cb.note(b25, 5.5, "C2", 40, gate=0.98)
    pad.note(b25, 5.5, "C3", 34, gate=0.98)
    for i, v in enumerate([70, 55, 40, 25, 10]):
        cla.cc(b25 + 2 + i * 0.7, 11, v)
    save(os.path.join(MIDI, "02_turing_halting_cavatina.mid"), [cla, vla, pad, cb, perc], bpm,
         "No. 2 - Turing's Halting Cavatina", (3, 4))
    return {"gp_start_beat": 22 * BAR, "gp_end_beat": 24 * BAR}

# ---------------------------------------------------------------- No. 3
def no3():
    bp = MZ["no_3_von_neumann_crab_canon"]
    bpm = bp["tempo_bpm"]; BAR = 4
    c = bp["exact_8_bar_crab_canon_quarter_notes"]
    v1 = c["voice_1_instruction_midi"]; v2 = c["voice_2_data_retrograde_midi"]
    fl = Track("Flute - instruction (forward)", 0, 73)
    vn = Track("Violin - instruction doubling", 1, 40)
    bn = Track("Bassoon - data (retrograde)", 2, 70)
    vc = Track("Cello - data doubling", 3, 42)
    hp = Track("Harpsichord continuo clock", 4, 6)
    va = Track("Viola inner harmony", 5, 41)
    # bars 1-2 exposition: harpsichord states the head of the instruction forward, then the same head backward
    head = v1[:4]
    for i, p in enumerate(head):
        hp.note(i * 0.5, 0.5, p, 70, gate=0.6)
    for i, p in enumerate(head[::-1]):
        hp.note(4 + i * 0.5, 0.5, p - 12, 66, gate=0.6)
    bn.note(0, 4, "F#2", 50, gate=0.95); bn.note(4, 4, "C#3", 52, gate=0.95)
    def canon(start_bar, second=False):
        s = start_bar * BAR
        for i in range(32):
            if second:
                vn.note(s + i, 1, v1[i], hum(96, 3), gate=0.85)
                fl.note(s + i, 1, v1[i], hum(88, 3), gate=0.9)
                vc.note(s + i, 1, v2[i], hum(96, 3), gate=0.88)
                bn.note(s + i, 1, v2[i], hum(90, 3), gate=0.85)
            else:
                fl.note(s + i, 1, v1[i], hum(78, 3), gate=0.9)
                bn.note(s + i, 1, v2[i], hum(76, 3), gate=0.85)
            # harpsichord clock: 8th notes, on-beat doubles voices lightly, off-beat ticks the fifth
            hp.note(s + i, 0.5, v1[i] - 12 if not second else v2[i], 52 if not second else 60, gate=0.45)
            hp.note(s + i + 0.5, 0.5, v1[i] - 12 + 7 if i % 2 == 0 else v1[i] - 12, 44, gate=0.4)
    canon(2, False)    # bars 3-10
    canon(10, True)    # bars 11-18
    # bars 19-20 cadential lock: E7 -> A major
    s = 18 * BAR
    for p in ("E5",): fl.note(s, 2, p, 92); vn.note(s, 2, p, 92)
    for p in ("E3",): bn.note(s, 2, p, 92)
    vc.note(s, 2, "E2", 92)
    for p in ("G#4", "B4", "D5"): va.note(s, 2, p, 80, gate=0.95)
    for p in ("E4", "G#4", "B4", "D5"): hp.note(s, 1, p, 76, gate=0.5)
    s2 = s + 2
    fl.note(s2, 2, "A5", 98); vn.note(s2, 2, "A4", 96)
    bn.note(s2, 2, "A3", 96); vc.note(s2, 2, "A2", 96)
    for p in ("C#4", "E4"): va.note(s2, 2, p, 84)
    for p in ("A2", "A3", "C#4", "E4", "A4"): hp.note(s2, 2, p, 90, gate=0.5)
    save(os.path.join(MIDI, "03_von_neumann_crab_canon.mid"), [fl, vn, bn, vc, hp, va], bpm,
         "No. 3 - Von Neumann's Stored-Program Crab Canon", (4, 4))
    return {"v1": v1, "v2": v2, "pass_starts": [2 * BAR, 10 * BAR]}

# ---------------------------------------------------------------- No. 4
def no4():
    bp = MZ["no_4_attention_fugato_and_unclosed_reckoning"]
    bpm = bp["tempo_bpm"]; BAR = 4
    choir = Track("Choir aahs - heads 1-4", 0, 52)
    oohs = Track("Voice oohs - heads 5-8", 1, 53)
    strs = Track("Strings", 2, 48)
    fl = Track("Flute - Ada ornament", 3, 73)
    ob = Track("Oboe - Leibniz 1/0", 4, 68)
    cl = Track("Clarinet - Turing tritone", 5, 71)
    bn = Track("Bassoon / contrabassoon", 6, 70)
    br = Track("Brass section", 7, 61)
    vc = Track("Cellos", 8, 42)
    hp = Track("Harpsichord", 10 % 16 if False else 11, 6)
    tmp = Track("Timpani", 12, 47)
    cb = Track("Double basses", 13, 43)
    perc = Track("Percussion clicks", 9, None)

    # --- bars 1-12: Backpropagation, 3 passes of Am - F - Dm - E7
    clean = [  # (bass, chord tones)
        ("A2", ["A3", "C4", "E4"]),
        ("F2", ["F3", "A3", "C4"]),
        ("D3", ["D3", "F3", "A3"]),
        ("E2", ["E3", "G#3", "B3", "D4"]),
    ]
    # faulty versions: semitone clusters / wrong bass
    faulty = [
        ("A2", ["A3", "Bb3", "E4"]),
        ("F2", ["F3", "Gb3", "C4"]),
        ("D3", ["D3", "Eb3", "A3"]),
        ("F2", ["E3", "G3", "B3", "D4"]),   # wrong bass + missing leading tone
    ]
    # pass 2 fixes bars 4 and 3; pass 3 fixes bars 2 and 1
    passes = [[0, 0, 0, 0], [0, 0, 1, 1], [1, 1, 1, 1]]
    for pi, fixed in enumerate(passes):
        vel = 40 + pi * 8
        for bi in range(4):
            bar = pi * 4 + bi
            bass, tones = (clean if fixed[bi] else faulty)[bi]
            b0 = bar * BAR
            vc.note(b0, 4, bass, vel + 6, gate=0.97)
            for p in tones:
                strs.note(b0, 4, p, vel, gate=0.97)
            # error-gradient figure: descending line travelling backward across the bar group
            fig = ["E5", "D5", "C5", "B4"] if fixed[bi] else ["E5", "Eb5", "C5", "B4"]
            for k, p in enumerate(fig):
                strs.note(b0 + 3 - k, 1, p, vel + 4, gate=0.8)

    # --- bars 13-24: 8-voice attention fugato, entries every 6 beats
    start = 12 * BAR
    heads = [
        (ob,   [("C5", .25), ("R", .25), ("G5", .25), ("C6", .25), ("R", .25), ("G5", .25), ("C5", .25), ("R", .25)] * 4, 0),
        (fl,   [("Eb5", .5), ("F5", .5), ("G5", .5), ("Bb5", 1), ("Ab5", .5), ("G5", .5), ("F5", .5), ("Eb5", 1), ("G5", 1)] * 2, 0),
        (cl,   [("C4", 1), ("F#4", 1.5), ("F4", .5), ("E4", 1), ("C4", 1), ("F#4", 1), ("G4", 1)] * 2, 0),
        (choir,[("G4", 1/3), ("A4", 1/3), ("B4", 1/3), ("D5", 2/3), ("B4", 1/3), ("G4", 1/3), ("A4", 1/3), ("B4", 1/3), ("G4", 1)] * 3, 0),
        (oohs, [("A4", 1), ("F4", 1), ("E4", .5), ("D4", .5), ("E4", 1), ("C4", 1), ("D4", 1)] * 2, 0),
        (strs, [("C5", 1), ("F#5", 1.5), ("F5", .5), ("Eb5", 1), ("C5", 2)] * 2, 0),
        (vc,   [("A3", 1), ("C#4", 1), ("E4", 1), ("D4", 1), ("C#4", 1), ("D4", 1), ("B3", 1), ("A3", 1)] * 1 + [("G#3", 1), ("A3", 1), ("B3", 1), ("C#4", 1)], -0),
        (bn,   [("A2", 1), ("C#3", 1), ("E3", 1), ("D3", 1), ("C#3", 2), ("E3", 1), ("A2", 1)] * 1, 0),
    ]
    end_fug = 24 * BAR
    for hi, (tr, mel, _) in enumerate(heads):
        t = start + hi * 6
        entry_vel = 58 + hi * 3
        while t < end_fug - 0.5:
            for p, d in mel:
                if t >= end_fug: break
                d = min(d, end_fug - t)
                if p != "R":
                    tr.note(t, d, p, hum(entry_vel, 4), gate=0.85 if tr in (ob,) else 0.95)
                t += d
            t += 0.5
    # choir doubling heads 1 & 4 lightly? keep separate. Add low A pedal in cellos? vc used for head 7.

    # --- bars 25-28: Eb-major 4-part homophony
    chords = [("Eb3", "Bb3", "G4", "Eb5"), ("Ab3", "C4", "Ab4", "Eb5"), ("Bb3", "D4", "F4", "D5"), ("Eb3", "G3", "Bb4", "Eb5")]
    for i, ch in enumerate(chords):
        b0 = (24 + i) * BAR
        dur = 4 if i < 3 else 4
        choir.note(b0, dur, ch[3], 100, gate=0.98); oohs.note(b0, dur, ch[2], 96, gate=0.98)
        strs.note(b0, dur, ch[1], 98, gate=0.98); vc.note(b0, dur, ch[0], 98, gate=0.98)
        fl.note(b0, dur, n(ch[3]) + 12 if i % 2 == 0 else ch[3], 90, gate=0.98)
        ob.note(b0, dur, ch[2], 88, gate=0.98); cl.note(b0, dur, ch[1], 86, gate=0.98)
        bn.note(b0, dur, n(ch[0]) - 12, 92, gate=0.98); cb.note(b0, dur, n(ch[0]) - 12, 92, gate=0.98)
        br.note(b0, dur, ch[1], 84, gate=0.95)

    # --- bars 29-40: F#7 pedal build p -> fff
    F7 = ["F#2", "C#3", "E3", "A#3"]
    b0 = 28 * BAR
    span = 12 * BAR
    for p in F7:
        br.note(b0, span - 0.1, p, 50, gate=1.0)
        vc.note(b0, span - 0.1, p, 48, gate=1.0)
    cb.note(b0, span, "F#1", 50, gate=1.0)
    bn.note(b0, span, "F#2", 48, gate=1.0)
    for tr in (br, vc, cb, bn, tmp):
        for k in range(0, span + 1):
            tr.cc(b0 + k, 11, 45 + int(82 * k / span))
    for bar in range(28, 40, 2):
        tmp.note(bar * BAR, 2 * BAR, "F#2", 40 + (bar - 28) * 6, gate=1.0)
    # layered fragments on top
    t = b0
    while t < b0 + span:  # Leibniz click in oboe + harpsichord
        for i, p in enumerate(["C5", None, "G5", "C6", None, "G5", "C5", None]):
            if p and t + i * .25 < b0 + span:
                v = 50 + int(50 * (t - b0) / span)
                ob.note(t + i * .25, .25, p, v, gate=0.45); hp.note(t + i * .25, .25, p, v - 6, gate=0.45)
        t += 2
    t = b0 + 2
    while t < b0 + span - 3:  # Turing tritone in clarinet
        cl.note(t, 1, "C5", 60 + int(45 * (t - b0) / span)); cl.note(t + 1, 1.5, "F#5", 64 + int(45 * (t - b0) / span))
        cl.note(t + 2.5, 0.5, "F5", 60)
        t += 6
    crab = MZ["no_3_von_neumann_crab_canon"]["exact_8_bar_crab_canon_quarter_notes"]["voice_2_data_retrograde_midi"]
    t = b0 + 4
    ci = 0
    while t < b0 + span:  # von Neumann crab-canon bass (data) in strings/cellos upper line
        strs.note(t, 1, crab[ci % 32] + 12, 56 + int(50 * (t - b0) / span), gate=0.85)
        ci += 1; t += 1
    t = b0 + 8
    while t < b0 + span - 2:  # Ada ornament in flute
        for p, d in [("Eb5", .5), ("F5", .5), ("G5", .5), ("Bb5", 1)]:
            fl.note(t, d, p, 64 + int(45 * (t - b0) / span)); t += d
        t += 3
    # choir cries rising on the pedal
    for i, bar in enumerate(range(32, 40)):
        choir.note(bar * BAR, 4, ["C#5", "E5", "F#5", "A#5"][i % 4], 60 + i * 7, gate=0.98)
        oohs.note(bar * BAR, 4, ["A#4", "C#5", "E5", "F#5"][i % 4], 58 + i * 7, gate=0.98)
    # final tutti stab at end of bar 40 on F#7
    for tr, p in ((br, "F#4"), (br, "A#4"), (strs, "C#5"), (choir, "E5")):
        tr.note(39 * BAR + 2, 2, p, 120, gate=1.0)

    # --- bars 41-44: 1-beat breath (bar 41 beat 1) then bare C2-G2 subito pp; final off-beat F# click
    b41 = 40 * BAR
    for tr in (choir, oohs, strs, fl, ob, cl, br, vc, bn, cb, tmp):
        for k in range(1, 9):  # rapid choke over the last quarter-beat of bar 40, so the fff stops dead
            tr.cc(b41 - 0.25 + k * 0.03, 11, 127 - k * 15)
    all_sound_off([choir, oohs, strs, fl, ob, cl, br, vc, hp, tmp, bn, cb], b41)
    for tr in (cb, bn):
        tr.cc(b41, 11, 110)
    cb.note(b41 + 1, 14 - 0.0, "C2", 38, gate=1.0)   # through bar 44 end
    cb.note(b41 + 1, 14, "G2", 36, gate=1.0)
    bn.note(b41 + 1, 14, "C2", 36, gate=1.0)
    bn.note(b41 + 1, 14, "G2", 34, gate=1.0)
    for k in range(0, 15):
        cb.cc(b41 + 1 + k, 11, max(30, 110 - k * 6)); bn.cc(b41 + 1 + k, 11, max(30, 110 - k * 6))
    # final off-beat = bar 44 beat 4
    click = 43 * BAR + 3
    hp.note(click, 0.25, "F#4", 80, gate=0.45)
    tmp.note(click, 0.25, "F#2", 76, gate=0.45)
    save(os.path.join(MIDI, "04_attention_fugato_and_unclosed_reckoning.mid"),
         [choir, oohs, strs, fl, ob, cl, bn, br, vc, hp, tmp, cb, perc], bpm,
         "No. 4 - Attention Fugato & Unclosed Reckoning", (4, 4))
    return {"breath": (b41, b41 + 1), "click": click, "end": 44 * BAR}

# ---------------------------------------------------------------- verification
def events(path):
    mid = mido.MidiFile(path)
    out = []
    tempo = 500000
    for tr in mid.tracks:
        t = 0; on = {}
        for m in tr:
            t += m.time
            if m.type == "set_tempo": tempo = m.tempo
            if m.type == "note_on" and m.velocity > 0:
                on.setdefault((m.channel, m.note), []).append((t, m.velocity))
            elif m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                lst = on.get((m.channel, m.note))
                if lst:
                    s, v = lst.pop(0); out.append(dict(ch=m.channel, note=m.note, start=s, end=t, vel=v))
    return out, tempo

def verify():
    res = {}
    # No 3 crab canon
    ev, _ = events(os.path.join(MIDI, "03_von_neumann_crab_canon.mid"))
    c = MZ["no_3_von_neumann_crab_canon"]["exact_8_bar_crab_canon_quarter_notes"]
    v1, v2 = c["voice_1_instruction_midi"], c["voice_2_data_retrograde_midi"]
    checks = {}
    for start_bar in (2, 10):
        s0 = start_bar * 4 * TPQ
        def line(ch):
            L = sorted([e for e in ev if e["ch"] == ch and s0 <= e["start"] < s0 + 32 * TPQ], key=lambda e: e["start"])
            return [e["note"] for e in L], [e["start"] - s0 for e in L]
        fl, ft = line(0); bn, bt = line(2)
        checks[f"pass_bar{start_bar+1}_flute_is_voice1"] = fl == v1
        checks[f"pass_bar{start_bar+1}_bassoon_is_voice2"] = bn == v2
        checks[f"pass_bar{start_bar+1}_bassoon_==reversed(flute)-12"] = bn == [x - 12 for x in fl[::-1]]
        checks[f"pass_bar{start_bar+1}_same_quarter_grid"] = ft == bt == [i * TPQ for i in range(32)]
        if start_bar == 10:
            vn, _ = line(1); vc, _ = line(3)
            checks["pass2_violin_doubles_voice1"] = vn == v1
            checks["pass2_cello_doubles_voice2"] = vc == v2
    # consonances
    cons = {0, 3, 4, 7, 8, 9}
    iv = [abs(a - b) % 12 for a, b in zip(v1, v2)]
    checks["all_32_beats_consonant"] = all(i in cons for i in iv)
    par = 0
    for i in range(31):
        a0, b0 = v1[i], v2[i]; a1, b1 = v1[i + 1], v2[i + 1]
        if abs(a0 - b0) % 12 in (0, 7) and abs(a1 - b1) % 12 == abs(a0 - b0) % 12 and (a1 - a0) * (b1 - b0) > 0:
            par += 1
    checks["parallel_5ths_octaves"] = par
    res["no3"] = checks
    # No 2 GP
    ev, tempo = events(os.path.join(MIDI, "02_turing_halting_cavatina.mid"))
    gs, ge = 66 * TPQ, 72 * TPQ   # bars 23-24 in 3/4
    sounding = [e for e in ev if e["start"] < ge and e["end"] > gs]
    before = max(e["end"] for e in ev if e["end"] <= gs)
    after = min(e["start"] for e in ev if e["start"] >= ge)
    res["no2"] = {"events_sounding_in_bars_23_24": len(sounding),
                  "silence_beats": (after - before) / TPQ,
                  "silence_seconds": (after - before) / TPQ * tempo / 1e6}
    # No 4 ending
    ev, _ = events(os.path.join(MIDI, "04_attention_fugato_and_unclosed_reckoning.mid"))
    b41 = 160 * TPQ
    breath = [e for e in ev if e["start"] < b41 + TPQ and e["end"] > b41]
    tail_start = b41 + TPQ
    tail = [e for e in ev if e["end"] > tail_start]
    click = (43 * 4 + 3) * TPQ
    held = sorted({e["note"] for e in tail if e["start"] < click})
    at_click = sorted([(e["ch"], e["note"]) for e in ev if e["start"] == click])
    after_click = [e for e in ev if e["start"] > click]
    f7 = sorted({e["note"] for e in ev if e["start"] <= 28 * 4 * TPQ < e["end"] and e["ch"] in (7,)})
    res["no4"] = {"brass_F#7_notes_at_bar29": f7, "events_in_1beat_breath": len(breath),
                  "held_notes_after_drop_before_click": held, "events_at_final_offbeat": at_click,
                  "events_after_click": len(after_click), "max_vel_in_tail_held": max(e["vel"] for e in tail if e["start"] < click)}
    return res

if __name__ == "__main__":
    no1(); no2(); no3(); no4()
    print(json.dumps(verify(), indent=1))

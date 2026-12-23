"""Musiques des vidéos virales jouées par de vrais instruments enregistrés (FluidR3 GM, licence MIT, paquet « fluid-soundfont-gm »).
Une partition = des notes posées par mesure et par croche ; jouer() fabrique le fichier son."""
import subprocess
import mido

SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
MAR, PIZ, HAR, CB, COR, VIB, PIA, VCL, BAL = 0, 1, 2, 3, 4, 5, 6, 7, 9   # canaux
PROG = {MAR: 12, PIZ: 45, HAR: 46, CB: 32, COR: 49, VIB: 11, PIA: 0, VCL: 42}  # marimba, cordes pincées, harpe, contrebasse, cordes douces, vibraphone, piano, violoncelle
VOL = {MAR: 100, PIZ: 78, HAR: 84, CB: 96, COR: 72, VIB: 70, PIA: 92, VCL: 70, BAL: 52}
PAN = {MAR: 52, PIZ: 84, HAR: 40, CB: 64, COR: 64, VIB: 88, PIA: 58, VCL: 72, BAL: 70}
ACC = {'C': (48, 55, 60, 64, 67), 'Am': (45, 57, 60, 64, 69), 'F': (41, 57, 60, 65, 69), 'G': (43, 55, 59, 62, 67), 'Dm': (38, 57, 62, 65, 69), 'Em': (40, 55, 59, 64, 67)}


class Partition:
    def __init__(s, mesure): s.mes, s.ev = mesure, []

    def n(s, c, note, m, tps, d=.5, v=80):                           # canal, note, mesure, croche (0-8), durée en croches, force
        t = (m + tps / 8) * s.mes; s.ev += [(t, 1, c, note, v), (t + d * s.mes / 8 * .96, 0, c, note, 0)]

    def basse(s, m, a, v=84, motif=((0, 0, 3), (4, 1, 2))):
        f = ACC[a][0]
        for tps, q, d in motif: s.n(CB, f if q == 0 else f + 7 if f + 7 < 50 else f - 5, m, tps, d, v)

    def pompe(s, m, a, v=58):                                        # cordes pincées à contretemps
        for tps in (2, 6):
            for x in ACC[a][2:5]: s.n(PIZ, x, m, tps, .8, v)

    def arpege(s, m, a, v=56, pas=1, c=HAR, ordre=(0, 1, 2, 3, 4, 3, 2, 1)):
        g = ACC[a][1:] + (ACC[a][1] + 24,)
        for i in range(0, 8, pas): s.n(c, g[ordre[i]], m, i, 2.5, v + (6 if i == 0 else 0))

    def cordes(s, m, a, v=60, d=8, c=COR):
        for x in ACC[a][1:4]: s.n(c, x, m, 0, d, v)

    def chant(s, m, motif, c=MAR, v=84):
        for tps, x, d in motif: s.n(c, x, m, tps, d, v + (6 if tps == 0 else 0))

    def balais(s, m, v=40):
        for i in range(8): s.n(BAL, 70, m, i, .3, v if i % 2 else v - 14)   # maracas très légères

    def jouer(s, out):
        TPQ, bpm = 960, 240 / s.mes; mid = mido.MidiFile(ticks_per_beat=TPQ); tr = mido.MidiTrack(); mid.tracks.append(tr)
        tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
        for c, v in VOL.items():
            if c in PROG: tr.append(mido.Message('program_change', channel=c, program=PROG[c]))
            for k, x in ((7, v), (10, PAN[c]), (91, 46)): tr.append(mido.Message('control_change', channel=c, control=k, value=x))
        last = 0
        for t, on, c, note, v in sorted(s.ev, key=lambda e: (e[0], e[1])):
            k = round(t * bpm / 60 * TPQ); tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=note, velocity=v, time=k - last)); last = k
        tr.append(mido.MetaMessage('end_of_track', time=TPQ * 6)); mid.save(out + '.mid')
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.7', '-r', '48000', '-F', out, SF, out + '.mid'], check=True)

#!/usr/bin/env python3
"""Render src/audio.c natively, write WAVs and measure them.
usage: python3 tools/audio_preview.py [outdir]     (run from the repo root; needs zig, numpy, matplotlib)
Writes one WAV per track (60 s) and per effect, spectrogram PNGs and report.txt."""
import os, re, subprocess, sys, tempfile, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), "werewolf-audio")
SR = 22050

HARNESS = r'''
#include "audio.c"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static int16_t buf[4096];
static void run(FILE *f, int n) { while (n > 0) { int k = n < 367 ? n : 367; audio_render(buf, k); if (f) fwrite(buf, 2, k, f); n -= k; } }
static int ticks_of(int m) { int n = 0; for (const char *o = SONGS[m].order; *o; o++) n += SONGS[m].s[*o - 'A'].bars * SONGS[m].tpb; return n; }

int main(int argc, char **argv) {
    const char *mode = argv[1];
    if (!strcmp(mode, "info")) {
        audio_init();
        for (int m = 1; m < MUS_COUNT; m++) {
            float spt = (float)SR * 60.0f / (SONGS[m].bpm * 4.0f);
            printf("T %d %f %d %d %d\n", m, spt, ticks_of(m), SONGS[m].tpb, SONGS[m].loop);
            /* note timeline through one pass, using the player's own parser */
            static Player pl; player_start(&pl, m);
            for (int t = 0; t < ticks_of(m); t++) {
                const Sect *before = cur_sect(&pl); (void)before;
                float age[NCH]; int st[NCH];
                for (int c = 0; c < NCH; c++) { age[c] = pl.v[c].age; st[c] = pl.v[c].stage; pl.v[c].age = 1e9f; }
                player_tick(&pl);
                for (int c = 0; c < NCH; c++) {
                    if (pl.v[c].age == 0 && pl.v[c].stage == 1)
                        printf("N %d %d %d %d %d\n", m, c, t, (int)lroundf(69 + 12 * log2f(pl.v[c].f / 440)), pl.left[c] + 1);
                    else pl.v[c].age = age[c];
                    (void)st;
                }
            }
            /* every written line must fill its section exactly */
            for (const char *o = "ABC"; *o; o++) {
                const Sect *s = &SONGS[m].s[*o - 'A'];
                if (!s->bars) continue;
                int nch = 0; for (const char *p = s->chords; *p; p++) if (*p != ' ' && (p == s->chords || p[-1] == ' ')) nch++;
                if (nch != s->bars) printf("E %d sect %c chords %d bars %d\n", m, *o, nch, s->bars);
                for (int c = 0; c < NCH; c++) {
                    if (!s->ch[c]) continue;
                    const char *p = s->ch[c]; int midi, tone, len = 4, sum = 0, fig = is_figure(p);
                    while (parse_note(&p, &midi, &tone, &len)) sum += len;
                    int want = fig ? SONGS[m].tpb : s->bars * SONGS[m].tpb;
                    if (sum != want) printf("E %d sect %c ch %d ticks %d want %d\n", m, *o, c, sum, want);
                }
                for (const char *d = s->drum; d; d = d == s->drum ? s->drum2 : 0)
                    if ((int)strlen(d) != SONGS[m].tpb) printf("E %d sect %c drum length %d\n", m, *o, (int)strlen(d));
            }
        }
    } else if (!strcmp(mode, "track")) {          /* track id samples solomask */
        audio_init(); S.solo = (uint32_t)strtoul(argv[4], 0, 0);
        audio_command(0, atoi(argv[2]));
        FILE *f = fopen(argv[5], "wb"); run(f, atoi(argv[3])); fclose(f);
    } else if (!strcmp(mode, "sfx")) {
        audio_init(); audio_command(1, atoi(argv[2]));
        FILE *f = fopen(argv[3], "wb"); run(f, SR * 4); fclose(f);
    } else if (!strcmp(mode, "scene")) {          /* crossfades, wolf layer, same-track request */
        int repeat = atoi(argv[2]);
        audio_init(); FILE *f = fopen(argv[3], "wb");
        audio_command(0, MUS_BARROW); run(f, SR * 6);
        if (repeat) audio_command(0, MUS_BARROW);
        run(f, SR * 2); audio_command(4, 1); run(f, SR * 8); audio_command(4, 0); run(f, SR * 4);
        audio_command(4, 1); audio_command(0, MUS_WOOD); run(f, SR * 6);
        audio_command(0, MUS_BOSS); run(f, SR / 5); audio_command(0, MUS_WOOD); run(f, SR / 5); audio_command(0, MUS_FEN); run(f, SR * 5);
        audio_command(4, 0); audio_command(0, MUS_NONE); run(f, SR * 4); fclose(f);
    } else if (!strcmp(mode, "stress")) {         /* everything at once, full volume */
        audio_init(); FILE *f = fopen(argv[2], "wb");
        audio_command(0, MUS_FINAL); audio_command(4, 1); run(f, SR * 3);
        for (int i = 0; i < 200; i++) { audio_command(1, 1 + (i * 7) % (SFX_COUNT - 1)); run(f, SR / 20); }
        fclose(f);
    } else if (!strcmp(mode, "bench")) {          /* worst case: busiest track, wolf, effects */
        int secs = 0; clock_t t0 = clock();
        audio_init(); audio_command(4, 1);
        for (int m = 1; m < MUS_GAMEOVER; m++) {
            audio_command(0, m);
            for (int i = 0; i < 40; i++, secs++) { audio_command(1, SFX_SLASH); audio_command(1, SFX_HIT + i % 12); run(0, SR); }
        }
        printf("%d %f\n", secs, (double)(clock() - t0) / CLOCKS_PER_SEC);
    }
    return 0;
}
'''

os.makedirs(OUT, exist_ok=True)
work = tempfile.mkdtemp()
src = os.path.join(work, "harness.c")
exe = os.path.join(work, "harness")
open(src, "w").write(HARNESS)
subprocess.run(["zig", "cc", "-target", "aarch64-macos", "-std=c23", "-O2", "-I", os.path.join(ROOT, "src"),
                src, "-o", exe, "-lm"], check=True)

def harness(*a):
    return subprocess.run([exe] + [str(x) for x in a], check=True, capture_output=True, text=True).stdout

def load(path):
    return np.fromfile(path, "<i2").astype(np.float64) / 32768.0

def wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32768).astype("<i2").tobytes())

def raw(*a):
    p = os.path.join(work, "r.raw")
    harness(*a, p)
    return load(p)

def db(v):
    return 20 * np.log10(max(v, 1e-9))

def clicks(x):
    """sample steps far above anything in the surrounding 100 ms"""
    d = np.abs(np.diff(x)); n = SR // 20; found = []
    for i in np.where(d > 0.08)[0]:
        near = np.concatenate([d[max(0, i - n):max(0, i - 8)], d[i + 8:i + n]])
        if len(near) and d[i] > 3 * np.percentile(near, 99.5):
            found.append(i)
    return found

report = []
def say(s=""):
    print(s); report.append(s)

names = "none title barrow village wood fen crypt abbey boss final ending gameover".split()
sfx_names = [n.lower() for n in re.findall(r"SFX_(\w+)", open(os.path.join(ROOT, "src/audio.h")).read())
             if n not in ("NONE", "COUNT")]

info = harness("info").splitlines()
tracks, notes, errors = {}, {}, []
for line in info:
    f = line.split()
    if f[0] == "T": tracks[int(f[1])] = (float(f[2]), int(f[3]), int(f[4]), int(f[5]))
    elif f[0] == "N": notes.setdefault(int(f[1]), []).append(tuple(map(int, f[2:])))
    else: errors.append(line)
say("data errors: " + ("none" if not errors else "; ".join(errors)))

# ---- harmony: semitone / major-seventh overlaps of 3+ ticks between any two channels
say("\nsemitone clashes (>=3 ticks):")
total = 0
for m, ev in notes.items():
    onsets = {c: sorted(t for cc, t, _, _ in ev if cc == c) for c in {e[0] for e in ev}}
    spans = [(t, min([t + ln] + [u for u in onsets[c] if u > t][:1]), p, c) for c, t, p, ln in ev]
    bad = []
    for i, a in enumerate(spans):
        for b in spans[i + 1:]:
            ov = min(a[1], b[1]) - max(a[0], b[0])
            if ov >= 3 and a[3] != b[3] and (a[2] - b[2]) % 12 in (1, 11):
                bad.append((max(a[0], b[0]) // tracks[m][2], a[3], a[2], b[3], b[2], ov))
    if bad:
        total += len(bad)
        say(f"  {names[m]}: {len(bad)} (bar,ch,midi,ch,midi,ticks) {sorted(set(bad))[:int(os.environ.get('NSHOW', 6))]}")
say(f"  total {total}")
if "--clashes" in sys.argv:
    print("\n".join(report)); sys.exit()

# ---- levels, clicks, loop joins
say("\ntrack     loop_s  rms_dB  peak_dB    dc     clicks  max_step(join/all)  trim_for_-18")
for m, (spt, ticks, tpb, loop) in tracks.items():
    loop_n = int(ticks * spt)
    n = max(SR * 60, loop_n + SR * 4)
    x = raw("track", m, n, "0xffffffff")
    wav(os.path.join(OUT, f"{names[m]}.wav"), x[:SR * 60])
    body = x[: loop_n if not loop else len(x)]
    rms, pk = db(np.sqrt(np.mean(body ** 2))), db(np.abs(body).max())
    d = np.abs(np.diff(x))
    joins = [int(t * spt) for t in range(0, int(n / spt), tpb)]
    jm = max(d[max(0, j - 80):j + 80].max() for j in joins[1:])
    melodic = raw("track", m, n, "0xff")          # without percussion, where a step cannot hide in noise
    say(f"{names[m]:9s} {loop_n / SR:6.1f}  {rms:6.1f}  {pk:6.1f}  {x.mean():+.5f}  {len(clicks(melodic)):4d}    "
        f"{jm:.3f}/{d.max():.3f}        x{10 ** ((-18 - rms) / 20):.2f}")
    fig, ax = plt.subplots(figsize=(14, 4))
    ax.specgram(x[:SR * 30], NFFT=1024, Fs=SR, noverlap=768, vmin=-110, vmax=-30, cmap="magma")
    ax.set_ylim(0, 6000); ax.set_title(names[m]); fig.tight_layout()
    fig.savefig(os.path.join(OUT, f"spec_{names[m]}.png"), dpi=90); plt.close(fig)

# ---- pitch: solo each melodic channel and look for the written fundamental
say("\npitch check (solo channel FFT): track ch notes found median_cents")
N = 1 << 16
for m, (spt, ticks, tpb, loop) in tracks.items():
    ev = notes[m]
    for c in sorted({e[0] for e in ev}):
        x = raw("track", m, int(ticks * spt), hex(1 << c))
        ok = tot = 0; cents = []; miss = []
        for ch, t, p, ln in ev:
            if ch != c or ln < 4: continue
            a = int(t * spt) + int(.04 * SR); b = min(int((t + ln) * spt), a + int(.45 * SR))
            if b - a < int(.1 * SR): continue
            seg = x[a:b] * np.hanning(b - a)
            sp = np.abs(np.fft.rfft(seg, N))
            f = 440 * 2 ** ((p - 69) / 12)
            lo, hi = int(f * 2 ** (-.6 / 12) * N / SR), int(f * 2 ** (.6 / 12) * N / SR) + 2
            k = lo + int(np.argmax(sp[lo:hi]))
            al, be, ga = np.log(sp[k - 1:k + 2] + 1e-12)
            kk = k + .5 * (al - ga) / (al - 2 * be + ga)
            err = 1200 * np.log2(kk * SR / N / f)
            tot += 1
            if lo < k < hi - 1 and sp[k] > 0.12 * sp.max() and abs(err) < 35: ok += 1; cents.append(abs(err))
            else: miss.append((t, p))
        if tot:
            say(f"  {names[m]:9s} {c}  {tot:4d}  {100 * ok / tot:5.1f}%  {np.median(cents) if cents else -1:5.1f}"
                + (f"   missed {miss[:4]}" if miss else ""))

# ---- effects
say("\neffect       len_s  rms_dB  peak_dB  centroid_Hz  clicks")
cells = []
for i, nm in enumerate(sfx_names, 1):
    x = raw("sfx", i)
    nz = np.where(np.abs(x) > 0.003)[0]
    x = x[:nz[-1] + 200] if len(nz) else x[:100]
    wav(os.path.join(OUT, f"sfx_{nm}.wav"), x)
    sp = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR)
    act = x[np.abs(x) > 0.003]
    say(f"{nm:11s} {len(x) / SR:5.2f}  {db(np.sqrt(np.mean(act ** 2))):6.1f}  {db(np.abs(x).max()):6.1f}  "
        f"{(sp * fr).sum() / sp.sum():9.0f}    {len(clicks(x))}")
    cells.append((nm, x))
fig, axs = plt.subplots(8, 5, figsize=(18, 20))
for ax, (nm, x) in zip(axs.flat, cells):
    ax.specgram(np.pad(x, (0, max(0, 1024 - len(x)))), NFFT=512, Fs=SR, noverlap=448, vmin=-100, vmax=-25, cmap="magma")
    ax.set_title(f"{nm} {len(x) / SR:.2f}s"); ax.set_ylim(0, 7000)
for ax in axs.flat[len(cells):]: ax.axis("off")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "spec_sfx.png"), dpi=75); plt.close(fig)

# ---- scene and stress
a, b = raw("scene", 0), raw("scene", 1)
wav(os.path.join(OUT, "scene_crossfade_wolf.wav"), a)
say(f"\nsame-track request changes output: {not np.array_equal(a, b)}")
say(f"scene: peak {db(np.abs(a).max()):.1f} dB, clicks {len(clicks(a))}, tail peak {np.abs(a[-SR:]).max():.4f}")
fig, ax = plt.subplots(figsize=(16, 4))
ax.specgram(a, NFFT=1024, Fs=SR, noverlap=512, vmin=-110, vmax=-30, cmap="magma"); ax.set_ylim(0, 3000)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "spec_scene.png"), dpi=90); plt.close(fig)
s = raw("stress")
say(f"stress (all effects + final + wolf): peak {db(np.abs(s).max()):.2f} dB, full-scale samples {int((np.abs(s) >= 32767 / 32768).sum())}")

# ---- cost
secs, cpu = harness("bench").split()
secs, cpu = int(secs), float(cpu)
line = f"\nbench: {secs} s of audio in {cpu:.2f} s host CPU ({100 * cpu / secs:.3f}% of one host core)"
t = subprocess.run(["/usr/bin/time", "-l", exe, "bench"], capture_output=True, text=True).stderr
m = re.search(r"(\d+)\s+instructions retired", t)
if m:
    ips = int(m.group(1)) / secs
    line += f"\n  {ips / 1e6:.1f} M instructions per audio second; estimated Cortex-A7 @1.2 GHz load at IPC 0.7: {100 * ips / 0.7 / 1.2e9:.1f}%"
say(line)
open(os.path.join(OUT, "report.txt"), "w").write("\n".join(report) + "\n")

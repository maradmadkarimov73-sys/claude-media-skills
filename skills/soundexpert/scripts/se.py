#!/usr/bin/env python3
"""SoundExpert headless tools. Python 3.9+ standard library + ffmpeg/ffprobe.

Every subcommand prints JSON to stdout and human-readable problems to stderr.
Exit codes: 0 ok, 1 checked-and-failed (invalid sheet, target missed), 2 usage
or runtime error (missing file, ffmpeg failed).

  se.py hits VIDEO                     candidate moments[] from cuts + motion
  se.py onsets AUDIO                   transients, strongest first (sync_point_s)
  se.py loudness FILE [--platform ID]  integrated LUFS, LRA, true peak (BS.1770)
  se.py validate CUES.json             schema + invariants of a cue sheet
  se.py mix CUES.json -o mix.wav       render the cue sheet (and mux onto video)
  se.py synth RECIPE -o out.wav        physically-modelled sound (no ffmpeg needed)

Run `se.py <command> --help` for each command's options and examples.
"""
import argparse
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from array import array

__version__ = "0.2.0"
HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, "..", "schemas", "cue-sheet.schema.json")
SR = 48000

# Platform delivery targets. Keep in sync with references/mix/loudness-targets.md.
# integrated: LUFS (None = no programme target; mix uses `render` for preview),
# tp: max true peak dBTP, lra: max LRA in LU (guidance), tol: +/- LU accepted.
PLATFORMS = {
    "youtube":         {"integrated": -14, "tp": -1, "lra": None, "tol": 1, "gate": "programme"},
    "youtube-shorts":  {"integrated": -14, "tp": -1, "lra": 8, "tol": 1, "gate": "programme"},
    "tiktok":          {"integrated": -14, "tp": -1, "lra": 8, "tol": 1, "gate": "programme"},
    "instagram":       {"integrated": -14, "tp": -1, "lra": 8, "tol": 1, "gate": "programme"},
    "facebook":        {"integrated": -14, "tp": -1, "lra": 8, "tol": 1, "gate": "programme"},
    "spotify":         {"integrated": -14, "tp": -1, "lra": None, "tol": 1, "gate": "programme"},
    "apple-music":     {"integrated": -16, "tp": -1, "lra": None, "tol": 1, "gate": "programme"},
    "podcast":         {"integrated": -16, "tp": -1, "lra": 8, "tol": 1, "gate": "programme"},
    "web":             {"integrated": -17, "tp": -1.5, "lra": 12, "tol": 1, "gate": "programme"},
    "broadcast-ebu":   {"integrated": -23, "tp": -1, "lra": 20, "tol": 0.5, "gate": "programme"},
    "broadcast-atsc":  {"integrated": -24, "tp": -2, "lra": None, "tol": 2, "gate": "programme"},
    "netflix":         {"integrated": -27, "tp": -2, "lra": None, "tol": 2, "gate": "dialog"},
    "streaming":       {"integrated": -24, "tp": -2, "lra": None, "tol": 2, "gate": "programme"},
    "cinema":          {"integrated": None, "render": -27, "tp": -1, "lra": None, "tol": None, "gate": "calibrated"},
    "game-console":    {"integrated": -24, "tp": -1, "lra": 20, "tol": 2, "gate": "programme"},
    "game-handheld":   {"integrated": -18, "tp": -1, "lra": 15, "tol": 2, "gate": "programme"},
    "game-mobile":     {"integrated": -16, "tp": -1, "lra": 12, "tol": 2, "gate": "programme"},
    "ui":              {"integrated": None, "render": -20, "tp": -3, "lra": None, "tol": None, "gate": "per-sound"},
}
DEFAULT_PLATFORM = "web"
ROLE_BUS = {"dialogue": "dx", "music": "music", "ambience": "amb"}
STATUS_ORDER = ["planned", "sourced", "placed", "leveled", "approved"]


class SEError(Exception):
    pass


def err(msg):
    print("se.py: " + msg, file=sys.stderr)


def out(obj):
    json.dump(obj, sys.stdout, indent=2)
    sys.stdout.write("\n")


def need_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise SEError(tool + " not found on PATH. Install ffmpeg (https://ffmpeg.org) and retry.")


def run(cmd, capture_stdout=True):
    p = subprocess.run(cmd, stdout=subprocess.PIPE if capture_stdout else subprocess.DEVNULL,
                       stderr=subprocess.PIPE)
    if p.returncode != 0:
        tail = p.stderr.decode("utf-8", "replace").strip().splitlines()[-12:]
        raise SEError("ffmpeg failed: " + " ".join(cmd[:6]) + " ...\n  " + "\n  ".join(tail))
    return p


def probe(path):
    if not os.path.exists(path):
        raise SEError("file not found: " + path)
    p = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    info = json.loads(p.stdout.decode("utf-8", "replace") or "{}")
    res = {"duration_s": None, "audio": None, "video": None}
    fmt_dur = info.get("format", {}).get("duration")
    if fmt_dur not in (None, "N/A"):
        res["duration_s"] = float(fmt_dur)
    for s in info.get("streams", []):
        if s.get("codec_type") == "audio" and res["audio"] is None:
            res["audio"] = {"channels": int(s.get("channels", 2)), "sample_rate": int(s.get("sample_rate", SR))}
        if s.get("codec_type") == "video" and res["video"] is None and s.get("disposition", {}).get("attached_pic", 0) == 0:
            fps = None
            for key in ("avg_frame_rate", "r_frame_rate"):
                num, _, den = (s.get(key) or "0/0").partition("/")
                try:
                    if float(den or 1) and float(num) > 0:
                        fps = float(num) / float(den or 1)
                        break
                except ValueError:
                    pass
            res["video"] = {"fps": fps, "width": s.get("width"), "height": s.get("height")}
            if res["duration_s"] is None and s.get("duration") not in (None, "N/A"):
                res["duration_s"] = float(s["duration"])
    return res


def r4(x):
    return None if x is None else round(float(x), 4)


# --------------------------------------------------------------------- loudness

def measure_loudness(path):
    """BS.1770-4 / EBU R128 via ffmpeg ebur128. Returns dict (LUFS, LU, dBTP)."""
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-v", "verbose", "-i", path,
             "-filter_complex", "ebur128=peak=true+sample:framelog=verbose", "-f", "null", "-"],
            capture_stdout=False)
    text = p.stderr.decode("utf-8", "replace")
    summary = text[text.rfind("Summary:"):] if "Summary:" in text else ""

    def grab(pattern, src):
        m = re.search(pattern, src)
        return float(m.group(1)) if m else None

    integrated = grab(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)
    lra = grab(r"LRA:\s+(-?[\d.]+) LU", summary)
    tp_block = summary[summary.find("True peak"):] if "True peak" in summary else ""
    sp_block = summary[summary.find("Sample peak"):] if "Sample peak" in summary else ""
    tp = grab(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tp_block)
    sp = grab(r"Peak:\s+(-?[\d.]+|-inf) dBFS", sp_block)
    mmax, smax = None, None
    for m in re.finditer(r"M:\s*(-?[\d.]+|-inf|nan)\s+S:\s*(-?[\d.]+|-inf|nan)", text):
        try:
            mv, sv = float(m.group(1)), float(m.group(2))
        except ValueError:
            continue
        if mv > -120 and (mmax is None or mv > mmax):
            mmax = mv
        if sv > -120 and (smax is None or sv > smax):
            smax = sv
    dur = probe(path)["duration_s"]
    warnings = []
    if integrated is not None and integrated <= -70:
        integrated = None
        warnings.append("integrated loudness is gated out (silence or under 0.4 s); use max_momentary_lufs")
    if dur is not None and dur < 10 and lra is not None:
        warnings.append("LRA is unreliable under ~10 s (3 s windows); ignore it for short files")
    return {"file": path, "duration_s": r4(dur), "integrated_lufs": integrated, "lra_lu": lra,
            "true_peak_dbtp": tp, "sample_peak_dbfs": sp,
            "max_momentary_lufs": mmax, "max_short_term_lufs": smax, "warnings": warnings}


def resolve_target(platform=None, lufs=None, tp=None, lra=None, project=None):
    project = project or {}
    pid = platform or project.get("platform") or DEFAULT_PLATFORM
    if pid not in PLATFORMS:
        raise SEError("unknown platform '%s'. Known: %s" % (pid, ", ".join(sorted(PLATFORMS))))
    base = dict(PLATFORMS[pid])
    pl = project.get("loudness") or {}
    tgt = {"platform": pid, "integrated_lufs": base["integrated"], "true_peak_dbtp": base["tp"],
           "lra_lu_max": base["lra"], "tolerance_lu": base["tol"], "measurement": base["gate"]}
    if base.get("render") is not None:
        tgt["render_lufs"] = base["render"]
    for key, val in (("integrated_lufs", pl.get("integrated_lufs")), ("true_peak_dbtp", pl.get("true_peak_dbtp")),
                     ("lra_lu_max", pl.get("lra_lu_max")), ("integrated_lufs", lufs),
                     ("true_peak_dbtp", tp), ("lra_lu_max", lra)):
        if val is not None:
            tgt[key] = val
    if tgt["tolerance_lu"] is None and tgt["integrated_lufs"] is not None:
        tgt["tolerance_lu"] = 1
    return tgt


def check_against(meas, tgt):
    checks = {}
    if tgt.get("integrated_lufs") is not None and meas.get("integrated_lufs") is not None:
        d = meas["integrated_lufs"] - tgt["integrated_lufs"]
        checks["integrated"] = {"delta_lu": round(d, 2), "pass": abs(d) <= (tgt.get("tolerance_lu") or 1)}
    if tgt.get("true_peak_dbtp") is not None and meas.get("true_peak_dbtp") is not None:
        checks["true_peak"] = {"over_db": round(meas["true_peak_dbtp"] - tgt["true_peak_dbtp"], 2),
                               "pass": meas["true_peak_dbtp"] <= tgt["true_peak_dbtp"] + 0.05}
    if tgt.get("lra_lu_max") is not None and meas.get("lra_lu") is not None:
        checks["lra"] = {"pass": meas["lra_lu"] <= tgt["lra_lu_max"]}
    return checks


def _envelope(x, hop):
    return [math.sqrt(sum(v * v for v in x[i:i + hop]) / hop) for i in range(0, len(x) - hop + 1, hop)]


def _ncc(a, b):
    n = min(len(a), len(b))
    if n < 2:
        return 0.0
    a, b = a[:n], b[:n]
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / (da * db) if da > 0 and db > 0 else (1.0 if da == db else 0.0)


def _shifted(a, b, lag):
    """a[i] aligned with b[i + lag]."""
    if lag >= 0:
        return a[:len(a)], b[lag:]
    return a[-lag:], b


def verify_export(export, reference, max_lag_s=0.5, window_s=2.0):
    """Is the audio inside `export` (a video or audio file) the intended `reference` mix?
    Envelope cross-correlation finds the offset; a waveform correlation on the loudest
    excerpt confirms it is the same signal; per-window envelope correlation catches
    partial differences (a missing stem, a stale render, a wrong track)."""
    sr = 4000
    ex = decode_mono(export, sr)
    rf = decode_mono(reference, sr)
    if not ex:
        raise SEError("no audio in " + export)
    hop = 40  # 10 ms
    ee, er = _envelope(ex, hop), _envelope(rf, hop)
    L = int(max_lag_s * sr / hop)
    best_lag, best_c = 0, -2.0
    for lag in range(-L, L + 1):
        ea, eb = _shifted(er, ee, lag)
        c = _ncc(ea, eb)
        if c > best_c:
            best_c, best_lag = c, lag
    # refine to the sample on a 3 s excerpt around the loudest part of the reference
    w = int(3 * sr)
    centre = max(range(len(er)), key=lambda i: er[i]) * hop if er else 0
    s0 = max(0, min(len(rf) - w, centre - w // 2))
    seg = rf[s0:s0 + w]
    coarse = best_lag * hop
    best_s, best_w = coarse, -2.0
    for d in range(coarse - hop, coarse + hop + 1):
        if s0 + d < 0 or s0 + d + len(seg) > len(ex):
            continue
        c = _ncc(seg, ex[s0 + d:s0 + d + len(seg)])
        if c > best_w:
            best_w, best_s = c, d
    # per-window envelope agreement at the found offset
    ea, eb = _shifted(er, ee, best_lag)
    nwin = max(1, int(window_s * sr / hop))
    worst, worst_t = 1.0, None
    for i in range(0, min(len(ea), len(eb)) - nwin + 1, nwin):
        a_, b_ = ea[i:i + nwin], eb[i:i + nwin]
        if max(a_) < 1e-3 * 32768 and max(b_) < 1e-3 * 32768:
            continue  # both silent
        c = _ncc(a_, b_)
        if c < worst:
            worst, worst_t = c, i * hop / sr
    le, lr = measure_loudness(export), measure_loudness(reference)
    dur_e, dur_r = len(ex) / sr, len(rf) / sr
    di = (le["integrated_lufs"] - lr["integrated_lufs"]) if None not in (le["integrated_lufs"], lr["integrated_lufs"]) else None
    checks = {
        "same_signal": {"waveform_corr": round(best_w, 3), "pass": best_w >= 0.9},
        "offset": {"ms": round(best_s * 1000.0 / sr, 1), "pass": abs(best_s) * 1000.0 / sr <= 10},
        "every_window": {"worst_corr": round(worst, 3), "at_s": worst_t, "window_s": window_s, "pass": worst >= 0.8},
        "loudness": {"delta_lu": None if di is None else round(di, 2), "pass": di is None or abs(di) <= 0.5},
        "true_peak": {"export_dbtp": le["true_peak_dbtp"], "reference_dbtp": lr["true_peak_dbtp"],
                      "pass": (le["true_peak_dbtp"] or -99) <= (lr["true_peak_dbtp"] or -99) + 0.5},
        "duration": {"delta_s": round(dur_e - dur_r, 3), "pass": abs(dur_e - dur_r) <= 0.1},
    }
    return {"export": export, "reference": reference, "envelope_corr": round(best_c, 3),
            "checks": checks, "verified": all(c["pass"] for c in checks.values())}


def cmd_loudness(a):
    if a.list_platforms:
        out({k: resolve_target(k) for k in sorted(PLATFORMS)})
        return 0
    if not a.file:
        raise SEError("loudness needs FILE (or --list-platforms)")
    if a.reference:
        v = verify_export(a.file, a.reference)
        for k, c in v["checks"].items():
            if not c["pass"]:
                err("export check failed: %s %s" % (k, json.dumps(c)))
        out(v)
        return 0 if v["verified"] else 1
    m = measure_loudness(a.file)
    for w in m["warnings"]:
        err(w)
    if a.platform or a.target_lufs is not None or a.true_peak is not None:
        tgt = resolve_target(a.platform, a.target_lufs, a.true_peak)
        m["target"] = tgt
        m["checks"] = check_against(m, tgt)
        if tgt["measurement"] == "dialog":
            m["warnings"].append("platform measures dialog-gated loudness; run this on the dx stem as a proxy")
        out(m)
        return 0 if all(c["pass"] for c in m["checks"].values()) else 1
    out(m)
    return 0


# ----------------------------------------------------------------------- onsets

def decode_mono(path, sr):
    p = run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"])
    a = array("h")
    a.frombytes(p.stdout[: len(p.stdout) // 2 * 2])
    if sys.byteorder != "little":
        a.byteswap()
    return a


def detect_onsets(path, sr=22050, max_onsets=20, min_gap_s=0.05, sensitivity_db=6.0):
    x = decode_mono(path, sr)
    n = len(x)
    if n == 0:
        raise SEError("no audio decoded from " + path)
    hop, win = 128, 256
    env = []
    for start in range(0, max(1, n - win + 1), hop):
        seg = x[start:start + win]
        e = sum(v * v for v in seg) / max(1, len(seg))
        env.append(max(-90.0, 10 * math.log10(e / (32768.0 ** 2) + 1e-12)))
    # onset detection function: positive level rise over ~2 hops
    odf = [0.0] * len(env)
    for k in range(2, len(env)):
        odf[k] = max(0.0, env[k] - env[k - 2])
    w_med = int(0.25 * sr / hop)
    gap = max(1, int(min_gap_s * sr / hop))
    peak_abs = max(abs(v) for v in x) or 1
    cand = []
    for k in range(2, len(odf)):
        if odf[k] < sensitivity_db:
            continue
        lo, hi = max(0, k - gap), min(len(odf), k + gap + 1)
        if odf[k] < max(odf[lo:hi]):
            continue
        if env[k] < -60:
            continue
        base = statistics.median(odf[max(0, k - w_med):k + w_med + 1])
        if odf[k] - base < sensitivity_db:
            continue
        cand.append(k)
    onsets = []
    for k in cand:
        # refine: first sample reaching 25% of the local peak (within 30 ms after the frame)
        s0 = max(0, (k - 2) * hop)
        s1 = min(n, k * hop + win + int(0.03 * sr))
        seg = x[s0:s1]
        local = max((abs(v) for v in seg), default=0)
        t_idx = s0
        for i, v in enumerate(seg):
            if abs(v) >= 0.25 * local:
                t_idx = s0 + i
                break
        peak_db = 20 * math.log10(local / 32768.0 + 1e-12)
        onsets.append({"t": round(t_idx / sr, 4), "rise_db": round(odf[k], 1), "peak_dbfs": round(peak_db, 1),
                       "_score": odf[k] * (local / peak_abs)})
    onsets.sort(key=lambda o: -o["_score"])
    top = onsets[0]["_score"] if onsets else 1
    deduped = []
    for o in onsets:
        if all(abs(o["t"] - d["t"]) >= min_gap_s for d in deduped):
            o["strength"] = round(o.pop("_score") / top, 3)
            deduped.append(o)
        if len(deduped) >= max_onsets:
            break
    # loudest 50 ms window: the sync point for whooshes, risers, swells
    w = int(0.05 * sr)
    best_i, best_e, run_e = 0, -1.0, 0.0
    sq = [v * v for v in x]
    for i in range(n):
        run_e += sq[i]
        if i >= w:
            run_e -= sq[i - w]
        if run_e > best_e:
            best_e, best_i = run_e, i
    peak_s = max(0.0, (best_i - w / 2) / sr)
    return {"file": path, "duration_s": round(n / sr, 4), "onsets": deduped,
            "peak_s": round(peak_s, 4),
            "suggested_sync_point_s": {"transient": deduped[0]["t"] if deduped else None,
                                       "first_transient": min((o["t"] for o in deduped), default=None),
                                       "peak": round(peak_s, 4)}}


def cmd_onsets(a):
    res = detect_onsets(a.file, max_onsets=a.max, min_gap_s=a.min_gap_ms / 1000.0, sensitivity_db=a.sensitivity_db)
    if not res["onsets"]:
        err("no transients above %.1f dB rise; lower --sensitivity-db or use peak_s" % a.sensitivity_db)
    out(res)
    return 0


# ------------------------------------------------------------------------- hits

def _median(v):
    return statistics.median(v) if v else 0.0


FW, FH = 64, 36


def analyse_frames(path, fps, w=FW, h=FH):
    """Decode to tiny RGB frames (colour matters: two shots can share luma)."""
    p = run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf",
             "fps=%s,scale=%d:%d:flags=area,format=rgb24" % (repr(fps), w, h), "-f", "rawvideo", "-"])
    data = p.stdout
    size = w * h * 3
    return [data[i:i + size] for i in range(0, len(data) - size + 1, size)]


def _frame_stats(a, b, npx):
    """Per-frame-pair features. a, b: rgb24 bytes of equal size."""
    tot = 0
    signed = 0
    idx = []
    for j in range(npx):
        k = 3 * j
        dr, dg, db = a[k] - b[k], a[k + 1] - b[k + 1], a[k + 2] - b[k + 2]
        ad = abs(dr) + abs(dg) + abs(db)
        tot += ad
        if ad > 36:  # > 12 per channel on average: a visible change
            idx.append(j)
            signed += 1 if (dr + dg + db) > 0 else -1
    return tot / (765.0 * npx), idx, signed


def _hist(f, npx):
    h = [0] * 24
    for j in range(npx):
        k = 3 * j
        h[f[k] >> 5] += 1
        h[8 + (f[k + 1] >> 5)] += 1
        h[16 + (f[k + 2] >> 5)] += 1
    return h


def detect_hits(path, max_fps=60.0, min_confidence=0.3, max_moments=200):
    info = probe(path)
    if not info["video"]:
        raise SEError("no video stream in " + path)
    fps = info["video"]["fps"] or 25.0
    afps = min(fps, max_fps)
    frames = analyse_frames(path, afps)
    nf = len(frames)
    if nf < 3:
        raise SEError("video too short to analyse")
    npx = FW * FH
    diff = [0.0] * nf      # mean abs colour difference to previous frame (0..1)
    moved = [0.0] * nf     # fraction of pixels visibly changed: motion energy, catches small objects
    coher = [0.0] * nf     # sign coherence of changed pixels: ~0 for motion, ~1 for fades/appearances
    cent = [None] * nf     # centroid of a compact changed blob: tracks one dominant moving object
    hist_d = [0.0] * nf
    hists = [_hist(f, npx) for f in frames]
    for i in range(1, nf):
        diff[i], idx, signed = _frame_stats(frames[i], frames[i - 1], npx)
        moved[i] = len(idx) / float(npx)
        coher[i] = abs(signed) / float(len(idx)) if idx else 0.0
        hist_d[i] = sum(abs(hists[i][k] - hists[i - 1][k]) for k in range(24)) / (6.0 * npx)
        if 3 <= len(idx) <= npx // 3:
            xs = [j % FW for j in idx]
            ys = [j // FW for j in idx]
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
            spread = math.sqrt(sum((x - cx) ** 2 + (y - cy) ** 2 for x, y in zip(xs, ys)) / len(xs))
            if spread <= 0.12 * FW:
                cent[i] = (cx, cy)
    moments = []
    cuts = set()

    def add(i, kind, what, conf, prio):
        moments.append({"t": i / afps, "kind": kind, "what": what, "confidence": conf, "_prio": prio})

    # fades / global ramps: >= 3 consecutive frames of sign-coherent change -> one moment at the start
    fade = set()
    i = 1
    while i < nf:
        j = i
        while j < nf and moved[j] >= 0.01 and coher[j] >= 0.85:
            j += 1
        if j - i >= 3:
            fade.update(range(i, j))
            add(i, "transform", "fade or global brightness ramp (%.2f s)" % ((j - i) / afps), 0.6, 1)
            i = j
        else:
            i += 1
    # cuts and flash frames
    rad = max(2, int(0.5 * afps))
    for i in range(1, nf):
        if i in fade:
            continue
        nb = diff[max(1, i - rad):i] + diff[i + 1:i + rad + 1]
        thr = max(0.06, 4 * _median(nb) + 0.03)
        if diff[i] < thr or diff[i] < max(diff[max(1, i - 2):i + 3]):
            continue
        if hist_d[i] < 0.1 and diff[i] < 0.15 and moved[i] < 0.5:
            continue
        if i + 1 < nf:
            back, _, _ = _frame_stats(frames[i + 1], frames[i - 1], npx)
            if back < 0.3 * diff[i]:
                add(i, "appear", "flash frame (one-frame change)", min(1.0, 0.5 + diff[i]), 1)
                cuts.update((i, i + 1))
                continue
        conf = min(1.0, 0.45 + 0.35 * min(1.0, hist_d[i] / 0.3) + 0.2 * min(1.0, (diff[i] - thr) / 0.2))
        add(i, "cut", "hard cut", conf, 0)
        cuts.add(i)
    skip = cuts | fade
    m = moved[:]
    m[0] = moved[1]
    for c in sorted(skip):
        if c < nf:
            m[c] = 0.0
    srt = sorted(m)
    noise = srt[len(srt) // 5]                      # 20th percentile: the clip's resting noise
    floor = max(0.003, 1.5 * noise + 0.002)
    # appearances: a one-frame burst of coherent change that stays (not a flash, not motion)
    appear_at = set()
    for i in range(1, nf - 1):
        if i in skip:
            continue
        if m[i] >= max(floor, 0.004) and coher[i] >= 0.6 and m[i - 1] < 0.3 * m[i] and m[i + 1] < 0.3 * m[i]:
            if m[i] >= 0.4:  # most of the frame changed at once: a low-contrast cut
                add(i, "cut", "cut (low-contrast)", 0.7, 0)
            else:
                kind = "appear" if (sum(frames[i][k] for k in range(0, 3 * npx, 9)) >=
                                    sum(frames[i - 1][k] for k in range(0, 3 * npx, 9))) else "disappear"
                add(i, kind, "element pops on/off in one frame", min(0.9, 0.5 + 10 * m[i]), 1)
            appear_at.add(i)
    for i in appear_at:
        m[i] = 0.0
    # motion apex: smoothed over ~0.2 s, prominent on both sides, located on the raw maximum
    k = max(1, int(0.1 * afps))
    sm = [sum(m[max(0, i - k):i + k + 1]) / len(m[max(0, i - k):i + k + 1]) for i in range(nf)]
    W = max(3, int(0.5 * afps))
    for i in range(1, nf - 1):
        v = sm[i]
        if v < floor or v < max(sm[max(0, i - k):i + k + 1]) or (i > 0 and sm[i - 1] == v):
            continue
        lmin = min(sm[max(0, i - W):i] or [v])
        rmin = min(sm[i + 1:i + W + 1] or [v])
        if v - max(lmin, rmin) < 0.4 * v:
            continue
        j = max(range(max(1, i - k), min(nf, i + k + 1)), key=lambda q: m[q])
        if j in skip:
            continue
        conf = min(0.6, 0.3 + 0.3 * min(1.0, (v - floor) / max(floor, 1e-3)))
        add(j, "move", "motion peak (apex of a move)", conf, 3)
    # sudden stops (contact / landing) and starts from rest
    for i in range(2, nf - 2):
        if any(q in skip for q in (i - 1, i, i + 1, i + 2)):
            continue
        after = max(m[i + 1], m[i + 2])
        if m[i] >= floor and m[i - 1] >= 0.5 * floor and after < 0.35 * m[i] and after < floor:
            conf = min(0.95, 0.4 + 0.5 * min(1.0, (m[i] - after) / max(2 * floor, 1e-3)))
            add(i, "impact", "motion stops abruptly (contact/landing)", conf, 2)
        prev = max(m[i - 1], m[i - 2])
        if m[i] >= floor and m[i + 1] >= floor and prev < 0.3 * m[i] and prev < floor:
            conf = min(0.8, 0.3 + 0.4 * min(1.0, (m[i] - prev) / max(2 * floor, 1e-3)))
            add(i, "move", "motion starts from rest", conf, 4)
    # direction reversal at speed (bounce, hit, recoil): the blob centroid velocity flips sign.
    # vel[j] = c[j] - c[j-1] is centred on frame j-1; slow reversals (apex of a throw) are excluded.
    vmin = 0.8  # analysis pixels per frame, ~1.25 % of frame width
    for axis in (0, 1):
        vel = [None] * nf
        for j in range(1, nf):
            if cent[j] is not None and cent[j - 1] is not None and j not in skip:
                vel[j] = cent[j][axis] - cent[j - 1][axis]
        for j in range(2, nf - 2):
            a_, b_, c_ = vel[j - 1], vel[j + 1], vel[j]
            a2, b2 = vel[j - 2], vel[j + 2]
            if None in (a_, b_, c_, a2, b2) or a2 * a_ <= 0 or b2 * b_ <= 0:
                continue  # need two frames of coherent motion on each side
            if a_ * b_ < 0 and abs(a_) >= vmin and abs(b_) >= vmin and abs(c_) <= min(abs(a_), abs(b_)):
                add(j - 1, "impact", "direction reverses at speed (bounce/hit/recoil)",
                    min(0.85, 0.45 + 0.1 * min(abs(a_), abs(b_))), 2)
            elif c_ * b_ < 0 and abs(c_) >= vmin and abs(b_) >= vmin and a_ * c_ > 0:
                add(j - 1 if abs(c_) < abs(b_) else j, "impact", "direction reverses at speed (bounce/hit/recoil)",
                    min(0.85, 0.45 + 0.1 * min(abs(c_), abs(b_))), 2)
    moments = [mo for mo in moments if mo["confidence"] >= min_confidence]
    moments.sort(key=lambda mo: (mo["_prio"], -mo["confidence"]))
    kept = []
    tol = 2.5 / afps
    for mo in moments:
        if all(abs(mo["t"] - q["t"]) > tol for q in kept):
            kept.append(mo)
    kept.sort(key=lambda mo: -mo["confidence"])
    kept = sorted(kept[:max_moments], key=lambda mo: mo["t"])
    frame_dur = 1.0 / fps
    res = []
    for n, mo in enumerate(kept, 1):
        t = round(round(mo["t"] / frame_dur) * frame_dur, 4)
        res.append({"id": "m%d" % n, "t": t, "kind": mo["kind"],
                    "weight": 2 if mo["confidence"] >= 0.75 and mo["kind"] in ("cut", "impact", "appear") else 3,
                    "what": mo["what"], "found_by": "detector", "confidence": round(mo["confidence"], 2)})
    return {"file": path, "fps": round(fps, 3), "duration_s": r4(info["duration_s"]),
            "analysed_fps": round(afps, 3), "moments": res,
            "note": "Candidates only. Judge each against the picture; promote heroes to weight 1, "
                    "drop false positives, add what the detector cannot see (story beats, text, speech)."}


def cmd_hits(a):
    res = detect_hits(a.video, max_fps=a.max_fps, min_confidence=a.min_confidence, max_moments=a.max)
    out(res)
    return 0


# --------------------------------------------------------------------- validate

def _type_ok(v, t):
    if t == "object":
        return isinstance(v, dict)
    if t == "array":
        return isinstance(v, list)
    if t == "string":
        return isinstance(v, str)
    if t == "boolean":
        return isinstance(v, bool)
    if t == "null":
        return v is None
    if t == "integer":
        return isinstance(v, int) and not isinstance(v, bool) or (isinstance(v, float) and v.is_integer())
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    return True


def _same(a, b):
    return a == b and isinstance(a, bool) == isinstance(b, bool)


def schema_errors(v, s, path="$"):
    """Validate v against the subset of JSON Schema 2020-12 the cue-sheet schema uses."""
    errs = []
    if "type" in s:
        types = s["type"] if isinstance(s["type"], list) else [s["type"]]
        if not any(_type_ok(v, t) for t in types):
            return ["%s: expected %s, got %s" % (path, "/".join(types), type(v).__name__ if v is not None else "null")]
    if "const" in s and not _same(v, s["const"]):
        errs.append("%s: must be %r" % (path, s["const"]))
    if "enum" in s and not any(_same(v, e) for e in s["enum"]):
        errs.append("%s: %r not one of %s" % (path, v, s["enum"]))
    if "oneOf" in s:
        results = [schema_errors(v, sub, path) for sub in s["oneOf"]]
        ok = [r for r in results if not r]
        if len(ok) != 1:
            best = min(results, key=len)
            errs.append("%s: must match exactly one form (%d matched)%s" %
                        (path, len(ok), ("; closest: " + best[0]) if best else ""))
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if "minimum" in s and v < s["minimum"]:
            errs.append("%s: %s < minimum %s" % (path, v, s["minimum"]))
        if "maximum" in s and v > s["maximum"]:
            errs.append("%s: %s > maximum %s" % (path, v, s["maximum"]))
        if "exclusiveMinimum" in s and v <= s["exclusiveMinimum"]:
            errs.append("%s: %s must be > %s" % (path, v, s["exclusiveMinimum"]))
    if isinstance(v, str) and "pattern" in s and not re.search(s["pattern"], v):
        errs.append("%s: %r does not match %s" % (path, v, s["pattern"]))
    if isinstance(v, dict):
        props = s.get("properties", {})
        for r in s.get("required", []):
            if r not in v:
                errs.append("%s: missing required '%s'" % (path, r))
        for k, val in v.items():
            if k in props:
                errs.extend(schema_errors(val, props[k], "%s.%s" % (path, k)))
            elif s.get("additionalProperties") is False:
                errs.append("%s: unknown property '%s'" % (path, k))
    if isinstance(v, list) and "items" in s:
        for i, item in enumerate(v):
            errs.extend(schema_errors(item, s["items"], "%s[%d]" % (path, i)))
    return errs


def cue_bus(c):
    return c.get("bus") or ROLE_BUS.get(c.get("role"), "sfx")


def anchor_time(cue, moments):
    an = cue.get("anchor") or {}
    if "t" in an:
        return float(an["t"])
    mo = moments.get(an.get("moment"))
    if mo is None:
        return None
    return float(mo["t"]) + float(an.get("offset_ms", 0)) / 1000.0


def validate_sheet(sheet, base_dir="."):
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    errors = [{"path": e.split(":")[0], "msg": e.split(": ", 1)[1] if ": " in e else e}
              for e in schema_errors(sheet, schema)]
    warnings = []
    if not isinstance(sheet, dict):
        return errors, warnings
    proj = sheet.get("project") or {}
    dur = proj.get("duration_s") if isinstance(proj.get("duration_s"), (int, float)) else None
    moments = {}
    for i, m in enumerate(sheet.get("moments") or []):
        if not isinstance(m, dict):
            continue
        p = "$.moments[%d]" % i
        if m.get("id") in moments:
            errors.append({"path": p + ".id", "msg": "duplicate moment id '%s'" % m.get("id")})
        moments[m.get("id")] = m
        t = m.get("t")
        if dur is not None and isinstance(t, (int, float)) and t > dur:
            errors.append({"path": p + ".t", "msg": "moment at %.3fs is after project end %.3fs" % (t, dur)})
        if isinstance(m.get("end"), (int, float)) and isinstance(t, (int, float)) and m["end"] < t:
            errors.append({"path": p + ".end", "msg": "end before t"})
        fps = proj.get("fps")
        if isinstance(fps, (int, float)) and fps > 0 and isinstance(t, (int, float)):
            off = abs(t * fps - round(t * fps))
            if off > 0.05:
                warnings.append({"path": p + ".t", "msg": "t=%.4f is not on a frame boundary at %g fps" % (t, fps)})
    cue_ids = set()
    buses_with_cues = set()
    for i, c in enumerate(sheet.get("cues") or []):
        if not isinstance(c, dict):
            continue
        p = "$.cues[%d]" % i
        if c.get("id") in cue_ids:
            errors.append({"path": p + ".id", "msg": "duplicate cue id '%s'" % c.get("id")})
        cue_ids.add(c.get("id"))
        an = c.get("anchor") or {}
        if isinstance(an, dict) and "moment" in an and an["moment"] not in moments:
            errors.append({"path": p + ".anchor.moment", "msg": "references unknown moment '%s'" % an["moment"]})
            continue
        status = c.get("status")
        if status == "rejected":
            continue
        buses_with_cues.add(cue_bus(c))
        t = anchor_time(c, moments)
        sp = c.get("sync_point_s", 0) or 0
        if t is not None and dur is not None:
            if t < 0 or t > dur:
                errors.append({"path": p, "msg": "sync instant derives to %.3fs, outside 0..%.3fs" % (t, dur)})
            elif t - sp < -1e-6 and not (c.get("trim") or {}).get("in_s"):
                warnings.append({"path": p, "msg": "file would start at %.3fs (before 0); its head is cut" % (t - sp)})
        tr = c.get("trim") or {}
        if "in_s" in tr and "out_s" in tr and tr["out_s"] <= tr["in_s"]:
            errors.append({"path": p + ".trim", "msg": "out_s must be greater than in_s"})
        if isinstance(tr.get("in_s"), (int, float)) and sp and sp < tr["in_s"]:
            warnings.append({"path": p + ".sync_point_s", "msg": "sync point lies inside the trimmed-off head"})
        rank = STATUS_ORDER.index(status) if status in STATUS_ORDER else -1
        if rank >= STATUS_ORDER.index("sourced") and not c.get("file"):
            errors.append({"path": p + ".file", "msg": "status '%s' requires a file" % status})
        if rank >= STATUS_ORDER.index("placed"):
            lic = c.get("license") or {}
            if not lic.get("source") or not lic.get("terms"):
                errors.append({"path": p + ".license",
                               "msg": "status '%s' requires license.source and license.terms" % status})
            elif re.search(r"\bBY\b", lic.get("terms", ""), re.I) and not lic.get("attribution"):
                warnings.append({"path": p + ".license.attribution", "msg": "terms need attribution text"})
        if c.get("file"):
            fp = c["file"] if os.path.isabs(c["file"]) else os.path.join(base_dir, c["file"])
            if not re.match(r"^[a-z]+://", c["file"]) and not os.path.exists(fp):
                warnings.append({"path": p + ".file", "msg": "file not found: " + c["file"]})
        if c.get("role") in ("ambience", "music") and not c.get("duration_s") and status in ("placed", "leveled"):
            warnings.append({"path": p, "msg": "bed without duration_s plays only the file's length"})
    bus_ids = set()
    for i, b in enumerate(sheet.get("buses") or []):
        if not isinstance(b, dict):
            continue
        if b.get("id") in bus_ids:
            errors.append({"path": "$.buses[%d].id" % i, "msg": "duplicate bus '%s'" % b.get("id")})
        bus_ids.add(b.get("id"))
        under = (b.get("duck") or {}).get("under") or []
        if b.get("id") in under:
            errors.append({"path": "$.buses[%d].duck.under" % i, "msg": "a bus cannot duck under itself"})
        if (b.get("duck") or {}).get("depth_db", -1) > 0:
            warnings.append({"path": "$.buses[%d].duck.depth_db" % i,
                             "msg": "depth_db is applied as attenuation; give a negative number (e.g. -10)"})
    ducked = {b.get("id") for b in sheet.get("buses") or [] if isinstance(b, dict) and b.get("duck")}
    if "dx" in buses_with_cues and "music" in buses_with_cues and "music" not in ducked:
        warnings.append({"path": "$.buses", "msg": "dialogue and music both present but music does not duck under dx"})
    plat = proj.get("platform")
    if plat and plat not in PLATFORMS:
        warnings.append({"path": "$.project.platform", "msg": "unknown platform id '%s'" % plat})
    return errors, warnings


def load_sheet(path):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        raise SEError("cue sheet not found: " + path)
    except json.JSONDecodeError as e:
        raise SEError("cue sheet is not valid JSON: %s" % e)


def cmd_validate(a):
    sheet = load_sheet(a.cues)
    errors, warnings = validate_sheet(sheet, os.path.dirname(os.path.abspath(a.cues)))
    for e in errors:
        err("error %s: %s" % (e["path"], e["msg"]))
    if a.strict:
        errors, warnings = errors + warnings, []
    out({"valid": not errors, "errors": errors, "warnings": warnings,
         "counts": {"moments": len(sheet.get("moments") or []) if isinstance(sheet, dict) else 0,
                    "cues": len(sheet.get("cues") or []) if isinstance(sheet, dict) else 0}})
    return 0 if not errors else 1


# -------------------------------------------------------------------------- mix

ONE_SHOT_PEAK_DBFS = -1.0
BED_ROLES = ("music", "ambience", "dialogue")


def sample_peak_dbfs(path):
    """Sample peak in dBFS via ffmpeg volumedetect (fast; one decode)."""
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"],
            capture_stdout=False)
    m = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", p.stderr.decode("utf-8", "replace"))
    try:
        return float(m.group(1)) if m else None
    except ValueError:
        return None


def is_one_shot(c):
    return not c.get("duration_s") and c.get("role") not in BED_ROLES


def plan_placements(sheet, base_dir, warn, peak_normalize=True):
    proj = sheet["project"]
    dur = float(proj["duration_s"])
    moments = {m["id"]: m for m in sheet.get("moments", [])}
    plans, skipped = [], []
    for c in sheet.get("cues", []):
        cid = c.get("id")
        if c.get("status") in ("rejected",):
            skipped.append({"id": cid, "reason": "rejected"})
            continue
        if not c.get("file"):
            skipped.append({"id": cid, "reason": "no file"})
            continue
        path = c["file"] if os.path.isabs(c["file"]) else os.path.join(base_dir, c["file"])
        if not os.path.exists(path):
            skipped.append({"id": cid, "reason": "file not found: " + c["file"]})
            continue
        t = anchor_time(c, moments)
        if t is None:
            skipped.append({"id": cid, "reason": "anchor references unknown moment"})
            continue
        info = probe(path)
        if not info["audio"] or not info["duration_s"]:
            skipped.append({"id": cid, "reason": "no audio stream"})
            continue
        fd = info["duration_s"]
        tr = c.get("trim") or {}
        in_s = float(tr.get("in_s", 0.0))
        out_s = min(float(tr.get("out_s", fd)), fd)
        ratio = 2 ** (float(c.get("pitch_semitones", 0) or 0) / 12.0)
        sync = float(c.get("sync_point_s", 0) or 0)
        loop = False
        if c.get("duration_s"):
            length = float(c["duration_s"])
            loop = (fd - in_s) / ratio < length - 1e-3
        else:
            length = (out_s - in_s) / ratio
        sync_rel = (sync - in_s) / ratio
        start = t - sync_rel
        head_cut = 0.0
        if start < 0:
            head_cut = -start
            start = 0.0
            length -= head_cut
        truncated = False
        if start + length > dur:
            length = dur - start
            truncated = True
        if length <= 0.001:
            skipped.append({"id": cid, "reason": "falls outside the project duration"})
            continue
        cut_tail = truncated or out_s < fd - 1e-3 or bool(c.get("duration_s"))
        fin = c.get("fade_in_ms")
        if fin is None:
            fin = 2.0 if (in_s > 0 or head_cut > 0) else 0.0
        fout = c.get("fade_out_ms")
        if fout is None:
            fout = 10.0 if cut_tail else 0.0
        fin_s, fout_s = min(fin / 1000.0, length / 2), min(fout / 1000.0, length / 2)
        norm_db = 0.0
        if peak_normalize and is_one_shot(c):
            pk = sample_peak_dbfs(path)
            if pk is None or pk < -90:
                skipped.append({"id": cid, "reason": "file is silent"})
                continue
            norm_db = ONE_SHOT_PEAK_DBFS - pk
        plans.append({"cue": c, "id": cid, "path": path, "channels": info["audio"]["channels"], "norm_db": norm_db,
                      "in_s": in_s, "out_s": out_s, "ratio": ratio, "loop": loop, "head_cut": head_cut,
                      "length": length, "start": start, "sync_at": t, "fade_in": fin_s, "fade_out": fout_s,
                      "gain_db": float(c.get("gain_db", 0) or 0), "pan": c.get("pan"),
                      "bus": cue_bus(c)})
    return plans, skipped


def duck_expr(intervals, depth_db, attack, release):
    g = 10 ** (-abs(depth_db) / 20.0)
    a = max(attack, 0.001)
    r = max(release, 0.001)
    merged = []
    for s, e in sorted(intervals):
        if merged and s - merged[-1][1] <= a + r:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    if not merged:
        return None
    parts = ["min(clip((t-%.4f)/%.4f,0,1),clip(1-(t-%.4f)/%.4f,0,1))" % (s - a, a, e, r) for s, e in merged]
    expr = parts[0]
    for p_ in parts[1:]:
        expr = "max(%s,%s)" % (expr, p_)
    return "1-%.6f*(%s)" % (1 - g, expr), merged


def pan_filter(pan):
    ang = (float(pan) + 1) * math.pi / 4
    gl, gr = math.cos(ang) * math.sqrt(2), math.sin(ang) * math.sqrt(2)
    return "pan=stereo|c0=%.5f*c0|c1=%.5f*c1" % (gl, gr)


def build_graph(plans, sheet, dur):
    inputs, chains = [], []
    by_bus = {}
    for k, p in enumerate(plans):
        if p["loop"]:
            inputs += ["-stream_loop", "-1"]
        inputs += ["-i", p["path"]]
        f = []
        if p["channels"] == 1:
            f.append("pan=stereo|c0=c0|c1=c0")
        f.append("aresample=%d" % SR)
        f.append("aformat=sample_fmts=fltp:channel_layouts=stereo")
        if p["loop"]:
            f.append("atrim=start=%.6f" % p["in_s"])
        else:
            f.append("atrim=start=%.6f:end=%.6f" % (p["in_s"], p["out_s"]))
        f.append("asetpts=PTS-STARTPTS")
        if abs(p["ratio"] - 1) > 1e-6:
            f.append("asetrate=%d" % round(SR * p["ratio"]))
            f.append("aresample=%d" % SR)
        f.append("atrim=start=%.6f:duration=%.6f" % (p["head_cut"], p["length"]))
        f.append("asetpts=PTS-STARTPTS")
        if p["fade_in"] > 0:
            f.append("afade=t=in:st=0:d=%.6f" % p["fade_in"])
        if p["fade_out"] > 0:
            f.append("afade=t=out:st=%.6f:d=%.6f" % (p["length"] - p["fade_out"], p["fade_out"]))
        if p["gain_db"] or p["norm_db"]:
            f.append("volume=%.3fdB" % (p["gain_db"] + p["norm_db"]))
        if p["pan"] not in (None, 0):
            f.append(pan_filter(p["pan"]))
        f.append("adelay=delays=%dS:all=1" % round(p["start"] * SR))
        chains.append("[%d:a]%s[c%d]" % (k, ",".join(f), k))
        by_bus.setdefault(p["bus"], []).append("[c%d]" % k)
    bus_cfg = {b["id"]: b for b in sheet.get("buses", [])}
    bus_spans = {}
    for p in plans:
        bus_spans.setdefault(p["bus"], []).append((p["start"], p["start"] + p["length"]))
    bus_out = []
    ducks = []
    for bus in sorted(by_bus):
        labels = by_bus[bus]
        f = []
        src = "".join(labels)
        if len(labels) > 1:
            head = "%samix=inputs=%d:normalize=0:duration=longest:dropout_transition=0" % (src, len(labels))
        else:
            head = "%sanull" % src
        f.append("apad=whole_dur=%.6f" % dur)
        f.append("atrim=end=%.6f" % dur)
        cfg = bus_cfg.get(bus, {})
        if cfg.get("gain_db"):
            f.append("volume=%.3fdB" % cfg["gain_db"])
        duck = cfg.get("duck")
        if duck and duck.get("under"):
            spans = [s for u in duck["under"] for s in bus_spans.get(u, [])]
            d = duck_expr(spans, duck.get("depth_db", -10), duck.get("attack_ms", 150) / 1000.0,
                          duck.get("release_ms", 400) / 1000.0)
            if d:
                expr, merged = d
                f.append("asetnsamples=n=240:p=0")
                f.append("volume=eval=frame:volume='%s'" % expr)
                ducks.append({"bus": bus, "under": duck["under"], "depth_db": -abs(duck.get("depth_db", -10)),
                              "spans": [[round(s, 3), round(e, 3)] for s, e in merged]})
        chains.append("%s,%s[b_%s]" % (head, ",".join(f), bus))
        bus_out.append(bus)
    return inputs, chains, bus_out, ducks


def ffmpeg_render(inputs, graph, maps, timeout=None):
    cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y"] + inputs
    fd, script = tempfile.mkstemp(suffix=".ffgraph", text=True)
    with os.fdopen(fd, "w") as fh:
        fh.write(graph)
    try:
        try:
            run(cmd + ["-filter_complex_script", script] + maps, capture_stdout=False)
        except SEError as e:
            if "filter_complex_script" not in str(e) and "Unrecognized option" not in str(e):
                raise
            run(cmd + ["-/filter_complex", script] + maps, capture_stdout=False)  # ffmpeg >= 7.1 syntax
    finally:
        os.unlink(script)


def limiter_pass(src, dst, gain_db, limit_db, codec):
    lin = max(0.0625, min(1.0, 10 ** (limit_db / 20.0)))
    af = ("volume=%.4fdB,aresample=%d,alimiter=limit=%.6f:level=0:attack=1:release=60:latency=1,"
          "aresample=%d" % (gain_db, SR * 4, lin, SR))
    run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", src, "-af", af, "-c:a", codec, dst],
        capture_stdout=False)


def gain_pass(src, dst, gain_db, codec):
    run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", src, "-af", "volume=%.4fdB" % gain_db,
         "-c:a", codec, dst], capture_stdout=False)


def cmd_mix(a):
    sheet = load_sheet(a.cues)
    base_dir = os.path.dirname(os.path.abspath(a.cues))
    errors, warnings = validate_sheet(sheet, base_dir)
    if errors:
        for e in errors:
            err("error %s: %s" % (e["path"], e["msg"]))
        raise SEError("cue sheet is invalid; fix it (se.py validate) before mixing")
    proj = sheet["project"]
    dur = float(proj["duration_s"])
    video = a.video or None
    if video is None and a.mux and proj.get("picture"):
        pic = proj["picture"]
        video = pic if os.path.isabs(pic) else os.path.join(base_dir, pic)
    plans, skipped = plan_placements(sheet, base_dir, err, peak_normalize=not a.no_peak_normalize)
    for s in skipped:
        err("skip %s: %s" % (s["id"], s["reason"]))
    if not plans:
        raise SEError("nothing to render: no cue has a playable file")
    tgt = resolve_target(a.platform, a.target_lufs, a.true_peak, project=proj)
    codec = {"16": "pcm_s16le", "24": "pcm_s24le", "32f": "pcm_f32le"}[a.bit_depth]
    tmp = tempfile.mkdtemp(prefix="se_mix_")
    try:
        inputs, chains, buses, ducks = build_graph(plans, sheet, dur)
        mix_in = "".join("[b_%s]" % b for b in buses)
        split = []
        maps = []
        if a.stems:
            os.makedirs(a.stems, exist_ok=True)
            for b in buses:
                split.append("[b_%s]asplit=2[m_%s][s_%s]" % (b, b, b))
            mix_in = "".join("[m_%s]" % b for b in buses)
            for b in buses:
                maps += ["-map", "[s_%s]" % b, "-c:a", "pcm_f32le", os.path.join(tmp, "stem_%s.wav" % b)]
        if len(buses) > 1:
            master = "%samix=inputs=%d:normalize=0:duration=longest:dropout_transition=0,atrim=end=%.6f[master]" % (
                mix_in, len(buses), dur)
        else:
            master = "%sanull[master]" % mix_in
        graph = ";\n".join(chains + split + [master])
        pre = os.path.join(tmp, "premaster.wav")
        ffmpeg_render(inputs, graph, ["-map", "[master]", "-ar", str(SR), "-c:a", "pcm_f32le", pre] + maps)
        if a.print_graph:
            err("filter graph:\n" + graph)
        pre_meas = measure_loudness(pre)
        target_i = tgt["integrated_lufs"] if tgt["integrated_lufs"] is not None else tgt.get("render_lufs")
        gain = 0.0
        limited = False
        if a.no_normalize:
            target_i = None
        if target_i is not None and pre_meas["integrated_lufs"] is not None:
            gain = target_i - pre_meas["integrated_lufs"]
        elif target_i is not None:
            warnings.append({"path": "$", "msg": "mix too short or silent to normalise; gain left at 0"})
        ceiling = tgt["true_peak_dbtp"]
        outp = a.output
        os.makedirs(os.path.dirname(os.path.abspath(outp)), exist_ok=True)
        tp_pred = (pre_meas["true_peak_dbtp"] or -99) + gain
        if ceiling is not None and tp_pred > ceiling - 0.3 and not a.no_limit:
            # limit at the ceiling (4x oversampled), then re-measure: limiting lowers the
            # integrated value, so nudge the gain back; tighten the limit if TP still overs.
            limited = True
            limit = ceiling - 0.3
            for _ in range(5):
                limiter_pass(pre, outp, gain, limit, codec)
                final = measure_loudness(outp)
                over = (final["true_peak_dbtp"] or -99) - ceiling
                miss = (target_i - final["integrated_lufs"]) if (target_i is not None and
                                                                 final["integrated_lufs"] is not None) else 0.0
                if over <= 0 and abs(miss) <= 0.3:
                    break
                if over > 0:
                    limit -= over + 0.2
                if abs(miss) > 0.3:
                    gain += miss
        else:
            gain_pass(pre, outp, gain, codec)
            final = measure_loudness(outp)
        stems_out = {}
        if a.stems:
            for b in buses:
                dst = os.path.join(a.stems, "%s.wav" % b)
                gain_pass(os.path.join(tmp, "stem_%s.wav" % b), dst, gain, codec)
                stems_out[b] = dst
        muxed = None
        export_check = None
        if video and a.mux:
            vinfo = probe(video)
            if vinfo["duration_s"] and abs(vinfo["duration_s"] - dur) > 1.0 / (proj.get("fps") or 25):
                warnings.append({"path": "$.project.duration_s",
                                 "msg": "picture is %.3fs, cue sheet says %.3fs" % (vinfo["duration_s"], dur)})
            acodec = ["-c:a", "pcm_s24le"] if a.mux.lower().endswith(".mov") else ["-c:a", "aac", "-b:a", "320k"]
            run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", video, "-i", outp, "-map", "0:v:0",
                 "-map", "1:a:0", "-c:v", "copy"] + acodec + ["-t", "%.6f" % dur, "-movflags", "+faststart", a.mux],
                capture_stdout=False)
            muxed = a.mux
            export_check = verify_export(a.mux, outp)
            if not export_check["verified"]:
                warnings.append({"path": "$", "msg": "muxed file's audio does not match the mix: " +
                                 json.dumps({k: c for k, c in export_check["checks"].items() if not c["pass"]})})
        elif a.mux:
            warnings.append({"path": "$.project.picture", "msg": "--mux given but no picture; pass --video"})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    final.pop("file", None)
    if limited:
        gr = (pre_meas["true_peak_dbtp"] or -99) + gain - (ceiling or 0)
        if gr > 3:
            warnings.append({"path": "$", "msg": "limiter took ~%.1f dB off the peaks: the mix is too sparse or peaky "
                             "for %s LUFS. Add a bed/texture, lower the hero, or accept a quieter master "
                             "(--target-lufs)" % (gr, target_i)})
    checks = check_against(final, dict(tgt, integrated_lufs=target_i))
    for w in warnings:
        err("warning %s: %s" % (w["path"], w["msg"]))
    res = {"output": outp, "video": muxed, "export_check": export_check, "stems": stems_out or None, "duration_s": dur,
           "cues_rendered": len(plans), "skipped": skipped, "target": tgt,
           "premaster": {"integrated_lufs": pre_meas["integrated_lufs"], "true_peak_dbtp": pre_meas["true_peak_dbtp"]},
           "gain_applied_db": round(gain, 2), "limited": limited, "loudness": final, "checks": checks,
           "ducking": ducks,
           "placements": [{"id": p["id"], "bus": p["bus"], "start_s": round(p["start"], 4),
                           "end_s": round(p["start"] + p["length"], 4), "sync_at_s": round(p["sync_at"], 4),
                           "peak_norm_db": round(p["norm_db"], 2)}
                          for p in plans],
           "warnings": warnings}
    out(res)
    ok = all(c["pass"] for c in checks.values()) and (export_check is None or export_check["verified"])
    return 0 if ok else 1


def cmd_synth(a):
    import synth
    if a.list or not a.recipe:
        out({"recipes": synth.describe(), "materials": synth.MATERIALS})
        return 0
    if not a.output:
        raise SEError("synth needs -o OUTPUT.wav")
    given = {}
    for kv in a.param or []:
        if "=" not in kv:
            raise SEError("-p expects key=value, got %r" % kv)
        k, v = kv.split("=", 1)
        given[k.strip()] = v.strip()
    try:
        _, _, ucs, defaults = synth.RECIPES[a.recipe] if a.recipe in synth.RECIPES else (None, None, None, None)
        if defaults is None:
            raise ValueError("unknown recipe %r (try: %s)" % (a.recipe, ", ".join(sorted(synth.RECIPES))))
        base = synth.coerce(defaults, given)
        import random as _r
        files = []
        n = max(1, a.variations)
        stem, ext = os.path.splitext(a.output)
        d = os.path.dirname(os.path.abspath(a.output))
        os.makedirs(d, exist_ok=True)
        for i in range(n):
            seed = a.seed + i
            params = base if i == 0 else synth.jittered(base, defaults, _r.Random(seed * 7919), a.jitter)
            L, R, info = synth.render(a.recipe, params, seed=seed, loop=a.loop)
            path = a.output if n == 1 else "%s_%02d%s" % (stem, i + 1, ext or ".wav")
            synth.write_wav(path, L, R)
            prm = " ".join("-p %s=%s" % (k, (round(v, 4) if isinstance(v, float) else v)) for k, v in sorted(params.items()))
            files.append(dict(info, path=path, seed=seed, params=params, peak_dbfs=-1.0,
                              generate={"tool": "procedural",
                                        "prompt": "se.py synth %s %s --seed %d%s" % (a.recipe, prm, seed, " --loop" if a.loop else ""),
                                        "seed": seed, "model": "se.py synth " + __version__, "params": params}))
    except ValueError as e:
        raise SEError(str(e))
    out({"recipe": a.recipe, "ucs": ucs, "loop": a.loop, "files": files,
         "license": {"source": "procedural", "terms": "generated"}})
    return 0


# -------------------------------------------------------------------------- cli

EPILOG = {
    "hits": """examples:
  se.py hits clip.mp4 > hits.json
  se.py hits clip.mp4 --min-confidence 0.6 --max 40
output: {fps, duration_s, moments:[{id,t,kind,weight,what,found_by:"detector",confidence}]}
  kinds: cut (hard or low-contrast cut), appear/disappear (flash frame, element
  pops on/off), transform (fade/global ramp, at its start), impact (motion stops
  abruptly, or reverses direction at speed = bounce/hit), move (motion starts
  from rest; motion apex, capped at confidence 0.6). Times snap to the frame grid.
  --min-confidence 0.65 keeps structural events only (cuts, stops, hits, pops).
  The detector never assigns weight 1: heroes are your call. Merge into the cue
  sheet's moments[] after judging each against the picture.""",
    "onsets": """examples:
  se.py onsets impact.wav            -> strongest transient first
  se.py onsets whoosh.wav --max 3    -> use peak_s for whooshes and risers
output: {onsets:[{t,strength,rise_db,peak_dbfs}], peak_s, suggested_sync_point_s:{transient,first_transient,peak}}
  Impacts, hits, clicks, foley contacts: sync_point_s = suggested.transient.
  Whooshes, risers, swells (sync at the loudest instant): sync_point_s = peak_s.""",
    "loudness": """examples:
  se.py loudness mix.wav
  se.py loudness mix.wav --platform youtube      (exit 1 if out of spec)
  se.py loudness --list-platforms
  se.py loudness export.mp4 --reference mix.wav  (did the export ship THIS mix?)
output: integrated_lufs, lra_lu, true_peak_dbtp, sample_peak_dbfs,
  max_momentary_lufs, max_short_term_lufs (+ target, checks with --platform).
  Files under 0.4 s have no integrated value: judge them by max_momentary_lufs.
  --reference: verified=true needs waveform corr >= 0.9, offset <= 10 ms, every 2 s
  window corr >= 0.8, integrated within 0.5 LU, true peak <= reference + 0.5 dB,
  duration within 0.1 s. Run it on every export made outside se.py, and after mux.""",
    "validate": """examples:
  se.py validate soundexpert.cues.json
  se.py validate soundexpert.cues.json --strict   (warnings fail too)
checks: the JSON schema (types, enums, required, unknown keys, ranges) plus
  invariants: unique ids; anchors reference existing moments; derived sync
  instants inside 0..duration; trim out > in; file present from 'sourced';
  license.source + license.terms present from 'placed'; music ducks under dx.
exit 0 valid, 1 invalid (errors listed in JSON and on stderr).""",
    "mix": """examples:
  se.py mix soundexpert.cues.json -o out/mix.wav
  se.py mix soundexpert.cues.json -o out/mix.wav --video clip.mp4 --mux out/clip_sfx.mp4
  se.py mix cues.json -o mix.wav --platform tiktok --stems out/stems
what it does, in order:
  1 place each cue: start = anchor time - (sync_point_s - trim.in_s)/pitch_ratio
    (pitch is varispeed: +12 st = 2x speed, half length); heads before 0 are cut
  2 per cue: trim, pitch, duration_s (loops the file), fades, gain_db, pan;
    one-shots (no duration_s; not music/ambience/dialogue) are first
    peak-normalised to -1 dBFS, so gain_db is relative to a full-scale file
    (anti-click fades of 2 ms in / 10 ms out are added where a file is cut)
  3 sum cues into buses (role -> bus unless cue.bus: dialogue dx, music music,
    ambience amb, rest sfx); apply bus gain_db and ducking (duck.under: this bus
    dips by depth_db while those buses have cues; the dip starts attack_ms
    before the key cue, so it is down when the key lands)
  4 sum buses, gain to the target integrated loudness (platform from
    --platform > project.platform > 'web'), true-peak limit (4x oversampled)
    only if needed, measure, write WAV (48 kHz)
  5 optionally mux onto the picture (video copied, AAC 320k; PCM for .mov),
    then verify the muxed audio against the mix (result in "export_check")
output JSON: placements (start/end/sync per cue), measured loudness, checks.
exit 0 if loudness and true peak are in spec, 1 if not, 2 on error.""",
    "synth": """examples:
  se.py synth --list                                   recipes, parameters, materials
  se.py synth rack -o sfx/c4_rack.wav                  pistol slide rack (sync = slam home)
  se.py synth ratchet -o r.wav -p rate_hz=22 -p duration=1.5 --variations 4
  se.py synth motor -o m.wav -p rpm=1450 -p teeth=32 -p spin_down=0 --loop
  se.py synth whoosh -o w.wav -p mode=swing -p speed=30 -p diameter=0.005 -p tone=0.6
  se.py synth drag -o d.wav -p duration=0.62           sync = the drop
  se.py synth engine -o e.wav -p cylinders=8 -p rpm=900 -p rpm_end=5200 -p load=0.9
  se.py synth voice -o v.wav -p f0=60 -p tract_cm=70 -p rough=0.7   creature roar
every recipe is an exciter (Hertz contact pulse, friction, turbulence) driving a
resonator (modal body with a material loss factor, or a moving filter), so the
numbers mean physics: rpm -> mesh Hz, height -> bounce times, speed -> Doppler.
output: 48 kHz 24-bit stereo, peak -1 dBFS, deterministic per --seed.
JSON per file: sync_point_s (write into the cue), marks (every named contact),
and generate{} ready for cue.query.generate. Needs no ffmpeg.""",
}


def build_parser():
    p = argparse.ArgumentParser(prog="se.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version="se.py " + __version__)
    sub = p.add_subparsers(dest="cmd", metavar="COMMAND")
    fmt = argparse.RawDescriptionHelpFormatter

    h = sub.add_parser("hits", help="propose moments from a video (cuts, motion peaks, stops)", epilog=EPILOG["hits"], formatter_class=fmt)
    h.add_argument("video")
    h.add_argument("--min-confidence", type=float, default=0.3, help="drop candidates below this (default 0.3)")
    h.add_argument("--max", type=int, default=200, help="keep at most N most confident (default 200)")
    h.add_argument("--max-fps", type=float, default=60.0, help="analysis frame rate cap (default 60)")
    h.set_defaults(func=cmd_hits)

    o = sub.add_parser("onsets", help="transients in an audio file, strongest first", epilog=EPILOG["onsets"], formatter_class=fmt)
    o.add_argument("file")
    o.add_argument("--max", type=int, default=20, help="max onsets returned (default 20)")
    o.add_argument("--min-gap-ms", type=float, default=50.0, help="minimum spacing between onsets (default 50)")
    o.add_argument("--sensitivity-db", type=float, default=6.0, help="level rise that counts as a transient (default 6 dB)")
    o.set_defaults(func=cmd_onsets)

    l = sub.add_parser("loudness", help="integrated LUFS, LRA, true peak; check against a platform", epilog=EPILOG["loudness"], formatter_class=fmt)
    l.add_argument("file", nargs="?")
    l.add_argument("--platform", help="platform id to check against (see --list-platforms)")
    l.add_argument("--target-lufs", type=float, help="override target integrated loudness")
    l.add_argument("--true-peak", type=float, help="override true-peak ceiling (dBTP)")
    l.add_argument("--list-platforms", action="store_true", help="print all platform targets and exit")
    l.add_argument("--reference", metavar="MIX",
                   help="verify FILE (an export, video or audio) carries this rendered mix: correlation, offset, "
                        "per-window agreement, loudness/peak/duration deltas; exit 1 if not")
    l.set_defaults(func=cmd_loudness)

    v = sub.add_parser("validate", help="check a cue sheet against the schema and invariants", epilog=EPILOG["validate"], formatter_class=fmt)
    v.add_argument("cues")
    v.add_argument("--strict", action="store_true", help="treat warnings as errors")
    v.set_defaults(func=cmd_validate)

    m = sub.add_parser("mix", help="render a cue sheet to WAV (and onto the video)", epilog=EPILOG["mix"], formatter_class=fmt)
    m.add_argument("cues")
    m.add_argument("-o", "--output", required=True, help="output WAV path")
    m.add_argument("--video", help="picture to mux onto (default: project.picture)")
    m.add_argument("--mux", help="write the picture with the mix as this file (.mp4/.mov)")
    m.add_argument("--platform", help="loudness target id (overrides project.platform)")
    m.add_argument("--target-lufs", type=float, help="override integrated target")
    m.add_argument("--true-peak", type=float, help="override true-peak ceiling dBTP")
    m.add_argument("--no-normalize", action="store_true", help="keep cue/bus gains as written; no loudness gain")
    m.add_argument("--no-peak-normalize", action="store_true",
                   help="do not peak-normalise one-shots to -1 dBFS before gain_db (default: normalise)")
    m.add_argument("--no-limit", action="store_true", help="never apply the true-peak limiter")
    m.add_argument("--stems", help="also write one WAV per bus into this folder (same gain, no limiter)")
    m.add_argument("--bit-depth", choices=["16", "24", "32f"], default="24", help="output sample format (default 24)")
    m.add_argument("--print-graph", action="store_true", help="print the ffmpeg filter graph to stderr")
    m.set_defaults(func=cmd_mix)

    y = sub.add_parser("synth", help="physically-modelled procedural sound (mechanisms, machines, air, UI, liquids, fire, electricity, engines, steps, voices)", epilog=EPILOG["synth"], formatter_class=fmt)
    y.add_argument("recipe", nargs="?", help="recipe name (see --list)")
    y.add_argument("-o", "--output", help="output WAV path")
    y.add_argument("-p", "--param", action="append", metavar="KEY=VALUE", help="recipe parameter (repeatable)")
    y.add_argument("--seed", type=int, default=1, help="random seed (default 1); same seed = same file")
    y.add_argument("--variations", type=int, default=1, help="render N round-robin variations: OUT_01.wav ...")
    y.add_argument("--jitter", type=float, default=0.04, help="parameter spread between variations (default 0.04 = +-4%%)")
    y.add_argument("--loop", action="store_true", help="fold the tail into the head: seamless loop (beds/machines)")
    y.add_argument("--list", action="store_true", help="print every recipe with its parameters")
    y.set_defaults(func=cmd_synth)
    return p


def main(argv=None):
    parser = build_parser()
    a = parser.parse_args(argv)
    if not getattr(a, "func", None):
        parser.print_help(sys.stderr)
        return 2
    try:
        if a.cmd not in ("validate", "synth"):
            need_ffmpeg()
        return a.func(a)
    except SEError as e:
        err(str(e))
        return 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())

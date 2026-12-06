#!/usr/bin/env python3
"""Assemble base + driver WAVs into a non-overlapping timed conversation.

Detects base utterance boundaries from energy, places each driver line into the
following silence with a configurable post-base gap, clamping so lines finish
before the next base utterance. Optionally inserts extra silence before the
last base utterance (e.g. so a closing line is not hard on the driver's heels).

Exit 0 on success; exit 2 if overlaps remain or driver lines do not fit.
"""
from __future__ import annotations

import argparse
import json
import wave
from pathlib import Path

import numpy as np


def load_mono(path: Path) -> tuple[int, np.ndarray]:
    with wave.open(str(path), "rb") as w:
        nch, _, rate, nf, *_ = w.getparams()
        raw = w.readframes(nf)
    x = np.frombuffer(raw, dtype=np.int16).astype(np.int32)
    if nch == 2:
        x = ((x[0::2] + x[1::2]) // 2).astype(np.int32)
    elif nch != 1:
        raise ValueError(f"{path}: expected mono/stereo, got {nch} ch")
    return rate, x


def write_mono(path: Path, rate: int, x: np.ndarray) -> None:
    y = np.clip(x, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(y.tobytes())


def utterances(
    x: np.ndarray,
    rate: int,
    thr: float = 350.0,
    min_dur: float = 0.12,
    gap: float = 0.8,
) -> list[list[float]]:
    hop = 0.02
    w = int(rate * hop)
    if len(x) < w:
        return []
    env = [
        float(np.sqrt(np.mean(x[i : i + w].astype(np.float64) ** 2)))
        for i in range(0, len(x) - w, w)
    ]
    speech = [e >= thr for e in env]
    regs: list[list[float]] = []
    i = 0
    while i < len(speech):
        if not speech[i]:
            i += 1
            continue
        j = i
        while j < len(speech) and speech[j]:
            j += 1
        if (j - i) * hop >= min_dur:
            regs.append([i * hop, j * hop])
        i = j
    if not regs:
        return []
    merged = [[regs[0][0], regs[0][1]]]
    for a, b in regs[1:]:
        if a - merged[-1][1] >= gap:
            merged.append([a, b])
        else:
            merged[-1][1] = b
    return merged


def insert_silence_before_last_base(
    base: np.ndarray, rate: int, bu: list[list[float]], extra_s: float
) -> tuple[np.ndarray, list[list[float]]]:
    if extra_s <= 0 or len(bu) < 2:
        return base, bu
    cut = int(bu[-1][0] * rate)
    pad = int(extra_s * rate)
    out = np.concatenate([base[:cut], np.zeros(pad, dtype=np.int32), base[cut:]])
    return out, utterances(out, rate)


def place_drivers(
    base: np.ndarray,
    rate: int,
    bu: list[list[float]],
    driver_lines: list[np.ndarray],
    gap_after: float,
    tail_guard: float,
) -> tuple[np.ndarray, list[dict], list[str]]:
    warnings: list[str] = []
    if len(driver_lines) > len(bu) - 1:
        raise SystemExit(
            f"need at least {len(driver_lines)+1} base utterances for "
            f"{len(driver_lines)} driver lines (got {len(bu)})"
        )
    n = int(max(len(base) / rate, bu[-1][1] + 0.3, 1.0) * rate)
    # ensure room for last driver
    for i, line in enumerate(driver_lines):
        sil_b = bu[i + 1][0]
        n = max(n, int((sil_b + 0.5) * rate), int((bu[i][1] + gap_after) * rate) + len(line))

    out_base = np.zeros(n, dtype=np.int32)
    out_base[: len(base)] = base[:n]
    out_drv = np.zeros(n, dtype=np.int32)
    placements: list[dict] = []

    for i, line in enumerate(driver_lines):
        sil_a, sil_b = bu[i][1], bu[i + 1][0]
        dur = len(line) / rate
        ideal = sil_a + gap_after
        latest = sil_b - tail_guard - dur
        if latest < sil_a + 0.25:
            start = sil_a + 0.25
            warnings.append(
                f"D{i+1}: line {dur:.2f}s barely fits silence {sil_b-sil_a:.2f}s"
            )
        elif ideal > latest:
            start = latest
            warnings.append(
                f"D{i+1}: clamped {ideal:.2f}→{start:.2f}s to clear B{i+2}"
            )
        else:
            start = ideal
        i0 = int(start * rate)
        out_drv[i0 : i0 + len(line)] += line
        placements.append(
            {
                "index": i + 1,
                "start": round(start, 3),
                "end": round(start + dur, 3),
                "gap_in": round(start - sil_a, 3),
                "gap_out": round(sil_b - (start + dur), 3),
                "silence": [round(sil_a, 3), round(sil_b, 3)],
            }
        )
    return out_drv, placements, warnings


def verify_no_overlap(
    bu: list[list[float]], du: list[list[float]], min_gap: float = 0.05
) -> list[str]:
    errs: list[str] = []
    for i, (a, b) in enumerate(du, 1):
        for j, (ba, bb) in enumerate(bu, 1):
            o0, o1 = max(a, ba), min(b, bb)
            if o0 < o1 - 1e-3:
                errs.append(f"D{i} overlaps B{j} by {o1-o0:.3f}s")
        # also require small positive gap to surrounding base when ordered
        prev = [u[1] for u in bu if u[1] <= a + 0.02]
        nxt = [u[0] for u in bu if u[0] >= b - 0.02]
        if prev and a - prev[-1] < min_gap:
            errs.append(f"D{i} gap_in {a-prev[-1]:.3f}s < {min_gap}")
        if nxt and nxt[0] - b < min_gap:
            errs.append(f"D{i} gap_out {nxt[0]-b:.3f}s < {min_gap}")
    return errs


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base-wav", type=Path, required=True)
    ap.add_argument(
        "--driver-wav",
        type=Path,
        action="append",
        required=True,
        help="Driver line WAV (repeat for each line, in order)",
    )
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--gap-after", type=float, default=0.5)
    ap.add_argument("--tail-guard", type=float, default=0.3)
    ap.add_argument(
        "--extra-before-last-base",
        type=float,
        default=0.0,
        help="Extra silence inserted before the final base utterance",
    )
    ap.add_argument("--energy-thr", type=float, default=350.0)
    ap.add_argument("--min-gap-verify", type=float, default=0.05)
    ap.add_argument("--name", default="test-chat")
    args = ap.parse_args()

    out: Path = args.out_dir
    out.mkdir(parents=True, exist_ok=True)

    rate, base = load_mono(args.base_wav)
    driver_lines: list[np.ndarray] = []
    for p in args.driver_wav:
        r, x = load_mono(p)
        if r != rate:
            raise SystemExit(f"rate mismatch {p}: {r} vs base {rate}")
        driver_lines.append(x)

    bu = utterances(base, rate, thr=args.energy_thr)
    if len(bu) < 2:
        raise SystemExit(f"detected only {len(bu)} base utterance(s); need ≥2")

    base, bu = insert_silence_before_last_base(
        base, rate, bu, args.extra_before_last_base
    )

    out_drv, placements, warnings = place_drivers(
        base, rate, bu, driver_lines, args.gap_after, args.tail_guard
    )
    n = max(len(base), len(out_drv))
    out_base = np.zeros(n, dtype=np.int32)
    out_base[: len(base)] = base
    if len(out_drv) < n:
        pad = np.zeros(n, dtype=np.int32)
        pad[: len(out_drv)] = out_drv
        out_drv = pad

    bu_f = utterances(out_base, rate, thr=args.energy_thr)
    du_f = utterances(out_drv, rate, thr=args.energy_thr)
    errs = verify_no_overlap(bu_f, du_f, min_gap=args.min_gap_verify)

    write_mono(out / "base-48k.wav", rate, out_base)
    write_mono(out / "driver-48k.wav", rate, out_drv)
    write_mono(out / "mix-48k.wav", rate, out_base + out_drv)

    timing = {
        "name": args.name,
        "rate": rate,
        "gap_after": args.gap_after,
        "tail_guard": args.tail_guard,
        "extra_before_last_base": args.extra_before_last_base,
        "base_utterances": [
            {"index": i + 1, "start": round(a, 3), "end": round(b, 3)}
            for i, (a, b) in enumerate(bu_f)
        ],
        "driver_placements": placements,
        "warnings": warnings,
        "errors": errs,
    }
    (out / "TIMING.json").write_text(json.dumps(timing, indent=2) + "\n")

    lines = [
        f"# {args.name} timing",
        "",
        "| t_start | t_end | side |",
        "|--------:|------:|:-----|",
    ]
    events = [(a, b, f"BASE{i}") for i, (a, b) in enumerate(bu_f, 1)]
    events += [(a, b, f"DRIVER{i}") for i, (a, b) in enumerate(du_f, 1)]
    for a, b, label in sorted(events):
        lines.append(f"| {a:.2f}s | {b:.2f}s | {label} |")
    lines.append("")
    if warnings:
        lines.append("## Warnings")
        lines.extend(f"- {w}" for w in warnings)
        lines.append("")
    if errs:
        lines.append("## Errors (overlaps / tight gaps)")
        lines.extend(f"- {e}" for e in errs)
        lines.append("")
    (out / "TIMING.md").write_text("\n".join(lines) + "\n")

    for w in warnings:
        print(f"WARN: {w}")
    if errs:
        for e in errs:
            print(f"ERROR: {e}")
        raise SystemExit(2)
    print(f"OK: wrote {out}/{{base,driver,mix}}-48k.wav (+ TIMING.md/json)")
    print(f"base_utts={len(bu_f)} driver_lines={len(du_f)} dur={n/rate:.2f}s")


if __name__ == "__main__":
    main()

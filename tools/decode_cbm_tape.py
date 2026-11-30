#!/usr/bin/env python3
"""Decode a Commodore Datasette recording (WAV) to a C64 TAP file.

This is a small, portable version of the decoder used to recover DIG MAN
from a 1530USB capture on 2026-11-30.

The 1530USB waveform is AC-coupled and usually needs to be inverted.
A worn or slow datasette belt stretches the official CBM pulse widths
(360 / 520 / 690 µs) by about 20%. This script defaults to inverted
Schmitt triggering and to the stretched centres measured on that tape
(443 / 605 / 805 µs). Override them if your recording is different.

Usage:
    python3 decode_cbm_tape.py tape.wav -o tape.tap
    python3 decode_cbm_tape.py tape.wav --no-invert --short 360 --medium 520 --long 690

Dependencies: numpy, soundfile (see requirements.txt).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf

C64_PAL_CLOCK = 985248.0
DEFAULT_HI = 8000
DEFAULT_LO = 2000
# Stretched centres measured on the DIG MAN 1530USB recording.
DEFAULT_SHORT = 443.0
DEFAULT_MEDIUM = 605.0
DEFAULT_LONG = 805.0


def load_mono(path: Path) -> tuple[np.ndarray, int]:
    data, sr = sf.read(str(path), dtype="int16", always_2d=True)
    return data[:, 0].astype(np.int32), int(sr)


def schmitt_edges(x: np.ndarray, hi: int, lo: int) -> np.ndarray:
    """Return sample indices of rising crossings of a Schmitt trigger."""
    n = x.shape[0]
    rise = np.empty(n // 2 + 2, dtype=np.int64)
    nr = 0
    state = 0
    for i in range(n):
        v = x[i]
        if state == 0:
            if v >= hi:
                state = 1
                rise[nr] = i
                nr += 1
        else:
            if v <= lo:
                state = 0
    return rise[:nr].copy()


def periods_us(idx: np.ndarray, sr: int) -> np.ndarray:
    if len(idx) < 2:
        return np.array([], dtype=np.float64)
    return np.diff(idx.astype(np.float64)) * (1e6 / sr)


def write_tap(periods: np.ndarray, clock: float, path: Path, version: int = 1) -> None:
    data = bytearray()
    for p in periods:
        cycles = int(round(float(p) * clock / 1e6))
        if cycles < 1:
            cycles = 1
        byte = (cycles + 4) // 8
        if 1 <= byte <= 255:
            data.append(byte)
        else:
            data.append(0)
            data.append(cycles & 0xFF)
            data.append((cycles >> 8) & 0xFF)
            data.append((cycles >> 16) & 0xFF)
    header = bytearray(20)
    header[0:12] = b"C64-TAPE-RAW"
    header[12] = version
    header[13:16] = b"\x00\x00\x00"
    header[16:20] = len(data).to_bytes(4, "little")
    path.write_bytes(bytes(header) + bytes(data))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("wav", type=Path, help="Mono or stereo WAV from Audacity / 1530USB")
    p.add_argument("-o", "--output", type=Path, help="Output TAP path (default: <wav>.tap)")
    p.add_argument("--no-invert", action="store_true", help="Do not invert the waveform before the Schmitt trigger")
    p.add_argument("--hi", type=int, default=DEFAULT_HI, help=f"Schmitt high threshold (default {DEFAULT_HI})")
    p.add_argument("--lo", type=int, default=DEFAULT_LO, help=f"Schmitt low threshold (default {DEFAULT_LO})")
    p.add_argument("--short", type=float, default=DEFAULT_SHORT, help="Short pulse centre in µs")
    p.add_argument("--medium", type=float, default=DEFAULT_MEDIUM, help="Medium pulse centre in µs")
    p.add_argument("--long", type=float, default=DEFAULT_LONG, help="Long pulse centre in µs")
    p.add_argument("--clock", type=float, default=C64_PAL_CLOCK, help="TAP clock, Hz (default C64 PAL)")
    args = p.parse_args()

    samples, sr = load_mono(args.wav)
    if not args.no_invert:
        samples = -samples

    rise = schmitt_edges(samples, args.hi, args.lo)
    periods = periods_us(rise, sr)
    if len(periods) == 0:
        raise SystemExit("No pulses found. Try --no-invert or different --hi/--lo thresholds.")

    centres = np.array([args.short, args.medium, args.long], dtype=np.float64)
    d = np.abs(periods[:, None] - centres[None, :])
    nearest = np.argmin(d, axis=1)
    rel = d[np.arange(len(periods)), nearest] / centres[nearest]
    labelled = int((rel <= 0.18).sum())

    out = args.output or args.wav.with_suffix(".tap")
    write_tap(periods, args.clock, out)

    peaks = []
    for i, name in enumerate(("short", "medium", "long")):
        sel = periods[nearest == i]
        peaks.append(f"{name} median {np.median(sel):.1f} µs (n={len(sel)})" if len(sel) else f"{name} n=0")

    print(f"sample rate: {sr} Hz, samples: {len(samples)}")
    print(f"inverted: {not args.no_invert}")
    print(f"pulses: {len(periods)}; within 18% of S/M/L centres: {labelled}")
    print("  " + "; ".join(peaks))
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

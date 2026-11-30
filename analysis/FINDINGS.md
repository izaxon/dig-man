# Commodore tape analysis (WAV from 1530USB / Audacity)

Analysed 2026-11-30 (Europe/Berlin). All figures were measured from the WAV; nothing here is invented.

## WAV format

- 48 kHz, mono, 16-bit PCM (signed)
- Duration: 1480.5 s = 24 min 40.500 s
- Peak: 32768 (0 dBFS) / max +31928, min −32768
- RMS (whole file, including leading silence): 17234 (−5.58 dBFS)
- RMS of active audio: about −2.7 dBFS (hot, but not slammed)
- Clipped samples: 18 of 71,064,000 (0.000025%), all at −32768; not constant clipping
- DC mean: ~0
- First ~11:53 (until 713.47 s) is silence (record running before Play). Signal then runs to EOF (1480.50 s). Active audio ≈ 766.6 s.

The 135 MB source WAV is not committed in this repository.

This is a different, much better capture than the earlier ~55 s clip that FinalTAP treated as 1.4 million tiny pulses / 24:44 of "play time".

## Signal

A real Commodore CBM ROM tape signal is present. The 1530USB waveform is AC-coupled: positive pulses with RC recovery, not a symmetric square wave. Inverted Schmitt (rising edges, hi=8000, lo=2000) gives the clean Short/Medium/Long clusters.

Measured full-cycle periods (inverted Schmitt), ~20–23% slower than textbook PAL CBM (360/520/690 µs) — likely a slow or worn datasette belt:

| Role | Measured (µs) | Official (µs) | Ratio |
|------|----------------|---------------|-------|
| Short (leader + bits) | ~443 (leader peak 442.7; data ~449) | 360 | ~1.23 |
| Medium | ~605 (cluster ~598–627) | 520 | ~1.16–1.21 |
| Long | ~803–812 | 690 | ~1.16–1.18 |

Leaders are a tight tone at 416–458 µs (median 437.5, later 458.3). Data has Short and Medium almost equally, plus occasional Long — exactly CBM bit encoding (0 = S-M, 1 = M-S, odd parity, word marker L-M). 100% odd-parity bytes on the recovered blocks. Official 360/520/690 centres do not classify this tape; stretched centres do.

## Tape structure (times in the WAV)

1. 713.5–716.0 s — sparse start / motor up
2. File 1 header pilot 716.0–728.0 s (12.0 s)
3. Header + header-repeat 728.0–732.5 s (4.5 s)
4. Data pilot 732.5–735.0 s (2.5 s)
5. Data 734.95–1057.66 s, then data-repeat 1057.70–1382.40 s
6. File 2 (same program again): header pilots/headers 1382.5–1419.5 s, data starts 1419.50 s but the recording ends at 1480.5 s (truncated after 5520 bytes)

## What was on the tape

CBM ROM header, type 1 (BASIC), checksum OK. Filename field (padded with `$20`, not `$A0`):

    01 00 20 F0 93 44 49 47 20 4D 41 4E …spaces…

that is, PETSCII `$F0 $93` (clear screen) + **"DIG MAN"**. Start and end addresses in the header are `$2020`/`$2020` (those bytes are also spaces), so a normal C64 `LOAD` treats the file as zero-length. The program data still follows and is complete.

Program data: **29,680 bytes**, which maps to memory **`$2000`–`$93EF`**. That range comes from the original instruction sheet (PRG START 8192, PRG END 37872): 37872 − 8192 = 29,680, and 37872 is the exclusive end address `$93F0`. XOR checksum OK. First write and repeat are **byte-identical** (0 differences). The truncated second recording's first 5,520 bytes also match.

The platform is **Commodore 64**, not VIC-20. Code at **`$2800`** (offset `$0800` in the image; this is the `SYS 10240` entry point) uses `JSR $FFD2`, `STA $D018` (value `$19` → screen `$0400`, charset `$2000`), `STA $D418` (SID volume), `STA $D020`/`$D021`, `LDA $DC00`, `LDA $D012`. No VIC-I / VIA (`$9000` / `$9110`) use.

Embedded text includes:

- `DIG MAN MADE BY JOHAN ISAKSSON IN 1984`
- `GAME  OVER`, `GET  READY`, `WAVE  COMPLETED`, `ALL  WAVES  COMPLETED`
- Title-screen style strings later in the image: `HATS`, `TV  INVASION`, `THE ROBOTS SAY HELLO` (and `1985`) — possibly other programs or leftovers in the same dump.

Start the machine code with **`SYS 10240`** (`$2800`) after loading the program at **`$2000`**. An earlier reading that used load `$0000` or `$0800` and `SYS 2048` was wrong: offset `$0800` in the raw image is `$2800` once the image is placed at `$2000`.

## Files in this repository

Best TAP (use only as a pulse record; the on-tape header is broken): `game/tape_inverted_c64pal.tap` (C64 PAL clock 985248 Hz, TAP v1, Schmitt-inverted periods).

Verified program:

- `game/DIG_MAN_c64_2000-93EF.bin` — 29,680-byte image, checksum-verified, load range `$2000`–`$93EF`
- `game/DIG_MAN_c64_load2000.prg` — PRG load address `$2000` plus the full image. In VICE `x64sc`, autostart and then `SYS 10240`.

Plots (in `analysis/`):

- `overview_envelope.png`
- `waveform_schmitt_windows.png`
- `waveform_zooms.png`, `waveform_zooms_5ms.png`
- `pulse_histogram_inverted.png` (use this; Short/Medium/Long at stretched widths)
- `pulse_period_vs_time_inverted.png`
- `pulse_histogram.png`, `pulse_histogram_zoom.png`, `pulse_period_vs_time.png` (non-inverted, for comparison)

The decoder is `tools/decode_cbm_tape.py`.

## Recommendation

The WAV is good: almost no clipping, clear leaders, and a complete verified C64 program. There is no need to re-record this side unless you want a complete second copy (the second recording was cut off).

If another tape loads badly in AudioTap or FinalTAP:

- Record the whole side; do not stop after one minute
- Keep levels like this (peaks just under 0 dBFS, not flattened)
- Invert the signal (1530USB is AC-coupled)
- Expect pulse widths ~20% long if the belt is slow; consider a new datasette belt if VICE or a TAP has trouble
- Use `x64sc` (C64), not `xvic`, for this file
- Do not trust this tape's CBM header addresses; use the `.prg` above

The earlier FinalTAP failure (1.4 million pulses, 0 files, 24:44 from ~55 s) was a short, over-driven capture, not this 24:40 WAV.

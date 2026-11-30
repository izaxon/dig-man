# DIG MAN

A Commodore 64 game I wrote in 1984 and published in 1985 under Bug-Byte, my own label. The whole game is 6502/6510 machine code — I wrote it entirely in assembler. On 30 November 2026 I recovered it from the original cassette, 41 years later.

[![DIG MAN gameplay in VICE](images/gameplay.gif)](media/digman-gameplay.mp4)

A short looping clip of the recovered game running in VICE — Dig Man digging tunnels for bombs, crosses and bonuses. Click the GIF for the full 1:43 recording (`media/digman-gameplay.mp4`).

![DIG MAN in the centre of the maze, with hunters approaching](images/gameplay.png)

![DIG MAN digging tunnels, with bombs, crosses and random bonuses visible](images/gameplay-digging.png)

## The story

I connected my old Datasette to a PC with a [1530USB](https://www.load64.com/1530usb) adapter from load64.com and recorded the tape in Audacity.

The first attempt was only about 55 seconds long and overdriven. FinalTAP reported 0 files (Recognition FAIL). Head alignment looked fine in headalign — straight lines — so the problem was the capture, not the tape head.

![The short, clipped Audacity capture](images/audacity-clipped.png)

![FinalTAP: Recognition FAIL, 0 files](images/finaltap-fail.png)

I then recorded a full 24 minute 40 second WAV of the side. Dint (aka Grok Bot), my AI assistant, analysed the recording and found two things conventional tools had missed:

1. The 1530USB signal is inverted (the waveform is AC-coupled).
2. The pulses run about 20% long, almost certainly because of a slow, worn datasette belt: about 443 / 605 / 805 µs instead of the official 360 / 520 / 690 µs.

With those corrections the data decoded at 100% odd parity, and the on-tape data repeat was byte-identical. The program is 29,680 bytes. Measured details and plots are in [analysis/FINDINGS.md](analysis/FINDINGS.md).

The tape's CBM header has broken start and end addresses (`$2020` / `$2020`, which are just space characters). A normal `LOAD` in VICE therefore finds the filename DIG MAN but loads 0 bytes:

![VICE after attaching the TAP and LOADing: DIG MAN is found, but nothing is loaded](images/failed-tap-load.png)

The real load address came from my original typed instruction sheet: **PRG START 8192**, **PRG END 37872**, and **SYS 10240** to start. Those numbers match the 29,680-byte image exactly (37872 − 8192 = 29680). I made a new `.prg` with load address `$2000`, autostarted it in VICE `x64sc`, typed `SYS 10240`, and the title screen came up.

![The original typed instruction sheet](images/original-instructions.jpg)

![Title screen in VICE, the first time the recovered program ran](images/title-screen.png)

After my first game in 41 years, the score and hiscore were 851:

![Title screen after the first recovered game: score and hiscore 851](images/hiscore-851.png)

## How to play

Use VICE, the Commodore emulator (`x64sc` for Commodore 64).

1. Autostart `game/DIG_MAN_c64_load2000.prg` (File → Smart attach / Autostart, or drag the file onto the window).
2. At the `READY.` prompt, type `SYS 10240` and press Enter.
3. Start with **F1**, or the joystick button in port 2.

Controls, as on the original sheet:

| Action | Keyboard | Joystick |
|--------|----------|----------|
| Up | F | Port 2 |
| Down | comma (`,`) | Port 2 |
| Left | L | Port 2 |
| Right | semicolon (`;`) | Port 2 |
| Start | F1 | Fire, port 2 |

There are 14 waves and 3 lives. Collect 3 bombs and return them to the house. In VICE, set the joystick under Preferences → Settings → Input devices → Joystick; port 2 can be mapped to the numeric keypad or a USB pad.

Do not autostart the `.tap` and expect a normal `LOAD` to work. The on-tape header is broken, so use the `.prg` file.

## Other strings in the memory image

The 29,680-byte image also contains the strings `TV INVASION`, `HATS` and `THE ROBOTS SAY HELLO` (and `1985`). They may be leftovers from other projects I was working on around the same time. No complete programs for those titles were found on this recording.

## Tips for recovering your own tapes

- Record the whole side. A one-minute clip is not enough; a standard Commodore load of this size takes on the order of 15 minutes.
- Watch the levels in Audacity. Peaks should sit just under 0 dB, not flattened against the ceiling.
- Check head alignment (for example with headalign). Straight lines are a good sign.
- If AudioTap or FinalTAP sees nothing, invert the signal. The 1530USB waveform is AC-coupled and often needs inversion.
- If pulse widths come out about 20% long, the datasette belt is probably slow or worn. Decode with stretched Short/Medium/Long centres rather than the textbook 360 / 520 / 690 µs values, and consider fitting a new belt.
- Do not trust a CBM header if the start and end addresses look like padding (`$2020` is a pair of spaces). A printed or handwritten note of PRG START / END / SYS is more reliable.
- Use the right emulator: this game is Commodore 64 (`x64sc`), not VIC-20 (`xvic`).
- A small Python decoder that applies the inverted Schmitt trigger and stretched pulse widths used on this tape is in [tools/decode_cbm_tape.py](tools/decode_cbm_tape.py).

## Files

| Path | What it is |
|------|------------|
| `game/DIG_MAN_c64_load2000.prg` | The game. Load address `$2000` (8192). Start with `SYS 10240`. |
| `game/DIG_MAN_c64_2000-93EF.bin` | The 29,680-byte memory image (`$2000`–`$93EF`). |
| `game/tape_inverted_c64pal.tap` | TAP v1 of the inverted, time-stretched recording (C64 PAL clock). For reference; do not use a normal `LOAD`. |
| `analysis/FINDINGS.md` | Measured notes from the 24:40 WAV. |
| `analysis/*.png` | Pulse histograms, period-vs-time plots and waveform zooms. |
| `tools/decode_cbm_tape.py` | Decoder used to turn the inverted 1530USB WAV into a TAP. |
| `media/digman-gameplay.mp4` | Full 1:43 VICE recording of the recovered game (H.264). |
| `images/gameplay.gif` | 10-second looping clip from that recording. |
| `images/` | Photos and screenshots from the recovery. |

The original cassette recording is not stored in the git tree (it is about 135 MB). It is attached, unchanged, to the [v1.0 GitHub release](https://github.com/izaxon/dig-man/releases/tag/v1.0) as [`digman-cassette-sideA-48kHz.wav`](https://github.com/izaxon/dig-man/releases/download/v1.0/digman-cassette-sideA-48kHz.wav) (48 kHz mono 16-bit PCM, 24 minutes 40 seconds). The same release also includes the `.prg` and `.tap` files.

## More photos

More photos from the recovery will go here.

## Credits

- Game, code and custom character set (font): Johan Isaksson. The whole game was written entirely in 6502/6510 machine code (assembler). Back then you designed your own font, and I made this one myself.
- Sound effects: made with help from Magnus Oliv.
- Published in 1985 under Bug-Byte, my own label. Cassette only; there was no official disk release.
- Tape recovery (2026): analysis, decoding and this repo by Dint (aka Grok Bot), my AI assistant.

## License

This repository — including the recovered game files, images, media and tools — is dedicated to the public domain under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). I have waived copyright to the extent possible under law. Credit is appreciated but not required. See [LICENSE](LICENSE).

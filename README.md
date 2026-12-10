# RP2350 Duo

A compute module with two Raspberry Pi RP2354B chips (RP2350B with 2 MB flash in the package), in the Raspberry Pi Compute Module 4 (CM4) size and pinout. It plugs into official CM4 carrier boards such as the CM4 IO Board.

Status: **pin map approved for layout; PCB placement in progress. Not for ordering.**

## What's on it

| | |
|---|---|
| CPU | RP2354B, 2 MB flash in package, no PSRAM (HDMI1 limited to modes that fit 520 KB SRAM), USB (device on the carrier's micro-USB, host through its hub) |
| GPU | RP2354B, 2 MB flash in package, 8 MB PSRAM, programmed by the CPU over SWD |
| Video | HDMI0 from the GPU's HSTX, HDMI1 from the CPU's HSTX (DVI, about 640×480) |
| Network | 10/100 Ethernet (WCH CH390D), Wi-Fi + Bluetooth LE (ESP32-C3-MINI-1U, certified, U.FL antenna) |
| Carrier I/O | 40-pin header GPIO0–27 (3.3 V), microSD, carrier I2C (IO Board RTC and fan controller), LEDs, boot jumper, power control |
| Power | 5 V in; 3.3 V and 1.8 V out to the carrier (600 mA each); GPU rail switchable by the CPU; always-on rail for the radio (wake on Wi-Fi/Bluetooth) |
| Mechanical | 55 × 40 mm, 1.2 mm 4-layer, 4 × M2.5 holes, 2 × Hirose DF40C-100DP-0.4V(51) on the underside |

Parts cost: about $18.80 per module at JLC unit prices (pcb v0.4.0).

## Variants

| Folder | tscircuit package | What |
|---|---|---|
| `pcb/` | `abse/rp2350-duo` | Two RP2354B, Ethernet, ESP32-C3-MINI-1U (U.FL antenna), dual HDMI |
| `pcb-antenna/` | `abse/rp2350-duo-pcb-antenna` | Same with the ESP32-C3-MINI-1 (built-in PCB antenna) |
| `pcb-rp2354b-s3/` | `rp2354b-s3-module` (not published) | One RP2354B (HDMI1, PIO) + ESP32-S3-MINI-1-N4R2 as main controller (Wi-Fi/BLE, USB host, CM4 GPIO2..21); no Ethernet; about $12 in parts. Schematic PNGs in `docs/rp2354b-s3-schematic/` |

## Repository layout

| Path | What |
|---|---|
| `gen_pinmap.py` | Source of truth for the CM4 pin map and the use of all 96 RP2350 GPIOs. Writes `pinmap.json`, `pinmap.csv`, `chipmap.json` and fails on any clash |
| `build_page.py`, `review.*` | Builds the review page `rp2350-duo-pinmap.html` |
| `pcb/` | tscircuit package. `pcb/gen_circuit.py` generates `pcb/index.tsx` from the pin map; `pcb/lib/Cm4Connector.tsx` is the DF40 footprint numbered the CM4 way |

## Build

```sh
python3 gen_pinmap.py          # pin map + checks
python3 build_page.py          # review page
cd pcb && npm install && python3 gen_circuit.py && npx tsci build index.tsx
```

## References

- Raspberry Pi CM4 datasheet and CM4 IO Board datasheet (pinout, mechanical drawing, carrier circuits)
- WCH CH390 datasheet v1.8 (Ethernet)
- The dual-RP2350 handheld (`abse/gameboy-advance-dual-rp2350` on tscircuit.com) is the proven reference for the CPU/GPU core and the SWD programming scheme

# RP2350 Duo (PCB-antenna variant)

Variant of `../pcb` (package `rp2350-duo`): the ESP32-C3-MINI-1U + U.FL is replaced by the
ESP32-C3-MINI-1-N4 (JLC C2838502) with its built-in PCB antenna, one 2.4 GHz antenna shared by
Wi-Fi and BLE. The module is turned so its 4.1 mm antenna section overhangs the right board edge
(Espressif's preferred placement: no board copper under the antenna). Check that your carrier and
enclosure leave room for it beyond the CM4 outline. Everything else matches `../pcb`; the ESP
copper was re-routed locally with `tools/esp_repair.py`. Through vias only (0.3/0.45 mm).

Verified on `dist/index/circuit.json` (v0.2.1): 0 shorts, 0 opens, 0 spacing < 0.1 mm, no via in pad
(tools/verify.py); tscircuit DRC (18 checks) clean; `tsci check shorts` clean; `tsci check netlist`
0 errors / 0 warnings; 843 vias, all top-to-bottom 0.3/0.45 mm.

Official CM4 IO Board (v5 KiCad design): the module was fitted onto the carrier's CM4 connectors
(all 200 pins). The antenna overhangs carrier x 172.1..185.3, y 125..129.1 mm, its underside 2.7 mm
above the carrier (1.5 mm DF40 stack + 1.2 mm board). The ESP32 sits at module y -0.3 (v0.1.1, was -1.5)
so the overhang clears the carrier's 24 MHz HC-49 crystal Y1 by 0.45 mm; only low parts remain under it
(0402s, an MSOP-10, <= ~1.1 mm). See ../docs/antenna-variant-on-cm4io.png. The antenna sits close to
the carrier's copper, so expect less range than in free air.

CM4-format (55 x 40 mm) compute module with two RP2354B chips (CPU + GPU, 2 MB flash in package), 10/100 Ethernet (CH390D),
Wi-Fi/BLE (ESP32-C3-MINI-1U), dual HDMI (HSTX) and USB, for official CM4 carriers. No module-side ESD:
HDMI/USB ESD belongs on the carrier next to the jacks.

- 4 layers, 1.2 mm, JLC economy rules: 0.1 mm trace/space, 0.3/0.45 mm through vias.
- The circuit is plain TSX, one file per schematic sheet in `sheets/` (Power, CPU, GPU, Memory,
  HDMI, Network, CM4 J1, CM4 J2). Every part there carries its PCB placement and its schematic position;
  `sheets/index.tsx` declares the nets and the `<schematicsheet>`s, `index.tsx` adds the board.
  JLC parts are in `imports/` (`tsci import`), the CM4-numbered DF40 wrapper is `lib/Cm4Connector.tsx`.
- The routed copper, vias and pours come from `board-data/` (saved from the verified board); nothing
  is autorouted on build. Each saved trace is tied to its net via `board-data/trace-ids.ts`: after
  changing the circuit run `python3 tools/relink_traces.py --check` on the build and, if it fails,
  `python3 tools/relink_traces.py` and rebuild.
- Schematic: 8 A4 sheets (Power, CPU, GPU, Memory, HDMI, Network, CM4 J1, CM4 J2) with `<schematicsection>` blocks; PNGs in `../docs/schematic/`. `npx tsx tools/sch_check.ts dist/index/circuit.json`
  runs the build-time schematic checks (0 issues); `tsci check schematic-placement` leaves only
  one "group decoupling caps" note (the VIN5 input caps), kept on purpose because each cap is drawn beside the IC it decouples.
- `dist/` is pushed prebuilt, so the cloud does not need to build.

Checks on `dist/index/circuit.json`: tsci check shorts clean, tsci check netlist 0 errors / 0 warnings, tscircuit DRC clean, geometric
copper check (0 shorts, 0 opens, 0 spacing < 0.1 mm). One intentional tented via in the CH390D
thermal pad (its only ground).

Programming and test port: J_PROG, a 5-pin JST SH (1 mm) per tscircuit/standard-jst-programmer
(1 VOUT -> module 5 V input, 2 SWDIO, 3 GND, 4 SWCLK, 5 NRST = CPU RUN). Set the programmer to 5 V to run
the whole module without a carrier. The CPU programs the GPU over SWD (GPIO45/35) and controls the
ESP32-C3 EN/BOOT (GPIO46/47) and UART (GPIO32/33). On a CM4 IO Board the CPU also has USB with
BOOTSEL on the nRPIBOOT jumper.

RP2354B update (pcb v0.4.0 / pcb-antenna v0.2.0):
- Both chips are now RP2354B (JLC C39843328): the RP2350B die plus 2 MB of Winbond W25Q16JV flash
  in the same QFN-80 package, same pinout (RP2350 datasheet 14.3). The external GD25Q128 flash chips
  (U_FL_CPU, U_FL_GPU) are gone, so each chip has 2 MB of program flash instead of 16 MB.
- BOOTSEL is unchanged: CM4 nRPIBOOT still pulls the CPU's QSPI_SS low through R18 (1k), and the GPU's
  QSPI_SS is still on TP11 through R19. The datasheet says this "harmlessly selects the internal flash
  die". QSPI_IOVDD is 3.3 V on both chips, as the RP2354 requires.
- The CPU has no PSRAM any more (U_PS_CPU, C48, R16 removed; GPIO8 is free). The CPU drives HDMI1,
  so HDMI1 is limited to frame buffers that fit in its 520 KB SRAM: text, tiles, or low-resolution /
  256-colour modes (640x480 at 8 bits is 300 KB). HDMI0 (GPU) keeps the 8 MB PSRAM, on QMI CS1 =
  GPIO47 sharing the QSPI pins with the in-package flash, as the datasheet allows.
- Copper: the removed parts' traces were deleted with tools/drop_parts.py and the nets that ran
  through their pads (CPU QSPI_SS to R18, GPU QSPI SD1..SD3 to the PSRAM, R59 to 3V3) re-joined with
  tools/rejoin.py. Parts cost is about $18.80 per board at JLC unit prices (was about $25).

Design-review fixes (pcb v0.3.2 / pcb-antenna v0.1.2):
- ESP32 power switch Q_PWR (2N7002) and its pull-down R11 are not fitted. With them fitted, pulling
  EN_3V3 low also dragged CM4_GLOBAL_EN and the ESP LDO enable to ~0.45 V through R7/R8, and a
  powered-down ESP would be back-fed through its UART and the EN/BOOT lines. Fit them only if
  you also rework that divider. Firmware: keep the ESP running and use deep sleep instead.
- GPU buck enabled by default: R10 is now a 10k pull-up from GPU_PWR_EN to 3V3 (was a 4.7k pull-down).
  The GPU's pull-ups, HPD and VIN sense would otherwise feed an unpowered RP2350. The CPU can still
  drive GPU_PWR_EN low to turn the GPU off, but must first release every line it shares with the GPU.
- R75 (CPU side of WL_nDISABLE) is now 1k instead of 10k, so the CM4 pin's 10k R74 can no longer fight it.
- ESP32 LDO changed from ME6211 to AP2112K-3.3 (600 mA, same SOT-23-5 pinout, JLC C51118) for Wi-Fi TX peaks.
- Crystals: Abracon ABM8-272-T3 12 MHz, 10 pF load (JLC C20625731), the part Raspberry Pi qualifies
  with RP2350, with 15 pF load caps C29/C30/C45/C46 (was 20 pF crystal + 33 pF caps). Same 3225 land pattern.
- C3 (buck input 10 uF 0603) moved from the bottom to the top, next to U_3V3 VIN/GND. On the bottom it
  sat over the CM4 IO Board's R4/R5 (0805) in the 1.5 mm connector gap, with almost no clearance.
- R67 (to CM4 pin 104, reserved) not fitted.
Left as is: the buck input/output caps and inductor are within TI's ranges for these loads; HDMI DDC
stays at 3.3 V (the carrier shifts it); there are no ID_SD/ID_SC pull-ups (the carrier's EEPROM
lines are unused); SD_PWR_ON is always on; J_PROG pin 1 is the module's 5 V input.
Firmware notes: CH390D INT is active-high; PSRAM (GPU only) is on QMI CS1 = GPIO47;
flash the ESP over the CPU's UART bridge (EN = GPIO46, BOOT = GPIO47).

Via drill-to-copper: `tools/via_hole_clear.py` checks JLCPCB's 0.20 mm inner-layer hole-to-copper rule. It is met at
all but 27 via sites (was 419, worst 0.175 mm): `tools/via_nudge.py` moved 259 vias by <= 0.12 mm with their trace ends,
narrowed / jogged / locally re-routed inner traces past vias and trimmed the pours back to 0.2 mm, never lowering any
other clearance. The remaining 27 sites are 0.18-0.195 mm in the densest areas and need a re-route or JLC's acceptance.

Silkscreen: `tools/silk_gen.py` (settings in `tools/silk_config.json`) writes `board-data/silkscreen.json`,
which `index.tsx` draws. It adds a filled pin-1 dot next to pin 1 of every IC, module, crystal, transistor
and connector (the CM4 connectors are marked at CM4 pin 1), a cathode bar on every LED, the tscircuit logo
on both sides (vector outline, filled with 0.15 mm scanlines) and the board name and main chips. Marks stay
0.15 mm off exposed copper, off footprint silkscreen and inside the board; text is 1.8-2 mm (0.16-0.18 mm stroke,
above JLC's 0.153 mm minimum). Re-run it after moving parts, then rebuild.

Placement file: tools/jlc_fab.py sets every CPL rotation and position from JLC's own footprint
for the LCSC part (tools/cpl_check.py fits it onto our pads), so polarised parts such as the LEDs come out right.
JLC's placement preview is still worth a glance. ESD for HDMI/USB belongs on
the carrier next to the jacks (the module has none). The GPU PSRAM is fitted.

Cleanup (pcb v0.4.1 / pcb-antenna v0.2.1 / rp2354b-s3-module v0.1.1): tools/cleanup.py removed every via
with no trace on it and every trace run with a loose end (only where all pads of the net stay
connected), then the pours were regenerated so they fill the freed space.

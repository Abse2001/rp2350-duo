# RP2350 Duo (PCB-antenna variant)

Variant of `../pcb` (package `rp2350-duo`): the ESP32-C3-MINI-1U + U.FL is replaced by the
ESP32-C3-MINI-1-N4 (JLC C2838502) with its built-in PCB antenna, one 2.4 GHz antenna shared by
Wi-Fi and BLE. The module is turned so its 4.1 mm antenna section overhangs the right board edge
(Espressif's preferred placement: no board copper under the antenna). Check that your carrier and
enclosure leave room for it beyond the CM4 outline. Everything else matches `../pcb`; the ESP
copper was re-routed locally with `tools/esp_repair.py`. Through vias only (0.3/0.45 mm).

Verified on `dist/index/circuit.json`: 0 shorts, 0 opens, 0 spacing < 0.1 mm, no via in pad
(tools/verify.py); tscircuit DRC (18 checks) clean; `tsci check shorts` clean; `tsci check netlist`
0 errors / 0 warnings; 887 vias, all top-to-bottom 0.3/0.45 mm.

CM4-format (55 x 40 mm) compute module with two RP2350B chips (CPU + GPU), 10/100 Ethernet (CH390D),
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
  three "group decoupling caps" notes, kept on purpose because each cap is drawn beside the IC it decouples.
- `dist/` is pushed prebuilt, so the cloud does not need to build.

Checks on `dist/index/circuit.json`: tsci check shorts clean, tsci check netlist 0 errors / 0 warnings, tscircuit DRC clean, geometric
copper check (0 shorts, 0 opens, 0 spacing < 0.1 mm). One intentional tented via in the CH390D
thermal pad (its only ground).

Programming and test port: J_PROG, a 5-pin JST SH (1 mm) per tscircuit/standard-jst-programmer
(1 VOUT -> module 5 V input, 2 SWDIO, 3 GND, 4 SWCLK, 5 NRST = CPU RUN). Set the programmer to 5 V to run
the whole module without a carrier. The CPU programs the GPU over SWD (GPIO45/35) and controls the
ESP32-C3 EN/BOOT (GPIO46/47) and UART (GPIO32/33). On a CM4 IO Board the CPU also has USB with
BOOTSEL on the nRPIBOOT jumper.

Before ordering: confirm part rotations in JLC's placement preview. ESD for HDMI/USB belongs on
the carrier next to the jacks (the module has none). GPU flash/PSRAM are fitted (about $5.54 more per board than the
previous do-not-place build).

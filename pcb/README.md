# RP2350 Duo

CM4-format (55 x 40 mm) compute module with two RP2350B chips (CPU + GPU), 10/100 Ethernet (CH390D),
Wi-Fi/BLE (ESP32-C3-MINI-1U), dual HDMI (HSTX) and USB, for official CM4 carriers. No module-side ESD:
HDMI/USB ESD belongs on the carrier next to the jacks.

- 4 layers, 1.2 mm, JLC economy rules: 0.1 mm trace/space, 0.3/0.45 mm through vias.
- Parts and placement come from `index.tsx` / `imports/` / `lib/`; the routed copper, vias and pours
  come from `board-data/` (saved from the verified board). Nothing is autorouted on build.
- `dist/` is pushed prebuilt, so the cloud does not need to build.

Checks on `dist/index/circuit.json`: tsci check shorts clean, tscircuit DRC clean, geometric
copper check (0 shorts, 0 opens, 0 spacing < 0.1 mm). One intentional tented via in the CH390D
thermal pad (its only ground).

Programming and test port: J_PROG, a 5-pin JST SH (1 mm) per tscircuit/standard-jst-programmer
(1 VOUT -> module 5 V input, 2 SWDIO, 3 GND, 4 SWCLK, 5 NRST = CPU RUN). Set the programmer to 5 V to run
the whole module without a carrier. The CPU programs the GPU over SWD (GPIO45/35) and controls the
ESP32-C3 EN/BOOT (GPIO46/47) and UART (GPIO32/33). On a CM4 IO Board the CPU also has USB with
BOOTSEL on the nRPIBOOT jumper.

Before ordering: confirm part rotations in JLC's placement preview. ESD for HDMI/USB belongs on
the carrier next to the jacks (the module has none). GPU flash/PSRAM are do-not-place to keep the
parts cost under $20.

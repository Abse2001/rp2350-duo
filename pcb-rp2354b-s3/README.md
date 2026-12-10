# RP2354B + ESP32-S3 module (rp2354b-s3-module)

CM4-format (55 x 40 mm) compute module for the USB-PD CM4 carrier (MustafaMulla29/usb-pd-cm4-carrier)
and other CM4 carriers. It is a cut-down `../pcb-antenna`: one RP2354B, no GPU, no Ethernet. An
ESP32-S3-MINI-1-N4R2 is the main controller.

| | |
|---|---|
| Main controller | ESP32-S3-MINI-1-N4R2 (JLC C3013941): 2 x 240 MHz, 4 MB flash, 2 MB PSRAM |
| Wi-Fi / Bluetooth | Wi-Fi 4 (2.4 GHz) + BLE 5 on the module's PCB antenna, one antenna shared |
| USB | S3 native USB (full speed, 12 Mbit/s) on CM4 pins 103/105: host for the carrier's hub (motor controllers, USB camera), device for flashing from a PC |
| Co-processor | RP2354B (JLC C39843328): 2 x 150 MHz, PIO, 2 MB flash in package, no PSRAM |
| Video | HDMI1 from the RP2354B's HSTX (DVI). Frame buffers must fit its 520 KB SRAM (e.g. 640x480 at 8 bits). HDMI0 is not used. |
| Carrier I/O | CM4 GPIO2..21 on the S3; GPIO22..27, the SD card lines, I2C0 (CM4 pins 80/82) and GPIO_VREF sense on the RP2354B |
| Power | 5 V in; one 3 A buck (TPS563201) makes 3.3 V for both chips and the carrier (CM4 pins 84/86). No 1.8 V output (CM4 pins 88/90 open). |
| Board | 4 layers, 1.2 mm, JLC economy: 0.1/0.1 mm, 0.3/0.45 mm through vias only, no via in pad |
| Parts | about $12.03 per board at JLC unit prices (26 BOM lines, 73 placements, 9 extended parts) |

## Antenna

The S3 module sits on the left edge with its antenna section flush with the board edge,
inside the 55 x 40 mm outline (nothing overhangs). The keep-out x -27.5..-22.2, y -7.7..8.7 mm
(antenna area + 0.5 mm) has no copper on any layer. `tools/keepout_check.py` checks this (0 violations).

## Signal map

| S3 pin | Net / CM4 pin | | S3 pin | Net / CM4 pin |
|---|---|---|---|---|
| EN | CM4_RUN_PG (pin 92), 1 uF C61 | | IO13..IO18 | CM4 GPIO2..GPIO7 |
| IO0 | CM4_nRPIBOOT (pin 93) | | IO21, IO47, IO33, IO34, IO48 | CM4 GPIO8..GPIO12 |
| IO19 / IO20 | USB D- / D+ (pins 103 / 105) | | IO35 | CM4 GPIO13 |
| IO9 | USB_OTG_ID (pin 101, also on RP2354B GPIO44) | | TXD0 / RXD0 | CM4 GPIO14 / GPIO15 (console UART) |
| IO1..IO4 | LINK_D0..D3 to RP2354B GPIO20..23 | | IO36..IO41 | CM4 GPIO16..GPIO21 |
| IO5 / IO6 | LINK_STB / LINK_RDY to RP2354B GPIO24 / 25 | | IO10, IO11, IO12, IO42, IO45, IO46 | free (IO26 is the PSRAM chip select) |
| IO7 / IO8 | RP2354B SWCLK / SWDIO (also on J_PROG) | | | |

- LINK: the six lines that used to join the two RP2350s now link the S3 and the RP2354B. SPI is
  SCK, MOSI, MISO, CS plus a ready line; both chips can put any function on any of these pins.
- Flashing: hold BOOT on the carrier (CM4 nRPIBOOT) and connect a PC to the carrier's PC socket. The
  S3 starts in its USB download mode. The same pin also pulls the RP2354B's QSPI_SS low through R18,
  so it enters BOOTSEL too; reset afterwards. The S3 programs the RP2354B over SWD (IO7/IO8); the JST SH
  port J_PROG still gives direct SWD access.
- Reset: the carrier's RESET (CM4 RUN_PG) resets both chips.
- Activity LED (CM4 pin 21): Q_ACT follows the module's status LED D1 (RP2354B GPIO11).
- For the USB-PD carrier, firmware must drive the port enables (GPIO9, 10, 11, 17, 22, 27),
  PORT_ARM (GPIO13), HUB_RESET_N (GPIO5), and must kick the supervisor watchdog on GPIO19. The S3
  owns these lines except GPIO22 and GPIO27, which are on the RP2354B.

## Limits

- USB is full speed (12 Mbit/s) shared by every port of the carrier's hub. A USB camera works only if
  it streams at full speed (Arducam OV5648 UVC: not documented; best case about 640x480 MJPEG at
  10-20 fps through Espressif's UVC host driver).
- No Ethernet, no PCIe, no CSI/DSI, no 1.8 V output, no HDMI0. The radio-disable pins
  (WL_nDISABLE / BT_nDISABLE) and the HAT ID EEPROM pins are not connected.

## Build and checks

Same layout as `../pcb`: TSX per schematic sheet in `sheets/` (Power, CPU, ESP32-S3, HDMI1,
CM4 J1, CM4 J2). The saved copper lives in `board-data/`. The copper came from `../pcb-antenna`:
removed parts and dead nets were stripped (`tools/drop_parts.py`), copper clashing with the new parts
or the keep-out was cleared (`tools/clear_new.py`), and the S3 was connected with the local router
(`tools/conn_jobs.py` + `tools/rejoin.py`). The pours were then regenerated with the keep-out cut out
(`tools/bd_to_fan.py` + `tools/inject_s3.ts` + `tools/prune_pours.py`).

Verified on `dist/index/circuit.json` (v0.1.2):
- `tools/verify.py`: 0 shorts, 0 open nets, 0 spacing < 0.1 mm, 0 via in pad
- `tools/keepout_check.py`: 0 copper in the antenna keep-out
- tscircuit DRC (`tools/drc.ts`, 18 checks): all 0
- `tools/relink_traces.py --check`: 0 wrong trace ids
- `tsci check shorts` clean; `tsci check netlist` 0 errors / 0 warnings; `tsci check schematic-placement` clean;
  `tools/sch_check.ts` 0
- `tools/check_place.py` (carrier connector zones, standoffs): OK
- 527 vias, all top-to-bottom 0.3/0.45 mm
- `tools/via_hole_clear.py`: drill-to-copper on the inner layers (JLCPCB 0.20 mm rule) is >= 0.20 mm at all but
  11 via sites (was 206, worst 0.175 mm). `tools/via_nudge.py` moved 135 vias by <= 0.12 mm with their trace ends,
  narrowed / jogged / locally re-routed inner traces past vias and trimmed the pours back to 0.2 mm; it never
  lowers any other clearance. The remaining 11 sites are 0.18-0.195 mm (dense spots between the RP2354B and the
  connectors) and need either a re-route or JLC's acceptance.
- every placed part has a 3D model, none are do-not-place

Silkscreen: `tools/silk_gen.py` (settings in `tools/silk_config.json`) writes `board-data/silkscreen.json`,
which `index.tsx` draws. It adds a filled pin-1 dot next to pin 1 of every IC, module, crystal, transistor
and connector (the CM4 connectors are marked at CM4 pin 1), a cathode bar on every LED, the tscircuit logo
on both sides (vector outline, filled with 0.15 mm scanlines) and the board name and main chips. Marks stay
0.15 mm off exposed copper, off footprint silkscreen and inside the board; text is 1.8-2 mm (0.16-0.18 mm stroke,
above JLC's 0.153 mm minimum). Re-run it after moving parts, then rebuild.

Placement file: tools/jlc_fab.py sets every CPL rotation and position from JLC's own footprint
for the LCSC part (tools/cpl_check.py fits it onto our pads), so polarised parts such as the LEDs come out right.
JLC's placement preview is still worth a glance. Not tested on hardware.

Cleanup (pcb v0.4.1 / pcb-antenna v0.2.1 / rp2354b-s3-module v0.1.1): tools/cleanup.py removed every via
with no trace on it and every trace run with a loose end (only where all pads of the net stay
connected), then the pours were regenerated so they fill the freed space.

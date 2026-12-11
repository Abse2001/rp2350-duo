# RP2354B + ESP32-S3 module and RP2350 Duo (PCB antenna): JLCPCB panel

One 127 x 54 mm, 4-layer, 1.2 mm panel that carries both boards, so they can be fabricated and assembled in a
single JLCPCB order. It is built with tscircuit's `<panel>` component.

| Position | Board | Package | Source |
| --- | --- | --- | --- |
| Left (centre x = -29 mm) | RP2354B + ESP32-S3 CM4-format module | `rp2354b-s3-module` v0.1.2 | `../pcb-rp2354b-s3` |
| Right (centre x = +29 mm) | RP2350 Duo, PCB-antenna variant | `rp2350-duo-pcb-antenna` v0.2.2 | `../pcb-antenna` |

**The boards are not changed.** `tools/sync_boards.sh` copies each board's `index.tsx`, `sheets/`, `imports/`,
`lib/` and `board-data/` (saved traces, vias, pours, silkscreen) into `s3/` and `antenna/`. Nothing is
re-routed or moved. Checked on the exported Gerbers against each board's own `fab/gerbers.zip` (shifted by
the board's position): paste and silkscreen are identical; on copper and mask the only differences are the
mouse-bite holes at the tabs.

## Panel

- 1 x 2 grid, 3 mm routed gap between the boards, 7 mm edge padding (2 mm routing slot + 5 mm rail).
- 5 mm tabs with mouse bites: on the top and bottom edges at 4.2 / 4.5 mm from the left and 6 mm from the right
  board edge (clear of the CM4 connectors), on the left and right edges at y = +-14 mm (clear of both antennas).
  At these spots no trace, via or pad comes within 0.9 mm of the board edge. The 0.9 mm bite holes are centred
  on the board edge, so they clip at most 0.15 mm of the edge copper pours (the pours stop 0.3 mm inside the edge).
- The antenna board's ESP32-C3 antenna overhangs its right edge by 4.35 mm and sits over the right rail
  (nothing on the rail there).
- Rails: fiducials FID1-FID3 (top) and FID4-FID6 (bottom), 1 mm pads with 2 mm mask openings, and four
  1.152 mm non-plated tooling holes in the corners.

## Order files (`fab/`)

Upload `gerbers.zip` as the PCB, then `bom.csv` and `cpl.csv` in the assembly step. The zip holds only
Gerbers and drills: the BOM / CPL that `tsci export` puts in it have unprefixed, repeated designators and
unverified rotations, so they are removed.

| File | What |
| --- | --- |
| `gerbers.zip` | Panel Gerbers and drills only (`tsci export`, then `tools/fiducial_mask.py`, `tools/merge_edge_cuts.py` and `tools/strip_gerber_zip.py`) |
| `bom.csv` | Both boards' JLC BOMs merged per LCSC part; designators prefixed `S3_` / `ANT_` |
| `cpl.csv` | Both boards' verified placement files (rotations fitted to JLC's footprints), shifted to the panel and prefixed |

JLCPCB settings: 4 layers, 1.2 mm FR4, panel by customer, 2 different designs in the panel, assembly on both
sides. Each board's own checks are in its README (verify, DRC, keep-out, netlist); the open items there still
apply: 11 / 27 via sites at 0.18-0.195 mm against JLC's 0.20 mm inner-layer drill-to-copper rule. The
antenna board's crystal traces `GPU_XTAL_OUT` (10.8 mm) and `ETH_XI` (11.2 mm) exceed the 10 mm length
limit set in its schematic; the standalone build does not run that check, the panel build reports it.

## Rebuild

```
tools/sync_boards.sh                 # copy the boards, shift the pours (see below)
tsci build index.tsx
python3 tools/relink_panel.py        # tie the saved copper to each board's own nets; rebuild if it changed ids
tsci export dist/index/circuit.json -f gerbers -o fab/gerbers.zip
python3 tools/fiducial_mask.py dist/index/circuit.json fab/gerbers.zip
python3 tools/merge_edge_cuts.py dist/index/circuit.json fab/gerbers.zip
python3 tools/strip_gerber_zip.py fab/gerbers.zip     # drop tsci's own bom.csv / pick_and_place.csv
python3 tools/panel_fab.py           # fab/bom.csv, fab/cpl.csv
```

Workarounds for current tscircuit behaviour, each a pure bookkeeping step:
- `tools/shift_pours.py` (run by `sync_boards.sh`): a `<copperpour outline>` inside a board in a panel is not
  moved with its board, so each copy's pour outlines are translated by the board's panel offset.
- `tools/relink_panel.py`: saved traces name their net by `source_trace_id`, and the panel numbers source traces
  across both boards; the ids are re-pointed at each board's own traces.
- `tools/fiducial_mask.py`: panel fiducials are exported covered with solder mask; the openings are added.
- `tools/merge_edge_cuts.py`: the routed slots are overlapping cutouts (at every board corner and between the
  boards) and circuit-json-to-gerber writes each as its own closed loop, so Edge_Cuts has intersecting contours
  and an even-odd viewer (JLCPCB's) shows the board corners as not cut. The cutouts are merged into one closed
  contour per routed channel (24 cutouts -> 13 contours).

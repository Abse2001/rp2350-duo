// JLCPCB order panel: rp2354b-s3-module (left) + rp2350-duo-pcb-antenna (right), one 4-layer 1.2 mm panel.
// Both boards are copied unchanged from ../pcb-rp2354b-s3 and ../pcb-antenna by tools/sync_boards.sh
// (same TSX, sheets, footprints and saved copper: nothing is re-routed or moved inside a board).
//
// Layout: 1 x 2 grid, 3 mm routed gap, 7 mm edge padding = 2 mm routing slot + 5 mm rail (JLC SMT rails).
// Panel 127 x 54 mm; board centres at x = -29 / +29 mm. The antenna board's ESP32-C3 antenna overhangs its
// right edge by 4.35 mm (to x = 60.85 mm) and sits over the right rail.
// Tabs (5 mm, mouse bites) are placed where no trace, via or pad comes within 0.9 mm of the board edge on
// either board: away from the CM4 connectors and both antennas. The bites are 0.9 mm holes centred on the
// edge, so they clip at most 0.15 mm of the edge copper pours (which stop 0.3 mm inside the edge).
// Rails: three 1 mm fiducials per side and four 1.152 mm non-plated tooling holes (JLCPCB assembly convention).
// tscircuit exports panel fiducials covered by solder mask; tools/fiducial_mask.py opens them in the Gerbers.
import S3Module from "./s3/index"
import DuoAntenna from "./antenna/index"

const RAIL_Y = 24.5 // centre of the top / bottom rails
const RAIL_X = 61 // centre of the left / right rails

export default () => (
  <panel
    layoutMode="grid"
    row={1}
    col={2}
    boardGap="3mm"
    panelizationMethod="tab-routing"
    mouseBites
    tabWidth="2mm"
    tabLength="5mm"
    edgePadding="7mm"
  >
    <S3Module />
    <DuoAntenna />

    <paneltab boardEdge="top" centerOffsetFromBoardLeftEdge="4.2mm" />
    <paneltab boardEdge="top" centerOffsetFromBoardRightEdge="6mm" />
    <paneltab boardEdge="bottom" centerOffsetFromBoardLeftEdge="4.5mm" />
    <paneltab boardEdge="bottom" centerOffsetFromBoardRightEdge="6mm" />
    <paneltab boardEdge="left" centerOffsetFromBoardTopEdge="6mm" />
    <paneltab boardEdge="left" centerOffsetFromBoardBottomEdge="6mm" />
    <paneltab boardEdge="right" centerOffsetFromBoardTopEdge="6mm" />
    <paneltab boardEdge="right" centerOffsetFromBoardBottomEdge="6mm" />

    <fiducial name="FID1" pcbX={-45} pcbY={RAIL_Y} padDiameter="1mm" soldermaskPullback="0.5mm" />
    <fiducial name="FID2" pcbX={45} pcbY={RAIL_Y} padDiameter="1mm" soldermaskPullback="0.5mm" />
    <fiducial name="FID3" pcbX={-45} pcbY={-RAIL_Y} padDiameter="1mm" soldermaskPullback="0.5mm" />
    {/* bottom side (both boards carry parts on both sides) */}
    <fiducial name="FID4" layer="bottom" pcbX={-45} pcbY={RAIL_Y} padDiameter="1mm" soldermaskPullback="0.5mm" />
    <fiducial name="FID5" layer="bottom" pcbX={45} pcbY={RAIL_Y} padDiameter="1mm" soldermaskPullback="0.5mm" />
    <fiducial name="FID6" layer="bottom" pcbX={45} pcbY={-RAIL_Y} padDiameter="1mm" soldermaskPullback="0.5mm" />
    <hole name="TH1" pcbX={-RAIL_X} pcbY={RAIL_Y} diameter="1.152mm" />
    <hole name="TH2" pcbX={RAIL_X} pcbY={RAIL_Y} diameter="1.152mm" />
    <hole name="TH3" pcbX={-RAIL_X} pcbY={-RAIL_Y} diameter="1.152mm" />
    <hole name="TH4" pcbX={RAIL_X} pcbY={-RAIL_Y} diameter="1.152mm" />
  </panel>
)

// RP2350 Duo: CM4-format compute module with two RP2350B (CPU + GPU), CH390D Ethernet,
// ESP32-C3 Wi-Fi/BLE and dual HDMI over HSTX.
// VARIANT: ESP32-C3-MINI-1 with its built-in PCB antenna (one 2.4 GHz antenna for Wi-Fi + BLE)
// instead of the -1U with a U.FL connector. The antenna sits at the right board edge over a
// copper keep-out on all four layers. 55 x 40 mm, 4 layers, JLC economy rules.
//
// The circuit is written per schematic sheet in sheets/*.tsx (each part carries its PCB
// placement and its schematic position). The routed copper, vias and pours come from
// board-data/ (exported from the verified routing); nothing is autorouted. Each saved trace is
// tied to its net through board-data/trace-ids.ts (check with tools/relink_traces.py --check).
import data from "./board-data"
import { TRACE_ID } from "./board-data/trace-ids"
import { Nets, SchematicSheets } from "./sheets"

/** copper keep-out under the ESP32-C3-MINI-1 PCB antenna (board x 13.6..27.5, y 5.4..9.85) */
export const ANTENNA_KEEPOUT = { x: 20.55, y: 7.625, width: 13.9, height: 4.45 }

export default () => (
  <board
    width="55.0mm"
    height="40.0mm"
    layers={4}
    thickness="1.2mm"
    title="RP2350 Duo CM4-format compute module"
    routingDisabled
    doubleSidedAssembly
    fabricatorPreset="jlcpcb_economy"
    minTraceWidth="0.1mm"
    nominalTraceWidth="0.127mm"
    minViaHoleDiameter="0.3mm"
    minViaPadDiameter="0.45mm"
    isViaInPadAllowed
  >
    <Nets />
    <SchematicSheets />

    {/* ESP32-C3-MINI-1 antenna: no copper on any layer (module antenna section, board x 13.9..27.4,
        y 5.4..9.5, plus 0.3 mm margin on the inner sides, out to the board edge) */}
    <keepout
      shape="rect"
      pcbX={ANTENNA_KEEPOUT.x}
      pcbY={ANTENNA_KEEPOUT.y}
      width={ANTENNA_KEEPOUT.width}
      height={ANTENNA_KEEPOUT.height}
      layers={["top", "inner1", "inner2", "bottom"]}
      excludeRefs={[".U_WIFI"]}
    />

    {/* saved copper (board coordinates) */}
    {data.traces.map((t: any, i: number) => (
      <pcbtrace key={`t${i}`} route={t.route} source_trace_id={TRACE_ID[t.net]} />
    ))}
    {data.vias.map((v: any, i: number) => (
      <via key={`v${i}`} pcbX={v.x} pcbY={v.y} fromLayer="top" toLayer="bottom" holeDiameter={v.hole} outerDiameter={v.d} connectsTo={`net.${v.net}`} />
    ))}
    {data.pours.map((p: any, i: number) => (
      <copperpour key={`p${i}`} connectsTo={`net.${p.net}`} layer={p.layer} outline={p.outline} clearance={0} />
    ))}
  </board>
)

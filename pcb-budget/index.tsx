// RP2354 + ESP32-S3 budget module: CM4-format (55 x 40 mm) compute module with one RP2354B
// (2 MB flash in package; HDMI1 over HSTX, PIO) and an ESP32-S3-MINI-1-N4R2 as the main controller
// (Wi-Fi + BLE on its built-in PCB antenna at the left board edge, USB host to the carrier, CM4 GPIO2..21).
// 4 layers, JLC economy rules, through vias only.
//
// The circuit is written per schematic sheet in sheets/*.tsx (each part carries its PCB
// placement and its schematic position). The routed copper, vias and pours come from
// board-data/ (exported from the verified routing); nothing is autorouted. Each saved trace is
// tied to its net through board-data/trace-ids.ts (check with tools/relink_traces.py --check).
import data from "./board-data"
import { TRACE_ID } from "./board-data/trace-ids"
import { Nets, SchematicSheets } from "./sheets"


export default () => (
  <board
    width="55.0mm"
    height="40.0mm"
    layers={4}
    thickness="1.2mm"
    title="RP2354 + ESP32-S3 budget CM4-format module"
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

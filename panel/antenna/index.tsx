// RP2350 Duo: CM4-format compute module with two RP2354B (CPU + GPU, 2 MB flash in package), CH390D Ethernet,
// ESP32-C3 Wi-Fi/BLE and dual HDMI over HSTX.
// VARIANT: ESP32-C3-MINI-1 with its built-in PCB antenna (one 2.4 GHz antenna for Wi-Fi + BLE)
// instead of the -1U with a U.FL connector. The module is turned so its 4.1 mm antenna section
// overhangs the right board edge (Espressif's preferred placement: no board under the antenna). 55 x 40 mm, 4 layers, JLC economy rules.
//
// The circuit is written per schematic sheet in sheets/*.tsx (each part carries its PCB
// placement and its schematic position). The routed copper, vias and pours come from
// board-data/ (exported from the verified routing); nothing is autorouted. Each saved trace is
// tied to its net through board-data/trace-ids.ts (check with tools/relink_traces.py --check).
import data from "./board-data"
import { TRACE_ID } from "./board-data/trace-ids"
import { Nets, SchematicSheets } from "./sheets"
// Board-level silkscreen (tools/silk_gen.py): pin-1 / polarity marks, tscircuit logo and board info.
import silk from "./board-data/silkscreen.json"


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

    {/* board-level silkscreen (board coordinates) */}
    {(silk.paths as any[]).map((p, i) => (
      <silkscreenpath key={`sp${i}`} layer={p.layer} strokeWidth={p.w} route={p.route.map(([x, y]: number[]) => ({ x, y }))} />
    ))}
    {(silk.texts as any[]).map((t, i) => (
      <silkscreentext key={`st${i}`} layer={t.layer} pcbX={t.x} pcbY={t.y} fontSize={t.size} text={t.text} anchorAlignment="center" />
    ))}
    {(silk.circles as any[]).map((c, i) => (
      <silkscreencircle key={`sc${i}`} layer={c.layer} pcbX={c.x} pcbY={c.y} radius={c.r} strokeWidth={c.w} />
    ))}
  </board>
)

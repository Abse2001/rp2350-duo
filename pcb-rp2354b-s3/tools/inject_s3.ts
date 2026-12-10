// Plan B: put fanout + autorouter copper straight into the unrouted circuit.json,
// then recompute the copper pours with tscircuit's pour solver (same settings as core).
//
// RP2354B + ESP32-S3 board variant of inject.ts (regions below). Usage: npx tsx tools/inject_s3.ts dist/index/circuit.json route/fanout_paths.json route/out.json route/srj_fan.json out/circuit.json
import fs from "node:fs"
import path from "node:path"
import {
  CopperPourPipelineSolver,
  convertCircuitJsonToInputProblem,
  initializeManifoldGeometry,
} from "@tscircuit/copper-pour-solver"

const [inCj, fanFile, outFile, srjFanFile, dest] = process.argv.slice(2)
const cj: any[] = JSON.parse(fs.readFileSync(inCj, "utf8")).filter(
  (e: any) => !["pcb_trace", "pcb_via", "pcb_copper_pour", "pcb_copper_pour_isolated_warning"].includes(e.type),
)
const fan: any[] = JSON.parse(fs.readFileSync(fanFile, "utf8"))
const routed: any = fs.existsSync(outFile) ? JSON.parse(fs.readFileSync(outFile, "utf8")) : { traces: [] }

const VIA = { outer_diameter: 0.45, hole_diameter: 0.3 }
const PM = Number(process.env.POUR_MARGIN ?? 0.2)
const ALL = ["top", "inner1", "inner2", "bottom"]
let tn = 0, vn = 0
const seenVia = new Set<string>()
const placedVias: { x: number; y: number }[] = []

const keyOf = new Map<string, any>()
for (const e of cj) if ((e.type === "source_net" || e.type === "source_trace") && e.subcircuit_connectivity_map_key)
  keyOf.set(e.source_net_id ?? e.source_trace_id, { subcircuit_connectivity_map_key: e.subcircuit_connectivity_map_key, subcircuit_id: e.subcircuit_id })
// one source_trace per net so tscircuit's connectivity map puts our copper on that net
const srcTraceOf = new Map<string, string>()
for (const e of cj) if (e.type === "source_trace") {
  if (!srcTraceOf.has(e.source_trace_id)) srcTraceOf.set(e.source_trace_id, e.source_trace_id)
  for (const n of e.connected_source_net_ids ?? []) if (!srcTraceOf.has(n)) srcTraceOf.set(n, e.source_trace_id)
}
let unkeyed = 0
function addRoute(route: any[], tag: string, conn?: string) {
  const id = `pcb_trace_${tag}_${tn++}`
  const base = (conn ?? "").split("_mst")[0]
  const netKey = keyOf.get(base) ?? {}
  if (!keyOf.has(base)) unkeyed++
  const clean: any[] = []
  for (let p of route) {
    if (p.route_type === "wire") {
      clean.push({ route_type: "wire", x: p.x, y: p.y, width: p.width ?? 0.127, layer: p.layer })
    } else if (p.route_type === "via") {
      // a layer change made through an existing via (grid-snapped) reuses that via
      for (const v of placedVias) if (Math.hypot(v.x - p.x, v.y - p.y) < 0.06) { p = { ...p, x: v.x, y: v.y }; break }
      clean.push({ route_type: "via", x: p.x, y: p.y, from_layer: p.from_layer, to_layer: p.to_layer })
      const key = `${p.x.toFixed(4)},${p.y.toFixed(4)}`
      if (!placedVias.some((v) => v.x === p.x && v.y === p.y)) placedVias.push({ x: p.x, y: p.y })
      if (!seenVia.has(key)) {
        seenVia.add(key)
        cj.push({ type: "pcb_via", pcb_via_id: `pcb_via_${vn++}`, x: p.x, y: p.y, ...VIA, layers: ALL, pcb_trace_id: id, ...netKey })
      }
    }
  }
  // a pcb_trace needs at least two wire points; a lone via (via in pad) is just the via
  if (clean.filter((p) => p.route_type === "wire").length >= 2) {
    const st = srcTraceOf.get(base)
    cj.push({ type: "pcb_trace", pcb_trace_id: id, route: clean, ...netKey, ...(st ? { source_trace_id: st } : {}) })
  }
}

for (const f of fan) addRoute(f.route, "fan", f.connection)
for (const t of routed.traces ?? []) addRoute(t.route, "ar", t.connection_name)

// ---- copper pours (same parameters core uses: clearance 0.2 mm)
const board = cj.find((e) => e.type === "pcb_board")
const { width, height, center } = board
const outline = [
  { x: center.x - width / 2, y: center.y - height / 2 },
  { x: center.x + width / 2, y: center.y - height / 2 },
  { x: center.x + width / 2, y: center.y + height / 2 },
  { x: center.x - width / 2, y: center.y + height / 2 },
]
const sourceNetOf = (name: string) => cj.find((e) => e.type === "source_net" && e.name === name)?.source_net_id
// this board: inner2 is one V3V3 band (no GPU island); every region has the antenna keep-out
// (env KEEPOUT=x0,y0,x1,y1 at the left board edge) cut out on all layers
const [kx0, ky0, kx1, ky1] = (process.env.KEEPOUT ?? "-27.5,-7.7,-22.2,8.7").split(",").map(Number)
const band = 12.8
const xmin = -width / 2, xmax = width / 2, ymin = -height / 2, ymax = height / 2
const notch = (x0: number) => [[x0, ky1], [kx1, ky1], [kx1, ky0], [x0, ky0]]
const boardKo = [[xmin, ymin], [xmax, ymin], [xmax, ymax], [xmin, ymax], ...notch(xmin)].map(([x, y]) => ({ x, y }))
const v3 = [[xmin + 0.3, -band], [xmax - 0.3, -band], [xmax - 0.3, band], [xmin + 0.3, band], ...notch(xmin + 0.3)].map(([x, y]) => ({ x, y }))
void kx0
const regions = [
  { layer: "inner1", net: "GND", outline: boardKo },
  { layer: "top", net: "GND", outline: boardKo },
  { layer: "bottom", net: "GND", outline: boardKo },
  { layer: "inner2", net: "V3V3", outline: v3 },
].map((r) => ({
  pcb_board_id: board.pcb_board_id, layer: r.layer, source_net_id: sourceNetOf(r.net),
  pad_margin: PM, trace_margin: PM, pour_margin: PM, board_edge_margin: 0.3, cutout_margin: 0.3, outline: r.outline,
}))
await initializeManifoldGeometry()
const problem = convertCircuitJsonToInputProblem(cj as any, regions as any)
const solver: any = new CopperPourPipelineSolver(problem)
const { brep_shapes_by_region } = solver.getOutput()
let pn = 0
regions.forEach((r, i) => {
  for (const brep of brep_shapes_by_region[i] ?? []) {
    cj.push({ type: "pcb_copper_pour", pcb_copper_pour_id: `pcb_copper_pour_${pn++}`, shape: "brep", layer: r.layer,
      brep_shape: brep, source_net_id: r.source_net_id, covered_with_solder_mask: false })
  }
})
fs.mkdirSync(path.dirname(dest), { recursive: true })
fs.writeFileSync(dest, JSON.stringify(cj))
console.log(`traces ${tn}, vias ${vn}, pours ${pn}, without net key ${unkeyed}`)

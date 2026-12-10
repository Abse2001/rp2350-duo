// Render a circuit.json to PCB SVG (all layers) for progress snapshots.
import fs from "node:fs"
import { convertCircuitJsonToPcbSvg } from "circuit-to-svg"
const [inF, outF] = process.argv.slice(2)
const cj = JSON.parse(fs.readFileSync(inF, "utf8"))
fs.writeFileSync(outF, convertCircuitJsonToPcbSvg(cj, { width: 2200, height: 1600 } as any))

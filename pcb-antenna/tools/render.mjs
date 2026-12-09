// Render dist/index/circuit.json to PCB SVG/PNG (top & bottom views).
import fs from "node:fs"
import { convertCircuitJsonToPcbSvg } from "circuit-to-svg"
const [,, inFile = "dist/index/circuit.json", outPrefix = "/tmp/pcb"] = process.argv
const cj = JSON.parse(fs.readFileSync(inFile, "utf8"))
for (const layer of ["top", "bottom"]) {
  try {
    const svg = convertCircuitJsonToPcbSvg(cj, { width: 2200, height: 1600, layer })
    fs.writeFileSync(`${outPrefix}-${layer}.svg`, svg)
  } catch (e) { console.error(layer, e.message) }
}
console.log("ok")

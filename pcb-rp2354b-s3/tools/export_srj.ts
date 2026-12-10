// Export the SimpleRouteJson (autorouter input) from an unrouted circuit.json.
import fs from "node:fs"
import { getSimpleRouteJsonFromCircuitJson } from "@tscircuit/core"
const [inFile = "dist/index/circuit.json", outFile = "route/srj.json"] = process.argv.slice(2)
const circuitJson = JSON.parse(fs.readFileSync(inFile, "utf8"))
const res: any = getSimpleRouteJsonFromCircuitJson({
  circuitJson, minTraceWidth: 0.1, nominalTraceWidth: 0.127, minViaHoleDiameter: 0.3, minViaPadDiameter: 0.45,
  minTraceToPadEdgeClearance: 0.1, minPadEdgeToPadEdgeClearance: 0.1, minBoardEdgeClearance: 0.2,
})
const srj = res.simpleRouteJson ?? res
fs.mkdirSync("route", { recursive: true })
fs.writeFileSync(outFile, JSON.stringify(srj))
console.log(Object.keys(res), "connections:", srj.connections?.length, "obstacles:", srj.obstacles?.length, "layers:", srj.layerCount)

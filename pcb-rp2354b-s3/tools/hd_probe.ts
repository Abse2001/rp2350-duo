// Run pipeline to highDensityRouteSolver, then describe the HD sub-solver structure.
import fs from "node:fs"
import * as AR from "@tscircuit/capacity-autorouter"
const srj = JSON.parse(fs.readFileSync(process.argv[2] ?? "route/srj_fan_v6.json", "utf8"))
const s: any = new (AR as any).AutoroutingPipelineSolver(srj, {})
while (!s.solved && !s.failed) {
  const name = s.pipelineDef?.[s.currentPipelineStepIndex]?.solverName
  if (name === "highDensityRouteSolver" && s.activeSubSolver) break
  s.step()
}
const hd = s.activeSubSolver
console.log(hd.constructor.name, Object.keys(hd).join(","))
fs.writeFileSync("route/hd_probe_keys.txt", Object.keys(hd).join("\n"))

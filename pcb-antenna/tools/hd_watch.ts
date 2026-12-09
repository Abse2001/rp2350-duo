// Drive the default pipeline; in the HD stage log every node/solver change (to find hangs).
import fs from "node:fs"
import * as AR from "@tscircuit/capacity-autorouter"
import { installSpy } from "./solver_spy"
const [inF, outF, maxMin = "60"] = process.argv.slice(2)
installSpy(outF + ".watch", JSON.parse(process.env.SPY ?? "{}"))
const srj = JSON.parse(fs.readFileSync(inF, "utf8"))
const s: any = new (AR as any)[process.env.PIPE ?? "AutoroutingPipelineSolver"](srj, { effort: Number(process.env.EFFORT ?? 1) })
const opts = JSON.parse(process.env.HDOPTS ?? "{}")
const t0 = Date.now(); let lastKey = "", patched = false, lastStage = ""
const log = (m: string) => fs.appendFileSync(outF + ".watch", `[${((Date.now() - t0) / 1000).toFixed(1)}s] ${m}\n`)
while (!s.solved && !s.failed) {
  const name = s.pipelineDef?.[s.currentPipelineStepIndex]?.solverName
  if (name !== lastStage) { log(`stage ${name}`); lastStage = name }
  const hd = s.activeSubSolver
  if (name === "highDensityRouteSolver" && hd) {
    if (!patched) { Object.assign(hd, opts); patched = true; log(`patched ${JSON.stringify(opts)}`) }
    const n = hd.activeNode
    const which = hd.activeFallbackSolver ? "fallback" : hd.activeB01Solver ? "b01" : hd.activeRegularSolver ? "regular" : "-"
    const key = `${n?.capacityMeshNodeId ?? n?.nodeId ?? "?"} ${which} ${hd.activeFallbackReason ?? ""}`
    if (key !== lastKey) { log(`${key} routes=${hd.routes?.length} failed=${hd.failedSolvers?.length} unsolved=${hd.unsolvedNodePortPoints?.length}`); lastKey = key }
  }
  s.step()
  if (Date.now() - t0 > Number(maxMin) * 60000) { log("time limit"); break }
}
log(`solved ${s.solved} failed ${s.failed} ${s.error ?? ""}`)
try { const out = s.getOutputSimpleRouteJson(); fs.writeFileSync(outF, JSON.stringify(out)); log(`traces ${out.traces?.length}`) } catch (e: any) { log("no output " + e.message) }

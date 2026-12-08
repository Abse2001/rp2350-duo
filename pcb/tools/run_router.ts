// Run the capacity autorouter on route/srj.json with progress logging; saves route/out.json.
// Usage: bun tools/run_router.ts [in] [out] [maxMinutes] [pipeline]
import fs from "node:fs"
import * as AR from "@tscircuit/capacity-autorouter"
const [inFile = "route/srj.json", outFile = "route/out.json", maxMin = "60", pipe = "default"] = process.argv.slice(2)
const srj = JSON.parse(fs.readFileSync(inFile, "utf8"))
const Ctor: any = pipe === "default" ? (AR as any).AutoroutingPipelineSolver : (AR as any)[pipe]
const solver: any = new Ctor(srj, { effort: 1 })
const t0 = Date.now()
let last = 0
while (!solver.solved && !solver.failed) {
  solver.step()
  const now = Date.now()
  if (now - last > 15000) {
    last = now
    const active = solver.activeSubSolver?.constructor?.name ?? ""
    console.log(`[${((now - t0) / 1000).toFixed(0)}s] iter=${solver.iterations} phase=${active} progress=${(solver.progress ?? 0).toFixed?.(3)}`)
  }
  if (now - t0 > Number(maxMin) * 60000) { console.log("time limit"); break }
}
console.log("solved", solver.solved, "failed", solver.failed, solver.error ?? "")
try {
  const out = solver.getOutputSimpleRouteJson()
  fs.writeFileSync(outFile, JSON.stringify(out))
  console.log("traces", out.traces?.length)
} catch (e: any) { console.log("no output:", e.message) }

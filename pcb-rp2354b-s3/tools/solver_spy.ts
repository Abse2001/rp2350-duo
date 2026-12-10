// Patch BaseSolver.step to report solvers that eat a lot of time (finds the hang).
import fs from "node:fs"
import { BaseSolver } from "../node_modules/@tscircuit/capacity-autorouter/node_modules/@tscircuit/solver-utils/dist/index.js"
export function installSpy(logFile: string, opts: { budgetSec?: number; minDepth?: number; caps?: Record<string, number> } = {}) {
  const P: any = BaseSolver.prototype
  const orig = P.step
  const stack: any[] = []
  const agg = new Map<string, { n: number; ms: number; inst: Set<any> }>()
  let lastDump = Date.now()
  P.step = function () {
    const t = Date.now()
    if (this.__t0 === undefined) {
      this.__t0 = t; this.__depth = stack.length
      const cap = opts.caps?.[this.getSolverName?.() ?? '']
      if (cap && this.MAX_ITERATIONS > cap) this.MAX_ITERATIONS = cap
    }
    stack.push(this)
    try { return orig.call(this) } finally {
      stack.pop()
      const key = stack.map((s) => s.constructor.name).slice(-4).join('>') + '>' + this.constructor.name
      const a = agg.get(key) ?? { n: 0, ms: 0, inst: new Set() }; a.n++; a.ms += Date.now() - t; if (a.inst.size < 100000) a.inst.add(this); agg.set(key, a)
      if (Date.now() - lastDump > 30000) { lastDump = Date.now(); const top = [...agg.entries()].sort((x, y) => y[1].ms - x[1].ms).slice(0, 8)
        fs.appendFileSync(logFile, 'AGG ' + new Date().toISOString() + '\n' + top.map(([k, v]) => `  ${k} steps=${v.n} ms=${v.ms} inst=${v.inst.size}`).join('\n') + '\n'); agg.clear() }
      const el = Date.now() - this.__t0
      if (el > 20000 && !this.__reported) {
        this.__reported = true
        fs.appendFileSync(logFile, `SLOW depth=${this.__depth} ${this.constructor.name} iters=${this.iterations} max=${this.MAX_ITERATIONS} chain=${stack.map((s) => s.constructor.name).join(">")}\n`)
      }
      if (opts.budgetSec && this.__depth >= (opts.minDepth ?? 3) && el > opts.budgetSec * 1000 && !this.solved && !this.failed) {
        this.failed = true; this.error = `time budget ${opts.budgetSec}s exceeded`
        fs.appendFileSync(logFile, `KILL depth=${this.__depth} ${this.constructor.name}\n`)
      }
    }
  }
}

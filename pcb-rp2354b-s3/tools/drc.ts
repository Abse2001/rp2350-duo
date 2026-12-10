// Run @tscircuit/checks on a circuit.json and summarise by error type.
// Usage: bun tools/drc.ts route/routed.json [out.json]
import fs from "node:fs"
import * as C from "@tscircuit/checks"
const [inF, outF] = process.argv.slice(2)
const cj = JSON.parse(fs.readFileSync(inF, "utf8"))
const names = [
  "checkEachPcbTraceNonOverlapping", "checkPadTraceClearance", "checkViaTraceClearance", "checkViaPadClearance",
  "checkViasInPads", "checkDifferentNetViaSpacing", "checkSameNetViaSpacing", "checkPadPadClearance",
  "checkCopperToBoardEdgeClearance", "checkHoleTraceClearance", "checkPcbTraceSelfShorts", "checkCopperPourShorts",
  "checkEachPcbPortConnectedToPcbTraces", "checkDanglingTraces", "checkTracesAreContiguous", "checkViasOffBoard",
  "checkPcbTracesOutOfBoard", "checkCopperPourIslands",
]
const all: any[] = []
for (const n of names) {
  const f: any = (C as any)[n]
  if (!f) { console.log(`${n}: (missing)`); continue }
  try {
    const t = Date.now()
    const r = await f(cj)
    const arr = Array.isArray(r) ? r : []
    console.log(`${n}: ${arr.length}  (${((Date.now() - t) / 1000).toFixed(1)}s)`)
    for (const e of arr.slice(0, 3)) console.log("   ", (e.message ?? JSON.stringify(e)).slice(0, 220))
    all.push(...arr.map((e: any) => ({ check: n, ...e })))
  } catch (e: any) { console.log(`${n}: threw ${e.message}`) }
}
if (outF) fs.writeFileSync(outF, JSON.stringify(all, null, 1))

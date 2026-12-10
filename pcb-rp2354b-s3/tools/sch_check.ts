// Schematic cleanliness report: runs tscircuit's schematic checks on a circuit.json
// and lists every schematic warning/error, grouped by type.
import * as checks from "@tscircuit/checks"
import { readFileSync } from "node:fs"
const cj = JSON.parse(readFileSync(process.argv[2], "utf8"))
const out: any[] = []
for (const fn of [
  "checkSchematicPlacement",
  "checkSchematicComponentExcessiveVerticalPadding",
  "checkSchematicComponentMissingReferenceDesignatorText",
  "checkSchematicComponentPortsOutsideBody",
  "checkSameNameNetsAreConnected",
  "checkPinMustBeConnected",
  "checkNoGroundPinDefined",
  "checkNoPowerPinDefined",
]) {
  try {
    const r = await (checks as any)[fn](cj)
    for (const e of r ?? []) out.push({ src: fn, ...e })
  } catch (e) {
    console.log("check failed", fn, String(e).slice(0, 200))
  }
}
for (const e of cj) {
  if (typeof e.type === "string" && /^schematic_.*(warning|error)$/.test(e.type)) out.push({ src: "build", ...e })
}
const sheetName: Record<string, string> = {}
for (const e of cj) if (e.type === "schematic_sheet") sheetName[e.schematic_sheet_id] = e.name
const by: Record<string, any[]> = {}
for (const e of out) {
  const k = `${e.src}:${e.styling_issue_type ?? e.warning_type ?? e.error_type ?? e.type}`
  ;(by[k] ??= []).push(e)
}
for (const [k, v] of Object.entries(by)) {
  console.log(`\n## ${k}  (${v.length})`)
  for (const e of v.slice(0, Number(process.env.N ?? 12)))
    console.log("  -", sheetName[e.schematic_sheet_id] ?? "", (e.message ?? "").slice(0, 260))
}
console.log(`\nTOTAL ${out.length}`)

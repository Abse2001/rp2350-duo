// Render every schematic sheet of a circuit.json to <outDir>/sheet-<n>.svg
import { convertCircuitJsonToSchematicSvg } from "circuit-to-svg"
import { readFileSync, writeFileSync, mkdirSync } from "node:fs"
const [inp, outDir] = process.argv.slice(2)
const cj = JSON.parse(readFileSync(inp, "utf8"))
mkdirSync(outDir, { recursive: true })
const sheets = cj.filter((e: any) => e.type === "schematic_sheet").sort((a: any, b: any) => a.sheet_index - b.sheet_index)
for (const s of sheets) {
  const svg = convertCircuitJsonToSchematicSvg(cj, { schematicSheetId: s.schematic_sheet_id, width: 2970, height: 2100 } as any)
  writeFileSync(`${outDir}/sheet-${s.sheet_index + 1}.svg`, svg)
  console.log(s.sheet_index + 1, s.display_name)
}

// Fast schematic-only preview (no copper): npx tsci export schonly.tsx -f circuit-json
import { Nets, SchematicSheets } from "./sheets"
export default () => (
  <board width="55.0mm" height="40.0mm" layers={4} routingDisabled doubleSidedAssembly>
    <Nets />
    <SchematicSheets />
  </board>
)

// All schematic sheets of the RP2350 Duo, in drawing order.
import { PowerSheet } from "./Power"
import { CpuSheet } from "./Cpu"
import { GpuSheet } from "./Gpu"
import { MemorySheet } from "./Memory"
import { HdmiSheet } from "./Hdmi"
import { NetworkSheet } from "./Network"
import { Cm4Sheet } from "./Cm4"
import { Cm4J2Sheet } from "./Cm4J2"

/** Named nets: rails get power/ground symbols, wide nets keep their PCB width. */
export const Nets = () => (
  <>
    <net name="GND" isGroundNet />
    <net name="VIN5" isPowerNet nominalTraceWidth="0.4mm" />
    <net name="V3V3" isPowerNet nominalTraceWidth="0.127mm" />
    <net name="GPU_3V3" isPowerNet nominalTraceWidth="0.127mm" />
    <net name="V1V8" isPowerNet nominalTraceWidth="0.3mm" />
    <net name="ESP_3V3" isPowerNet nominalTraceWidth="0.3mm" />
    <net name="CPU_DVDD" isPowerNet nominalTraceWidth="0.127mm" />
    <net name="GPU_DVDD" isPowerNet nominalTraceWidth="0.127mm" />
    <net name="U_3V3_SW" nominalTraceWidth="0.4mm" />
    <net name="U_1V8_SW" nominalTraceWidth="0.3mm" />
    <net name="U_GPU_PWR_SW" nominalTraceWidth="0.3mm" />
    <net name="CPU_VREG_LX" nominalTraceWidth="0.127mm" />
    <net name="GPU_VREG_LX" nominalTraceWidth="0.127mm" />
  </>
)

export const SchematicSheets = () => (
  <>
    <schematicsheet name="Power" displayName="1 · Power" sheetIndex={0} />
    <schematicsheet name="CPU" displayName="2 · CPU (RP2354B)" sheetIndex={1} />
    <schematicsheet name="GPU" displayName="3 · GPU (RP2354B)" sheetIndex={2} />
    <schematicsheet name="Memory" displayName="4 · Boot + GPU PSRAM" sheetIndex={3} />
    <schematicsheet name="HDMI" displayName="5 · HDMI" sheetIndex={4} />
    <schematicsheet name="Network" displayName="6 · Ethernet + Wi-Fi" sheetIndex={5} />
    <schematicsheet name="CM4" displayName="7 · CM4 connector J1" sheetIndex={6} />
    <schematicsheet name="CM4J2" displayName="8 · CM4 connector J2" sheetIndex={7} />
    <PowerSheet />
    <CpuSheet />
    <GpuSheet />
    <MemorySheet />
    <HdmiSheet />
    <NetworkSheet />
    <Cm4Sheet />
    <Cm4J2Sheet />
  </>
)

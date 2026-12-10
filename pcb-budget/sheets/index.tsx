// All schematic sheets of the RP2354 + ESP32-S3 budget module, in drawing order.
import { PowerSheet } from "./Power"
import { CpuSheet } from "./Cpu"
import { HdmiSheet } from "./Hdmi"
import { S3Sheet } from "./S3"
import { Cm4Sheet } from "./Cm4"
import { Cm4J2Sheet } from "./Cm4J2"

/** Named nets: rails get power/ground symbols, wide nets keep their PCB width. */
export const Nets = () => (
  <>
    <net name="GND" isGroundNet />
    <net name="VIN5" isPowerNet nominalTraceWidth="0.4mm" />
    <net name="V3V3" isPowerNet nominalTraceWidth="0.127mm" />
    <net name="CPU_DVDD" isPowerNet nominalTraceWidth="0.127mm" />
    <net name="U_3V3_SW" nominalTraceWidth="0.4mm" />
    <net name="CPU_VREG_LX" nominalTraceWidth="0.127mm" />
  </>
)

export const SchematicSheets = () => (
  <>
    <schematicsheet name="Power" displayName="1 · Power" sheetIndex={0} />
    <schematicsheet name="CPU" displayName="2 · CPU (RP2354B)" sheetIndex={1} />
    <schematicsheet name="S3" displayName="3 · ESP32-S3 (Wi-Fi / BLE / USB host)" sheetIndex={2} />
    <schematicsheet name="HDMI" displayName="4 · HDMI1" sheetIndex={3} />
    <schematicsheet name="CM4" displayName="5 · CM4 connector J1" sheetIndex={4} />
    <schematicsheet name="CM4J2" displayName="6 · CM4 connector J2" sheetIndex={5} />
    <PowerSheet />
    <CpuSheet />
    <S3Sheet />
    <HdmiSheet />
    <Cm4Sheet />
    <Cm4J2Sheet />
  </>
)

// Boot select for both RP2354Bs (2 MB flash in package) and the GPU PSRAM.
// The CPU has no PSRAM: its HDMI1 output is limited to modes that fit in its 520 KB SRAM.
import { APS6404L_3SQR_SN } from "../imports/APS6404L_3SQR_SN"

const sheet = "Memory"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

const APS6404L_3SQR_SN_PINS = {
  leftSide: { direction: "top-to-bottom", pins: ["N_CE", "SCLK", "SI", "SO", "SIO_2_", "SIO_3_"] },
  topSide: { direction: "left-to-right", pins: ["VDD"] },
  bottomSide: { direction: "left-to-right", pins: ["VSS"] },
} as const


export const MemorySheet = () => (
  <>
    <schematicsection name="mem_cfl" displayName="CPU boot select" {...onSheet} />
    <schematicsection name="mem_gfl" displayName="GPU boot select" {...onSheet} />
    <schematicsection name="mem_gps" displayName="GPU PSRAM" {...onSheet} />
    <APS6404L_3SQR_SN name="U_PS_GPU"
      pcbX={-24.3} pcbY={-9.2}
      schSheetName={sheet} schSectionName="mem_gps" schX={10.0} schY={-4.4} schWidth={1.6} schPinArrangement={APS6404L_3SQR_SN_PINS}
      connections={{
        N_CE: "net.GPU_PSRAM_CS",
        SO: "net.GPU_QSPI_SD1",
        SIO_2_: "net.GPU_QSPI_SD2",
        VSS: "net.GND",
        SI: "net.GPU_QSPI_SD0",
        SCLK: "net.GPU_QSPI_SCLK",
        SIO_3_: "net.GPU_QSPI_SD3",
        VDD: "net.GPU_3V3",
      }} />
    <capacitor name="C50" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-25.0} pcbY={-9.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="mem_gps" schX={11.9} schY={-5.2} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <resistor name="R17" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-23.6} pcbY={-9.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="mem_gps" schX={5.2} schY={-2.4} schRotation={90}
      connections={{ pin1: "net.GPU_PSRAM_CS", pin2: "net.GPU_3V3" }} />
    <resistor name="R18" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={-1.4} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="mem_cfl" schX={-9.6} schY={6.6}
      connections={{ pin1: "net.CM4_NRPIBOOT", pin2: "net.CPU_QSPI_SS" }} />
    <resistor name="R19" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={-18.6} pcbY={2.0} layer="bottom"
      schSheetName={sheet} schSectionName="mem_gfl" schX={5.4} schY={6.6}
      connections={{ pin1: "net.GPU_QSPI_SS", pin2: "net.GPU_BOOT_TP" }} />
    <testpoint name="TP11" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={0.0} layer="bottom"
      schSheetName={sheet} schSectionName="mem_gfl" schX={7.6} schY={7.6}
      connections={{ pin1: "net.GPU_BOOT_TP" }} />
  </>
)

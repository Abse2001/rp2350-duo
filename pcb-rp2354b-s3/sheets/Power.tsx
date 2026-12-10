// Power: 5 V in, 3V3 / 1V8 / GPU 3V3 bucks, ESP LDO, sequencing
import { TPS563201DDCR } from "../imports/TPS563201DDCR"
import { WIP201610P_2R2ML } from "../imports/WIP201610P_2R2ML"

const sheet = "Power"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any


const TPS563201DDCR_PINS = {
  leftSide: { direction: "top-to-bottom", pins: ["VIN", "EN"] },
  rightSide: { direction: "top-to-bottom", pins: ["VBST", "SW", "VFB"] },
  bottomSide: { direction: "left-to-right", pins: ["GND"] },
} as const

export const PowerSheet = () => (
  <>
    <schematicsection name="pwr_3v3" displayName="3V3 buck (TPS563201)" {...onSheet} />
    <schematicsection name="pwr_seq" displayName="Enables" {...onSheet} />
    <schematicsection name="pwr_tp" displayName="Rail test points" {...onSheet} />
    <TPS563201DDCR name="U_3V3"
      pcbX={-17.6} pcbY={18.0}
      schSheetName={sheet} schSectionName="pwr_3v3" schX={-10.0} schY={6.0} schPinArrangement={TPS563201DDCR_PINS}
      connections={{
        VIN: "net.VIN5",
        GND: "net.GND",
        EN: "net.EN_3V3",
        SW: "net.U_3V3_SW",
        VBST: "net.U_3V3_BST",
        VFB: "net.U_3V3_FB",
      }} />
    <WIP201610P_2R2ML name="L_U_3V3"
      pcbX={-17.6} pcbY={15.0}
      schSheetName={sheet} schSectionName="pwr_3v3" schX={-6.4} schY={6.3}
      connections={{ pin1: "net.U_3V3_SW", pin2: "net.V3V3" }} />
    <capacitor name="C1" capacitance="22uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C45783"] }}
      pcbX={-17.6} pcbY={12.7}
      schSheetName={sheet} schSectionName="pwr_3v3" schX={-4.6} schY={5.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C2" capacitance="22uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C45783"] }}
      pcbX={-17.6} pcbY={10.7}
      schSheetName={sheet} schSectionName="pwr_3v3" schX={-3.3} schY={5.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C3" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }}
      pcbX={-14.7} pcbY={18.15} pcbRotation={-90}
      schSheetName={sheet} schSectionName="pwr_3v3" schX={-13.2} schY={5.8} schRotation={270}
      connections={{ pin1: "net.VIN5", pin2: "net.GND" }} />
    <capacitor name="C4" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-18.195} pcbY={19.225} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_3v3" schX={-7.8} schY={7.9} schRotation={270}
      connections={{ pin1: "net.U_3V3_BST", pin2: "net.U_3V3_SW" }} />
    <resistor name="R1" resistance="33k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25779"] }}
      pcbX={-18.3} pcbY={16.4} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_3v3" schX={-7.8} schY={4.2} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.U_3V3_FB" }} />
    <resistor name="R2" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-16.825} pcbY={16.27} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_3v3" schX={-7.8} schY={2.6} schRotation={270}
      connections={{ pin1: "net.U_3V3_FB", pin2: "net.GND" }} />
    <resistor name="R7" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }}
      pcbX={-20.0} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_seq" schX={-11.8} schY={-7.4} schRotation={90}
      connections={{ pin1: "net.CM4_GLOBAL_EN", pin2: "net.VIN5" }} />
    <resistor name="R8" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-19.0} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_seq" schX={-10.0} schY={-8.6} schRotation={90}
      connections={{ pin1: "net.CM4_GLOBAL_EN", pin2: "net.EN_3V3" }} />
    <testpoint name="TP1" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={26.0} pcbY={3.2} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={-1.0} schY={-9.0}
      connections={{ pin1: "net.VIN5" }} />
    <testpoint name="TP2" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={26.0} pcbY={1.6} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={1.0} schY={-9.0}
      connections={{ pin1: "net.V3V3" }} />
    <testpoint name="TP6" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={2.525} pcbY={-4.73} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={9.0} schY={-9.0}
      connections={{ pin1: "net.CPU_DVDD" }} />
    <testpoint name="TP16" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={26.0} pcbY={-11.2} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={13.0} schY={-9.0}
      connections={{ pin1: "net.GND" }} />
  </>
)

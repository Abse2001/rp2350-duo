// Power: 5 V in, 3V3 / 1V8 / GPU 3V3 bucks, ESP LDO, sequencing
import { A_2N7002 } from "../imports/A_2N7002"
import { AP2112K_3_3TRG1 } from "../imports/AP2112K_3_3TRG1"
import { TPS563201DDCR } from "../imports/TPS563201DDCR"
import { WIP201610P_2R2ML } from "../imports/WIP201610P_2R2ML"

const sheet = "Power"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

const AP2112K_3_3TRG1_PINS = {
  leftSide: { direction: "top-to-bottom", pins: ["VIN", "EN"] },
  rightSide: { direction: "top-to-bottom", pins: ["VOUT", "NC"] },
  bottomSide: { direction: "left-to-right", pins: ["GND"] },
} as const

const TPS563201DDCR_PINS = {
  leftSide: { direction: "top-to-bottom", pins: ["VIN", "EN"] },
  rightSide: { direction: "top-to-bottom", pins: ["VBST", "SW", "VFB"] },
  bottomSide: { direction: "left-to-right", pins: ["GND"] },
} as const

export const PowerSheet = () => (
  <>
    <schematicsection name="pwr_3v3" displayName="3V3 buck (TPS563201)" {...onSheet} />
    <schematicsection name="pwr_1v8" displayName="1V8 buck (TPS563201)" {...onSheet} />
    <schematicsection name="pwr_gpu" displayName="GPU 3V3 buck (TPS563201)" {...onSheet} />
    <schematicsection name="pwr_seq" displayName="Enables" {...onSheet} />
    <schematicsection name="pwr_esp" displayName="ESP32 LDO (AP2112K, 600 mA)" {...onSheet} />
    <schematicsection name="pwr_sense" displayName="VIN sense" {...onSheet} />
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
    <TPS563201DDCR name="U_1V8"
      pcbX={12.2} pcbY={11.6}
      schSheetName={sheet} schSectionName="pwr_1v8" schX={4.0} schY={6.0} schPinArrangement={TPS563201DDCR_PINS}
      connections={{
        VIN: "net.VIN5",
        GND: "net.GND",
        EN: "net.EN_1V8",
        SW: "net.U_1V8_SW",
        VBST: "net.U_1V8_BST",
        VFB: "net.U_1V8_FB",
      }} />
    <WIP201610P_2R2ML name="L_U_1V8"
      pcbX={16.0} pcbY={11.6} pcbRotation={90}
      schSheetName={sheet} schSectionName="pwr_1v8" schX={7.6} schY={6.3}
      connections={{ pin1: "net.U_1V8_SW", pin2: "net.V1V8" }} />
    <capacitor name="C5" capacitance="22uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C45783"] }}
      pcbX={18.8} pcbY={11.6} pcbRotation={90}
      schSheetName={sheet} schSectionName="pwr_1v8" schX={9.4} schY={5.8} schRotation={270}
      connections={{ pin1: "net.V1V8", pin2: "net.GND" }} />
    <capacitor name="C6" capacitance="22uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C45783"] }}
      pcbX={20.9} pcbY={11.6} pcbRotation={90}
      schSheetName={sheet} schSectionName="pwr_1v8" schX={10.7} schY={5.8} schRotation={270}
      connections={{ pin1: "net.V1V8", pin2: "net.GND" }} />
    <capacitor name="C7" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }}
      pcbX={12.2} pcbY={11.6} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_1v8" schX={0.8} schY={5.8} schRotation={270}
      connections={{ pin1: "net.VIN5", pin2: "net.GND" }} />
    <capacitor name="C8" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={12.2} pcbY={12.9} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_1v8" schX={6.2} schY={7.9} schRotation={270}
      connections={{ pin1: "net.U_1V8_BST", pin2: "net.U_1V8_SW" }} />
    <resistor name="R3" resistance="20k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25765"] }}
      pcbX={11.5} pcbY={10.0} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_1v8" schX={6.2} schY={4.2} schRotation={270}
      connections={{ pin1: "net.V1V8", pin2: "net.U_1V8_FB" }} />
    <resistor name="R4" resistance="15k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25756"] }}
      pcbX={12.975} pcbY={9.87} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_1v8" schX={6.2} schY={2.6} schRotation={270}
      connections={{ pin1: "net.U_1V8_FB", pin2: "net.GND" }} />
    <TPS563201DDCR name="U_GPU_PWR"
      pcbX={-17.6} pcbY={-18.0}
      schSheetName={sheet} schSectionName="pwr_gpu" schX={-10.0} schY={-1.4} schPinArrangement={TPS563201DDCR_PINS}
      connections={{
        VIN: "net.VIN5",
        GND: "net.GND",
        EN: "net.GPU_PWR_EN",
        SW: "net.U_GPU_PWR_SW",
        VBST: "net.U_GPU_PWR_BST",
        VFB: "net.U_GPU_PWR_FB",
      }} />
    <WIP201610P_2R2ML name="L_U_GPU_PWR"
      pcbX={-17.6} pcbY={-15.0}
      schSheetName={sheet} schSectionName="pwr_gpu" schX={-6.4} schY={-1.1}
      connections={{ pin1: "net.U_GPU_PWR_SW", pin2: "net.GPU_3V3" }} />
    <capacitor name="C9" capacitance="22uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C45783"] }}
      pcbX={-17.6} pcbY={-12.7}
      schSheetName={sheet} schSectionName="pwr_gpu" schX={-4.6} schY={-1.6} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C10" capacitance="22uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C45783"] }}
      pcbX={-17.6} pcbY={-10.7}
      schSheetName={sheet} schSectionName="pwr_gpu" schX={-3.3} schY={-1.6} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C11" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }}
      pcbX={-17.6} pcbY={-18.0} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_gpu" schX={-13.2} schY={-1.6} schRotation={270}
      connections={{ pin1: "net.VIN5", pin2: "net.GND" }} />
    <capacitor name="C12" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-18.195} pcbY={-19.225} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_gpu" schX={-7.8} schY={0.5} schRotation={270}
      connections={{ pin1: "net.U_GPU_PWR_BST", pin2: "net.U_GPU_PWR_SW" }} />
    <resistor name="R5" resistance="33k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25779"] }}
      pcbX={-18.3} pcbY={-16.4} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_gpu" schX={-7.8} schY={-3.2} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.U_GPU_PWR_FB" }} />
    <resistor name="R6" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-16.825} pcbY={-16.27} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_gpu" schX={-7.8} schY={-4.8} schRotation={270}
      connections={{ pin1: "net.U_GPU_PWR_FB", pin2: "net.GND" }} />
    <resistor name="R7" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }}
      pcbX={-20.0} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_seq" schX={-11.8} schY={-7.4} schRotation={90}
      connections={{ pin1: "net.CM4_GLOBAL_EN", pin2: "net.VIN5" }} />
    <resistor name="R8" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-19.0} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_seq" schX={-10.0} schY={-8.6} schRotation={90}
      connections={{ pin1: "net.CM4_GLOBAL_EN", pin2: "net.EN_3V3" }} />
    <resistor name="R9" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }}
      pcbX={-21.0} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_seq" schX={-6.4} schY={-7.4} schRotation={90}
      connections={{ pin1: "net.EN_1V8", pin2: "net.V3V3" }} />
    <resistor name="R10" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-20.0} pcbY={-12.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_seq" schX={-4.8} schY={-7.4} schRotation={90}
      connections={{ pin1: "net.GPU_PWR_EN", pin2: "net.V3V3" }} />
    <AP2112K_3_3TRG1 name="U_ESP_LDO"
      pcbX={12.4} pcbY={-17.4}
      schSheetName={sheet} schSectionName="pwr_esp" schX={5.4} schY={-1.4} schPinArrangement={AP2112K_3_3TRG1_PINS}
      connections={{ VIN: "net.VIN5", GND: "net.GND", EN: "net.CM4_GLOBAL_EN", VOUT: "net.ESP_3V3" }} />
    <capacitor name="C13" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }}
      pcbX={10.2} pcbY={-17.4} pcbRotation={90}
      schSheetName={sheet} schSectionName="pwr_esp" schX={1.6} schY={-1.6} schRotation={270}
      connections={{ pin1: "net.VIN5", pin2: "net.GND" }} />
    <capacitor name="C14" capacitance="10uF" footprint="0805" supplierPartNumbers={{ jlcpcb: ["C15850"] }}
      pcbX={12.585} pcbY={-14.429}
      schSheetName={sheet} schSectionName="pwr_esp" schX={8.8} schY={-1.6} schRotation={270}
      connections={{ pin1: "net.ESP_3V3", pin2: "net.GND" }} />
    <A_2N7002 name="Q_PWR" doNotPlace
      pcbX={16.4} pcbY={-17.4}
      schSheetName={sheet} schSectionName="pwr_seq" schX={-7.8} schY={-8.8}
      connections={{ G: "net.ESP_PWR_OFF", S: "net.GND", D: "net.EN_3V3" }} />
    <resistor name="R11" doNotPlace resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }}
      pcbX={18.75} pcbY={-17.4} pcbRotation={90}
      schSheetName={sheet} schSectionName="pwr_seq" schX={-10.4} schY={-10.6} schRotation={270}
      connections={{ pin1: "net.ESP_PWR_OFF", pin2: "net.GND" }} />
    <resistor name="R70" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }}
      pcbX={-20.0} pcbY={-9.0} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_sense" schX={13.0} schY={-0.6} schRotation={270}
      connections={{ pin1: "net.VIN5", pin2: "net.VIN5_SENSE" }} />
    <resistor name="R71" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }}
      pcbX={-19.0} pcbY={-9.0} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_sense" schX={13.0} schY={-2.4} schRotation={270}
      connections={{ pin1: "net.VIN5_SENSE", pin2: "net.GND" }} />
    <testpoint name="TP1" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={8.0} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={-1.0} schY={-9.0}
      connections={{ pin1: "net.VIN5" }} />
    <testpoint name="TP2" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={6.4} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={1.0} schY={-9.0}
      connections={{ pin1: "net.V3V3" }} />
    <testpoint name="TP3" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={4.8} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={3.0} schY={-9.0}
      connections={{ pin1: "net.V1V8" }} />
    <testpoint name="TP4" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={-8.0} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={5.0} schY={-9.0}
      connections={{ pin1: "net.GPU_3V3" }} />
    <testpoint name="TP5" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={26.0} pcbY={-9.6} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={7.0} schY={-9.0}
      connections={{ pin1: "net.ESP_3V3" }} />
    <testpoint name="TP6" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={2.525} pcbY={-4.73} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={9.0} schY={-9.0}
      connections={{ pin1: "net.CPU_DVDD" }} />
    <testpoint name="TP7" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-15.075} pcbY={-4.73} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={11.0} schY={-9.0}
      connections={{ pin1: "net.GPU_DVDD" }} />
    <testpoint name="TP16" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={26.0} pcbY={-11.2} layer="bottom"
      schSheetName={sheet} schSectionName="pwr_tp" schX={13.0} schY={-9.0}
      connections={{ pin1: "net.GND" }} />
  </>
)

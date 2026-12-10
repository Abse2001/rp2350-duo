// ESP32-S3-MINI-1-N4R2: main controller. Wi-Fi 4 + BLE 5 (one built-in PCB antenna, flush with the left
// board edge, copper keep-out on all layers under it), USB OTG full speed on the CM4 USB pins (host to the
// carrier's hub, device for flashing), the CM4 GPIO2..21 lines, and an SPI-style link (the old CPU-GPU LINK
// lines) plus SWD to the RP2354B co-processor.
import { ESP32_S3_MINI_1_N4R2 } from "../imports/ESP32_S3_MINI_1_N4R2"
import { A_2N7002 } from "../imports/A_2N7002"

const sheet = "S3"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

const ESP32_S3_MINI_1_N4R2_PINS = {
  leftSide: { direction: "top-to-bottom", pins: ["3V3", "EN", "IO0", "IO19", "IO20", "IO9", "TXD0", "RXD0", "IO1", "IO2", "IO3", "IO4", "IO5", "IO6", "IO7", "IO8"] },
  rightSide: { direction: "top-to-bottom", pins: ["IO13", "IO14", "IO15", "IO16", "IO17", "IO18", "IO21", "IO47", "IO33", "IO34", "IO48", "IO35", "IO36", "IO37", "IO38", "IO39", "IO40", "IO41"] },
  topSide: { direction: "left-to-right", pins: ["IO10", "IO11", "IO12", "IO26", "IO42", "IO45", "IO46"] },
  bottomSide: { direction: "left-to-right", pins: ["GND1", "GND2", "GND3", "GND4", "GND5", "GND6", "GND7", "GND8", "GND9", "GND10", "GND11", "GND12", "GND13", "GND14", "GND15", "GND16", "GND17", "GND18", "GND19", "GND20"] },
} as const

export const S3Sheet = () => (
  <>
    <schematicsection name="s3_mcu" displayName="ESP32-S3-MINI-1-N4R2 (Wi-Fi / BLE / USB host)" {...onSheet} />
    <schematicsection name="s3_dec" displayName="Bypass" {...onSheet} />
    <schematicsection name="s3_link" displayName="Link to RP2354B" {...onSheet} />
    <schematicsection name="s3_act" displayName="Activity LED driver (follows the status LED, RP2354B GPIO11)" {...onSheet} />
    <ESP32_S3_MINI_1_N4R2 name="U_S3"
      pcbX={-14.45} pcbY={0.5} pcbRotation={90}
      schSheetName={sheet} schSectionName="s3_mcu" schX={0.0} schY={0.0} schWidth={4.2} schHeight={5.0} schPinArrangement={ESP32_S3_MINI_1_N4R2_PINS}
      connections={{
        "3V3": "net.V3V3",
        EN: "net.CM4_RUN_PG",
        IO0: "net.CM4_NRPIBOOT",
        IO1: "net.LINK_D0",
        IO2: "net.LINK_D1",
        IO3: "net.LINK_D2",
        IO4: "net.LINK_D3",
        IO5: "net.LINK_STB",
        IO6: "net.LINK_RDY",
        IO7: "net.CPU_SWCLK",
        IO8: "net.CPU_SWDIO",
        IO9: "net.CM4_USB_OTG_ID",
        IO13: "net.CM4_GPIO2",
        IO14: "net.CM4_GPIO3",
        IO15: "net.CM4_GPIO4",
        IO16: "net.CM4_GPIO5",
        IO17: "net.CM4_GPIO6",
        IO18: "net.CM4_GPIO7",
        IO19: "net.CM4_USB_N",
        IO20: "net.CM4_USB_P",
        IO21: "net.CM4_GPIO8",
        IO47: "net.CM4_GPIO9",
        IO33: "net.CM4_GPIO10",
        IO34: "net.CM4_GPIO11",
        IO48: "net.CM4_GPIO12",
        IO35: "net.CM4_GPIO13",
        TXD0: "net.CM4_GPIO14",
        RXD0: "net.CM4_GPIO15",
        IO36: "net.CM4_GPIO16",
        IO37: "net.CM4_GPIO17",
        IO38: "net.CM4_GPIO18",
        IO39: "net.CM4_GPIO19",
        IO40: "net.CM4_GPIO20",
        IO41: "net.CM4_GPIO21",
        GND1: "net.GND",
        GND2: "net.GND",
        GND3: "net.GND",
        GND4: "net.GND",
        GND5: "net.GND",
        GND6: "net.GND",
        GND7: "net.GND",
        GND8: "net.GND",
        GND9: "net.GND",
        GND10: "net.GND",
        GND11: "net.GND",
        GND12: "net.GND",
        GND13: "net.GND",
        GND14: "net.GND",
        GND15: "net.GND",
        GND16: "net.GND",
        GND17: "net.GND",
        GND18: "net.GND",
        GND19: "net.GND",
        GND20: "net.GND",
      }} />
    <capacitor name="C59" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }}
      pcbX={-18.7} pcbY={-8.0} layer="bottom"
      schSheetName={sheet} schSectionName="s3_dec" schX={-9.0} schY={3.2} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C60" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-15.9} pcbY={-8.0} layer="bottom"
      schSheetName={sheet} schSectionName="s3_dec" schX={-7.6} schY={3.2} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C61" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }}
      pcbX={-20.4} pcbY={9.0} layer="bottom"
      schSheetName={sheet} schSectionName="s3_dec" schX={-6.2} schY={3.2} schRotation={270}
      connections={{ pin1: "net.CM4_RUN_PG", pin2: "net.GND" }} />
    <resistor name="R23" resistance="4.7k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25900"] }}
      pcbX={-4.35} pcbY={-4.4} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="s3_link" schX={-9.0} schY={-6.0} schRotation={270}
      connections={{ pin1: "net.LINK_RDY", pin2: "net.GND" }} />
    <A_2N7002 name="Q_ACT"
      pcbX={15.0} pcbY={9.5}
      schSheetName={sheet} schSectionName="s3_act" schX={13.4} schY={-6.0}
      connections={{ G: "net.CPU_LED", S: "net.GND", D: "net.CM4_PI_NLED_ACTIVITY" }} />
    <resistor name="R69" resistance="4.7k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25900"] }}
      pcbX={17.4} pcbY={9.5} pcbRotation={90}
      schSheetName={sheet} schSectionName="s3_act" schX={11.0} schY={-7.0} schRotation={270}
      connections={{ pin1: "net.CPU_LED", pin2: "net.GND" }} />
  </>
)

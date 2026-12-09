// CH390D 10/100 Ethernet (SPI) and ESP32-C3 Wi-Fi/BLE
import { CH390D } from "../imports/CH390D"
import { ESP32_C3_MINI_1U_N4 } from "../imports/ESP32_C3_MINI_1U_N4"
import { X322525MOB4SI } from "../imports/X322525MOB4SI"

const sheet = "Network"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

const CH390D_PINS = {
  leftSide: { direction: "top-to-bottom", pins: ["SCS", "SCK", "SDI", "SDO", "INT", "RSTB", "XI", "XO"] },
  rightSide: { direction: "top-to-bottom", pins: ["MDITP", "MDITN", "MDIRP", "MDIRN", "LED1SPD", "LED2ACT", "WOL", "GPIO3"] },
  topSide: { direction: "left-to-right", pins: ["AVDD331", "AVDD332", "VDDK", "RSVD"] },
  bottomSide: { direction: "left-to-right", pins: ["GND"] },
} as const

const ESP32_C3_MINI_1U_N4_PINS = {
  leftSide: { direction: "top-to-bottom", pins: ["3V3", "EN", "IO9", "IO8", "IO2", "IO3", "RXD0", "TXD0"] },
  rightSide: { direction: "top-to-bottom", pins: ["IO0", "IO1", "IO4", "IO5", "IO6", "IO7", "IO10", "IO18", "IO19", "NC1", "NC2", "NC3", "NC4", "NC5", "NC6", "NC7", "NC8", "NC9", "NC10", "NC11", "NC12", "NC13", "NC14"] },
  bottomSide: { direction: "left-to-right", pins: ["GND1", "GND2", "GND3", "GND4", "GND5", "GND6", "GND7", "GND8", "GND9", "GND10", "GND11", "GND12", "GND13", "GND14", "GND15", "GND16", "GND17", "GND18", "GND19", "GND20", "GND21", "GND22", "GND23", "GND24", "GND25", "GND26", "GND27", "GND28", "GND29", "GND30"] },
} as const

export const NetworkSheet = () => (
  <>
    <schematicsection name="net_eth" displayName="Ethernet CH390D" {...onSheet} />
    <schematicsection name="net_wifi" displayName="Wi-Fi / BLE ESP32-C3" {...onSheet} />
    <CH390D name="U_ETH"
      pcbX={12.4} pcbY={17.2}
      schSheetName={sheet} schSectionName="net_eth" schX={-8.0} schY={-0.4} schWidth={2.1} schPinArrangement={CH390D_PINS}
      connections={{
        VDDK: "net.ETH_VDDK",
        RSVD: "net.ETH_VDDK",
        AVDD331: "net.V3V3",
        AVDD332: "net.V3V3",
        GND: "net.GND",
        MDITP: "net.CM4_ETHERNET_PAIR0_P",
        MDITN: "net.CM4_ETHERNET_PAIR0_N",
        MDIRP: "net.CM4_ETHERNET_PAIR1_P",
        MDIRN: "net.CM4_ETHERNET_PAIR1_N",
        SDO: "net.ETH_MISO",
        SCS: "net.ETH_CS",
        SCK: "net.ETH_SCK",
        SDI: "net.ETH_MOSI",
        INT: "net.ETH_INT",
        RSTB: "net.CM4_RUN_PG",
        LED2ACT: "net.CM4_ETHERNET_NLED3",
        LED1SPD: "net.CM4_ETHERNET_NLED2",
        XI: "net.ETH_XI",
        XO: "net.ETH_XO",
      }} />
    <capacitor name="C52" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }}
      pcbX={11.05} pcbY={17.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="net_eth" schX={-2.6} schY={4.6} schRotation={270}
      connections={{ pin1: "net.ETH_VDDK", pin2: "net.GND" }} />
    <capacitor name="C53" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }}
      pcbX={12.4} pcbY={14.4}
      schSheetName={sheet} schSectionName="net_eth" schX={-7.0} schY={4.6} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C54" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={14.8} pcbY={17.8} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="net_eth" schX={-5.7} schY={4.6} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C55" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={14.8} pcbY={15.8} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="net_eth" schX={-4.4} schY={4.6} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <X322525MOB4SI name="Y_ETH" loadCapacitance="12pF"
      pcbX={16.6} pcbY={17.2}
      schSheetName={sheet} schSectionName="net_eth" schX={-13.2} schY={-3.6}
      connections={{ pin1: "net.ETH_XI", pin3: "net.ETH_XO", pin2: "net.GND", pin4: "net.GND" }} />
    <ESP32_C3_MINI_1U_N4 name="U_WIFI"
      pcbX={20.5} pcbY={-1.5}
      schSheetName={sheet} schSectionName="net_wifi" schX={8.4} schY={-0.4} schWidth={7.1} schPinArrangement={ESP32_C3_MINI_1U_N4_PINS}
      connections={{
        "3V3": "net.ESP_3V3",
        EN: "net.ESP_EN",
        RXD0: "net.ESP_RXD",
        TXD0: "net.ESP_TXD",
        IO9: "net.ESP_BOOT",
        IO3: "net.ESP_PWR_OFF",
        IO8: "net.ESP_IO8",
        IO2: "net.ESP_IO2",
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
        GND21: "net.GND",
        GND22: "net.GND",
        GND23: "net.GND",
        GND24: "net.GND",
        GND25: "net.GND",
        GND26: "net.GND",
        GND27: "net.GND",
        GND28: "net.GND",
        GND29: "net.GND",
        GND30: "net.GND",
      }} />
    <capacitor name="C56" capacitance="10uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19702"] }}
      pcbX={17.5} pcbY={1.5} layer="bottom"
      schSheetName={sheet} schSectionName="net_wifi" schX={3.0} schY={5.4} schRotation={270}
      connections={{ pin1: "net.ESP_3V3", pin2: "net.GND" }} />
    <capacitor name="C57" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={17.425} pcbY={0.17} layer="bottom"
      schSheetName={sheet} schSectionName="net_wifi" schX={4.3} schY={5.4} schRotation={270}
      connections={{ pin1: "net.ESP_3V3", pin2: "net.GND" }} />
    <resistor name="R74" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={17.5} pcbY={-0.9} layer="bottom"
      schSheetName={sheet} schSectionName="net_wifi" schX={5.6} schY={5.4} schRotation={90}
      connections={{ pin1: "net.ESP_EN", pin2: "net.ESP_3V3" }} />
    <capacitor name="C58" capacitance="1uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C52923"] }}
      pcbX={17.5} pcbY={-2.1} layer="bottom"
      schSheetName={sheet} schSectionName="net_wifi" schX={6.8} schY={3.4} schRotation={270}
      connections={{ pin1: "net.ESP_EN", pin2: "net.GND" }} />
    <resistor name="R75" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={17.5} pcbY={-3.3} layer="bottom"
      schSheetName={sheet} schSectionName="net_wifi" schX={2.0} schY={3.2}
      connections={{ pin1: "net.CM4_WL_NDISABLE", pin2: "net.ESP_EN" }} />
    <resistor name="R76" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={17.5} pcbY={-4.5} layer="bottom"
      schSheetName={sheet} schSectionName="net_wifi" schX={9.0} schY={5.4} schRotation={90}
      connections={{ pin1: "net.ESP_BOOT", pin2: "net.ESP_3V3" }} />
    <resistor name="R77" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={17.5} pcbY={-5.7} layer="bottom"
      schSheetName={sheet} schSectionName="net_wifi" schX={10.3} schY={5.4} schRotation={90}
      connections={{ pin1: "net.ESP_IO8", pin2: "net.ESP_3V3" }} />
    <resistor name="R78" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={17.5} pcbY={-6.9} layer="bottom"
      schSheetName={sheet} schSectionName="net_wifi" schX={11.6} schY={5.4} schRotation={90}
      connections={{ pin1: "net.ESP_IO2", pin2: "net.ESP_3V3" }} />
  </>
)

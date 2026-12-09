// CM4 board-to-board connectors (DF40), mounting holes, carrier pull-ups
import { Cm4Connector } from "../lib/Cm4Connector"

const sheet = "CM4"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

export const Cm4Sheet = () => (
  <>
    <schematicsection name="cm4_j1" displayName="J1 (CM4 pins 1-100)" {...onSheet} />
    <schematicsection name="cm4_j2" displayName="J2 (CM4 pins 101-200)" {...onSheet} />
    <schematicsection name="cm4_pull" displayName="Carrier-side pull-ups" {...onSheet} />
    <Cm4Connector name="J1" firstPin={1}
      pcbX={-2.5} pcbY={17.0}
      schSheetName={sheet} schSectionName="cm4_j1" schX={-8.0} schY={0}
      nets={{
        1: "net.GND", 2: "net.GND", 4: "net.CM4_ETHERNET_PAIR1_P", 6: "net.CM4_ETHERNET_PAIR1_N",
        7: "net.GND", 8: "net.GND", 10: "net.CM4_ETHERNET_PAIR0_N", 12: "net.CM4_ETHERNET_PAIR0_P",
        13: "net.GND", 14: "net.GND", 15: "net.CM4_ETHERNET_NLED3", 17: "net.CM4_ETHERNET_NLED2",
        21: "net.CM4_PI_NLED_ACTIVITY", 22: "net.GND", 23: "net.GND", 24: "net.CM4_GPIO26",
        25: "net.CM4_GPIO21", 26: "net.CM4_GPIO19", 27: "net.CM4_GPIO20", 28: "net.CM4_GPIO13",
        29: "net.CM4_GPIO16", 30: "net.CM4_GPIO6", 31: "net.CM4_GPIO12", 32: "net.GND",
        33: "net.GND", 34: "net.CM4_GPIO5", 35: "net.CM4_ID_SC", 36: "net.CM4_ID_SD",
        37: "net.CM4_GPIO7", 38: "net.CM4_GPIO11", 39: "net.CM4_GPIO8", 40: "net.CM4_GPIO9",
        41: "net.CM4_GPIO25", 42: "net.GND", 43: "net.GND", 44: "net.CM4_GPIO10",
        45: "net.CM4_GPIO24", 46: "net.CM4_GPIO22", 47: "net.CM4_GPIO23", 48: "net.CM4_GPIO27",
        49: "net.CM4_GPIO18", 50: "net.CM4_GPIO17", 51: "net.CM4_GPIO15", 52: "net.GND",
        53: "net.GND", 54: "net.CM4_GPIO4", 55: "net.CM4_GPIO14", 56: "net.CM4_GPIO3",
        57: "net.CM4_SD_CLK", 58: "net.CM4_GPIO2", 59: "net.GND", 60: "net.GND",
        61: "net.CM4_SD_DAT3", 62: "net.CM4_SD_CMD", 63: "net.CM4_SD_DAT0", 65: "net.GND",
        66: "net.GND", 67: "net.CM4_SD_DAT1", 69: "net.CM4_SD_DAT2", 71: "net.GND",
        74: "net.GND", 75: "net.CM4_SD_PWR_ON", 77: "net.VIN5", 78: "net.CM4_GPIO_VREF",
        79: "net.VIN5", 80: "net.CM4_SCL0", 81: "net.VIN5", 82: "net.CM4_SDA0",
        83: "net.VIN5", 84: "net.V3V3", 85: "net.VIN5", 86: "net.V3V3",
        87: "net.VIN5", 88: "net.V1V8", 89: "net.CM4_WL_NDISABLE", 90: "net.V1V8",
        91: "net.CM4_BT_NDISABLE", 92: "net.CM4_RUN_PG", 93: "net.CM4_NRPIBOOT", 95: "net.CM4_PI_LED_NPWR",
        98: "net.GND", 99: "net.CM4_GLOBAL_EN", 100: "net.CM4_NEXTRST",
      }} />
    <Cm4Connector name="J2" firstPin={101}
      pcbX={-2.5} pcbY={-17.0}
      schSheetName={sheet} schSectionName="cm4_j2" schX={5.0} schY={0}
      nets={{
        101: "net.CM4_USB_OTG_ID", 103: "net.CM4_USB_N", 104: "net.CM4_RESERVED_104", 105: "net.CM4_USB_P",
        107: "net.GND", 108: "net.GND", 109: "net.CM4_PCIE_NRST", 113: "net.GND",
        114: "net.GND", 119: "net.GND", 120: "net.GND", 125: "net.GND",
        126: "net.GND", 131: "net.GND", 132: "net.GND", 137: "net.GND",
        138: "net.GND", 143: "net.CM4_HDMI1_HOTPLUG", 144: "net.GND", 145: "net.CM4_HDMI1_SDA",
        146: "net.CM4_HDMI1_TX2_P", 147: "net.CM4_HDMI1_SCL", 148: "net.CM4_HDMI1_TX2_N", 150: "net.GND",
        151: "net.CM4_HDMI0_CEC", 152: "net.CM4_HDMI1_TX1_P", 153: "net.CM4_HDMI0_HOTPLUG", 154: "net.CM4_HDMI1_TX1_N",
        155: "net.GND", 156: "net.GND", 158: "net.CM4_HDMI1_TX0_P", 160: "net.CM4_HDMI1_TX0_N",
        161: "net.GND", 162: "net.GND", 164: "net.CM4_HDMI1_CLK_P", 166: "net.CM4_HDMI1_CLK_N",
        167: "net.GND", 168: "net.GND", 170: "net.CM4_HDMI0_TX2_P", 172: "net.CM4_HDMI0_TX2_N",
        173: "net.GND", 174: "net.GND", 176: "net.CM4_HDMI0_TX1_P", 178: "net.CM4_HDMI0_TX1_N",
        179: "net.GND", 180: "net.GND", 182: "net.CM4_HDMI0_TX0_P", 184: "net.CM4_HDMI0_TX0_N",
        185: "net.GND", 186: "net.GND", 188: "net.CM4_HDMI0_CLK_P", 190: "net.CM4_HDMI0_CLK_N",
        191: "net.GND", 192: "net.GND", 197: "net.GND", 198: "net.GND",
        199: "net.CM4_HDMI0_SDA", 200: "net.CM4_HDMI0_SCL",
      }} />
    <platedhole name="MH1" shape="circle" holeDiameter="2.7mm" outerDiameter="5.0mm"
      pcbX={-24.0} pcbY={16.5}
      connections={{ pin1: "net.GND" }} />
    <platedhole name="MH2" shape="circle" holeDiameter="2.7mm" outerDiameter="5.0mm"
      pcbX={24.0} pcbY={16.5}
      connections={{ pin1: "net.GND" }} />
    <platedhole name="MH3" shape="circle" holeDiameter="2.7mm" outerDiameter="5.0mm"
      pcbX={-24.0} pcbY={-16.5}
      connections={{ pin1: "net.GND" }} />
    <platedhole name="MH4" shape="circle" holeDiameter="2.7mm" outerDiameter="5.0mm"
      pcbX={24.0} pcbY={-16.5}
      connections={{ pin1: "net.GND" }} />
    <resistor name="R53" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-9.0} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={11.0} schY={6.6} schRotation={90}
      connections={{ pin1: "net.CM4_SD_CMD", pin2: "net.V3V3" }} />
    <resistor name="R54" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-7.95} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={12.4} schY={6.6} schRotation={90}
      connections={{ pin1: "net.CM4_SD_DAT0", pin2: "net.V3V3" }} />
    <resistor name="R55" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-6.9} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={13.8} schY={6.6} schRotation={90}
      connections={{ pin1: "net.CM4_SD_DAT1", pin2: "net.V3V3" }} />
    <resistor name="R56" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-5.85} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={15.2} schY={6.6} schRotation={90}
      connections={{ pin1: "net.CM4_SD_DAT2", pin2: "net.V3V3" }} />
    <resistor name="R57" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-4.395} pcbY={10.903} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={11.0} schY={2.2} schRotation={90}
      connections={{ pin1: "net.CM4_SD_DAT3", pin2: "net.V3V3" }} />
    <resistor name="R58" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-2.85} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={12.4} schY={2.2} schRotation={90}
      connections={{ pin1: "net.CM4_SD_PWR_ON", pin2: "net.V3V3" }} />
    <resistor name="R59" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={-2.512} pcbY={9.166} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={13.8} schY={2.2} schRotation={90}
      connections={{ pin1: "net.CM4_SDA0", pin2: "net.V3V3" }} />
    <resistor name="R60" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={-0.3} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={15.2} schY={2.2} schRotation={90}
      connections={{ pin1: "net.CM4_SCL0", pin2: "net.V3V3" }} />
    <resistor name="R61" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={0.75} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={11.0} schY={-2.2} schRotation={90}
      connections={{ pin1: "net.CM4_GPIO2", pin2: "net.V3V3" }} />
    <resistor name="R62" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={1.8} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={12.4} schY={-2.2} schRotation={90}
      connections={{ pin1: "net.CM4_GPIO3", pin2: "net.V3V3" }} />
    <resistor name="R63" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={2.85} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={11.0} schY={-6.6} schRotation={270}
      connections={{ pin1: "net.CM4_PI_LED_NPWR", pin2: "net.GND" }} />
    <resistor name="R64" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={3.9} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={13.8} schY={-2.2} schRotation={90}
      connections={{ pin1: "net.CM4_BT_NDISABLE", pin2: "net.V3V3" }} />
    <resistor name="R65" resistance="4.7k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25900"] }}
      pcbX={4.4} pcbY={-10.4} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={12.4} schY={-6.6} schRotation={270}
      connections={{ pin1: "net.CM4_PCIE_NRST", pin2: "net.GND" }} />
    <resistor name="R66" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={7.0} pcbY={7.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={15.0} schY={-6.0}
      connections={{ pin1: "net.CM4_GPIO_VREF", pin2: "net.CPU_GPIO_VREF_L" }} />
  </>
)

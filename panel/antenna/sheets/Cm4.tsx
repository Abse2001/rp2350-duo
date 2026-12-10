// CM4 connector J1 (DF40, pins 1-100), mounting holes, carrier pull-ups
import { Cm4Connector } from "../lib/Cm4Connector"

const sheet = "CM4"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

export const Cm4Sheet = () => (
  <>
    <schematicsection name="cm4_j1" displayName="J1 (CM4 pins 1-100)" {...onSheet} />
    <schematicsection name="cm4_pull" displayName="Carrier-side pull-ups" {...onSheet} />
    <Cm4Connector name="J1" firstPin={1}
      pcbX={-2.5} pcbY={17.0}
      schSheetName={sheet} schSectionName="cm4_j1" schX={-6.0} schY={0}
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
      schSheetName={sheet} schSectionName="cm4_pull" schX={7.0} schY={6.6} schRotation={90}
      connections={{ pin1: "net.CM4_SD_CMD", pin2: "net.V3V3" }} />
    <resistor name="R54" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-7.95} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={8.3} schY={6.6} schRotation={90}
      connections={{ pin1: "net.CM4_SD_DAT0", pin2: "net.V3V3" }} />
    <resistor name="R55" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-6.9} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={9.6} schY={6.6} schRotation={90}
      connections={{ pin1: "net.CM4_SD_DAT1", pin2: "net.V3V3" }} />
    <resistor name="R56" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-5.85} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={10.9} schY={6.6} schRotation={90}
      connections={{ pin1: "net.CM4_SD_DAT2", pin2: "net.V3V3" }} />
    <resistor name="R57" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-4.395} pcbY={10.903} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={7.0} schY={2.2} schRotation={90}
      connections={{ pin1: "net.CM4_SD_DAT3", pin2: "net.V3V3" }} />
    <resistor name="R58" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-2.85} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={8.3} schY={2.2} schRotation={90}
      connections={{ pin1: "net.CM4_SD_PWR_ON", pin2: "net.V3V3" }} />
    <resistor name="R59" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={-2.512} pcbY={9.166} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={9.6} schY={2.2} schRotation={90}
      connections={{ pin1: "net.CM4_SDA0", pin2: "net.V3V3" }} />
    <resistor name="R60" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={-0.3} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={10.9} schY={2.2} schRotation={90}
      connections={{ pin1: "net.CM4_SCL0", pin2: "net.V3V3" }} />
    <resistor name="R61" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={0.75} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={7.0} schY={-2.2} schRotation={90}
      connections={{ pin1: "net.CM4_GPIO2", pin2: "net.V3V3" }} />
    <resistor name="R62" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={1.8} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={8.3} schY={-2.2} schRotation={90}
      connections={{ pin1: "net.CM4_GPIO3", pin2: "net.V3V3" }} />
    <resistor name="R63" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={2.85} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={7.0} schY={-6.6} schRotation={270}
      connections={{ pin1: "net.CM4_PI_LED_NPWR", pin2: "net.GND" }} />
    <resistor name="R64" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={3.9} pcbY={10.6} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={9.6} schY={-2.2} schRotation={90}
      connections={{ pin1: "net.CM4_BT_NDISABLE", pin2: "net.V3V3" }} />
    <resistor name="R66" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={7.0} pcbY={7.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_pull" schX={9.4} schY={-6.6} schRotation={270}
      connections={{ pin1: "net.CM4_GPIO_VREF", pin2: "net.CPU_GPIO_VREF_L" }} />
  </>
)

// CM4 connector J2 (DF40, pins 101-200): USB, HDMI, PCIe reset
import { Cm4Connector } from "../lib/Cm4Connector"

const sheet = "CM4J2"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

export const Cm4J2Sheet = () => (
  <>
    <schematicsection name="cm4_j2" displayName="J2 (CM4 pins 101-200)" {...onSheet} />
    <Cm4Connector name="J2" firstPin={101}
      pcbX={-2.5} pcbY={-17.0}
      schSheetName={sheet} schSectionName="cm4_j2" schX={0} schY={0}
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
    <resistor name="R65" resistance="4.7k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25900"] }}
      pcbX={4.4} pcbY={-10.4} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cm4_j2" schX={-7.4} schY={1.8} schRotation={270}
      connections={{ pin1: "net.CM4_PCIE_NRST", pin2: "net.GND" }} />
  </>
)

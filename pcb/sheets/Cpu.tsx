// CPU RP2350B: supplies, crystal, USB, SWD/JST programming port, reset, LED
import { AOTA_B201610S3R3_101_T } from "../imports/AOTA_B201610S3R3_101_T"
import { RP2350B } from "../imports/RP2350B"
import { StandardJstSwdResetUpward } from "@tsci/tscircuit.standard-jst-programmer"
import { X322512MSB4SI } from "../imports/X322512MSB4SI"

const sheet = "CPU"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

const RP2350B_PINS = {
  topSide: { direction: "left-to-right", pins: ["VREG_AVDD"] },
  leftSide: { direction: "top-to-bottom", pins: ["IOVDD1", "IOVDD2", "IOVDD3", "IOVDD4", "IOVDD5", "IOVDD6", "IOVDD7", "IOVDD8", "ADC_AVDD", "USB_OTP_VDD", "QSPI_IOVDD", "VREG_VIN", "DVDD1", "DVDD2", "DVDD3", "VREG_FB", "VREG_LX", "VREG_PGND", "GND", "XIN", "XOUT", "RUN", "SWCLK", "SWDIO", "USB_DP", "USB_DM", "QSPI_SS", "QSPI_SCLK", "QSPI_SD0", "QSPI_SD1", "QSPI_SD2", "QSPI_SD3"] },
  rightSide: { direction: "top-to-bottom", pins: ["GPIO0", "GPIO1", "GPIO2", "GPIO3", "GPIO4", "GPIO5", "GPIO6", "GPIO7", "GPIO8", "GPIO9", "GPIO10", "GPIO11", "GPIO12", "GPIO13", "GPIO14", "GPIO15", "GPIO16", "GPIO17", "GPIO18", "GPIO19", "GPIO20", "GPIO21", "GPIO22", "GPIO23", "GPIO24", "GPIO25", "GPIO26", "GPIO27", "GPIO28", "GPIO29", "GPIO30", "GPIO31", "GPIO32", "GPIO33", "GPIO34", "GPIO35", "GPIO36", "GPIO37", "GPIO38", "GPIO39", "GPIO40_ADC0", "GPIO41_ADC1", "GPIO42_ADC2", "GPIO43_ADC3", "GPIO44_ADC4", "GPIO45_ADC5", "GPIO46_ADC6", "GPIO47_ADC7"] },
} as const

const StandardJstSwdResetUpward_PINS = {
  topSide: { direction: "left-to-right", pins: ["VOUT"] },
  rightSide: { direction: "top-to-bottom", pins: ["SWDIO", "SWCLK", "NRST"] },
  bottomSide: { direction: "left-to-right", pins: ["GND"] },
} as const

export const CpuSheet = () => (
  <>
    <schematicsection name="cpu_mcu" displayName="RP2350B" {...onSheet} />
    <schematicsection name="cpu_dec" displayName="Decoupling" {...onSheet} />
    <schematicsection name="cpu_xtal" displayName="12 MHz crystal" {...onSheet} />
    <schematicsection name="cpu_usb" displayName="USB (CM4 USB2)" {...onSheet} />
    <schematicsection name="cpu_prog" displayName="JST SH programming port" {...onSheet} />
    <schematicsection name="cpu_rst" displayName="Reset / RUN_PG" {...onSheet} />
    <schematicsection name="cpu_led" displayName="Status LED" {...onSheet} />
    <RP2350B name="U1"
      pcbX={4.6} pcbY={0.5} pcbRotation={90}
      schSheetName={sheet} schSectionName="cpu_mcu" schX={2.0} schY={-0.6} schWidth={2.6} schPinArrangement={RP2350B_PINS}
      connections={{
        IOVDD1: "net.V3V3",
        IOVDD2: "net.V3V3",
        IOVDD3: "net.V3V3",
        IOVDD4: "net.V3V3",
        IOVDD5: "net.V3V3",
        IOVDD6: "net.V3V3",
        IOVDD7: "net.V3V3",
        IOVDD8: "net.V3V3",
        DVDD1: "net.CPU_DVDD",
        DVDD2: "net.CPU_DVDD",
        DVDD3: "net.CPU_DVDD",
        ADC_AVDD: "net.V3V3",
        USB_OTP_VDD: "net.V3V3",
        QSPI_IOVDD: "net.V3V3",
        VREG_VIN: "net.V3V3",
        VREG_AVDD: "net.CPU_VREG_AVDD",
        VREG_PGND: "net.GND",
        VREG_LX: "net.CPU_VREG_LX",
        VREG_FB: "net.CPU_DVDD",
        GND: "net.GND",
        XIN: "net.CPU_XIN",
        XOUT: "net.CPU_XOUT",
        QSPI_SS: "net.CPU_QSPI_SS",
        QSPI_SCLK: "net.CPU_QSPI_SCLK",
        QSPI_SD0: "net.CPU_QSPI_SD0",
        QSPI_SD1: "net.CPU_QSPI_SD1",
        QSPI_SD2: "net.CPU_QSPI_SD2",
        QSPI_SD3: "net.CPU_QSPI_SD3",
        GPIO4: "net.CM4_GPIO26",
        GPIO3: "net.CM4_GPIO25",
        GPIO2: "net.CM4_GPIO24",
        GPIO0: "net.CM4_GPIO22",
        GPIO1: "net.CM4_GPIO23",
        GPIO5: "net.CM4_GPIO27",
        GPIO26: "net.CM4_SD_CLK",
        GPIO31: "net.CM4_SD_DAT3",
        GPIO27: "net.CM4_SD_CMD",
        GPIO28: "net.CM4_SD_DAT0",
        GPIO29: "net.CM4_SD_DAT1",
        GPIO30: "net.CM4_SD_DAT2",
        GPIO43_ADC3: "net.CPU_GPIO_VREF_L",
        GPIO7: "net.CM4_SCL0",
        GPIO6: "net.CM4_SDA0",
        GPIO44_ADC4: "net.CM4_USB_OTG_ID",
        GPIO42_ADC2: "net.CPU_HDMI1_HOTPLUG_L",
        GPIO40_ADC0: "net.CM4_HDMI1_SDA",
        GPIO18: "net.CPU_HDMI1_TX2_P_L",
        GPIO41_ADC1: "net.CM4_HDMI1_SCL",
        GPIO19: "net.CPU_HDMI1_TX2_N_L",
        GPIO16: "net.CPU_HDMI1_TX1_P_L",
        GPIO17: "net.CPU_HDMI1_TX1_N_L",
        GPIO14: "net.CPU_HDMI1_TX0_P_L",
        GPIO15: "net.CPU_HDMI1_TX0_N_L",
        GPIO12: "net.CPU_HDMI1_CLK_P_L",
        GPIO13: "net.CPU_HDMI1_CLK_N_L",
        GPIO8: "net.CPU_PSRAM_CS",
        GPIO9: "net.GPU_RUN",
        GPIO10: "net.GPU_PWR_EN",
        GPIO11: "net.CPU_LED",
        GPIO20: "net.LINK_D0",
        GPIO21: "net.LINK_D1",
        GPIO22: "net.LINK_D2",
        GPIO23: "net.LINK_D3",
        GPIO24: "net.LINK_STB",
        GPIO25: "net.LINK_RDY",
        GPIO32: "net.ESP_RXD",
        GPIO33: "net.ESP_TXD",
        GPIO34: "net.ETH_INT",
        GPIO35: "net.GPU_SWDIO",
        GPIO36: "net.ETH_MISO",
        GPIO37: "net.ETH_CS",
        GPIO38: "net.ETH_SCK",
        GPIO39: "net.ETH_MOSI",
        GPIO45_ADC5: "net.GPU_SWCLK",
        GPIO46_ADC6: "net.ESP_EN",
        GPIO47_ADC7: "net.ESP_BOOT",
        RUN: "net.CM4_RUN_PG",
        SWCLK: "net.CPU_SWCLK",
        SWDIO: "net.CPU_SWDIO",
        USB_DP: "net.CPU_USB_DP",
        USB_DM: "net.CPU_USB_DM",
      }} />
    <AOTA_B201610S3R3_101_T name="L_CPU"
      pcbX={-3.4} pcbY={2.75} pcbRotation={90}
      schSheetName={sheet} schSectionName="cpu_dec" schX={-8.8} schY={4.8}
      connections={{ pin1: "net.CPU_VREG_LX", pin2: "net.CPU_DVDD" }} />
    <resistor name="R12" resistance="33" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25105"] }}
      pcbX={-2.4} pcbY={4.3} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-6.6} schY={4.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.CPU_VREG_AVDD" }} />
    <capacitor name="C15" capacitance="4.7uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C23733"] }}
      pcbX={-2.4} pcbY={3.1} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-5.3} schY={4.6} schRotation={270}
      connections={{ pin1: "net.CPU_VREG_AVDD", pin2: "net.GND" }} />
    <capacitor name="C16" capacitance="4.7uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19666"] }}
      pcbX={1.4} pcbY={2.3} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-13.4} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C17" capacitance="4.7uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19666"] }}
      pcbX={0.635} pcbY={-0.025} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-15.2} schY={4.6} schRotation={270}
      connections={{ pin1: "net.CPU_DVDD", pin2: "net.GND" }} />
    <capacitor name="C18" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={3.4} pcbY={3.4} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-12.2} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C19" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={5.289} pcbY={3.396} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-11.0} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C20" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={6.855} pcbY={3.942} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-9.8} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C21" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={7.9} pcbY={3.1} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-8.6} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C22" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={3.4} pcbY={-2.4} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-7.4} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C23" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={5.289} pcbY={-2.396} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-6.2} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C24" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={5.354} pcbY={-3.374} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-5.0} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C25" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={7.345} pcbY={-2.389} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-3.8} schY={7.8} schRotation={270}
      connections={{ pin1: "net.V3V3", pin2: "net.GND" }} />
    <capacitor name="C26" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={3.4} pcbY={-3.7} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-13.9} schY={4.6} schRotation={270}
      connections={{ pin1: "net.CPU_DVDD", pin2: "net.GND" }} />
    <capacitor name="C27" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={4.261} pcbY={-4.694} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-12.6} schY={4.6} schRotation={270}
      connections={{ pin1: "net.CPU_DVDD", pin2: "net.GND" }} />
    <capacitor name="C28" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={6.197} pcbY={-4.336} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_dec" schX={-11.3} schY={4.6} schRotation={270}
      connections={{ pin1: "net.CPU_DVDD", pin2: "net.GND" }} />
    <X322512MSB4SI name="Y_CPU" loadCapacitance="20pF"
      pcbX={11.9} pcbY={0.5} pcbRotation={90}
      schSheetName={sheet} schSectionName="cpu_xtal" schX={-11.0} schY={-4.6}
      connections={{ pin1: "net.CPU_XIN", pin3: "net.CPU_XTAL_OUT", pin2: "net.GND", pin4: "net.GND" }} />
    <resistor name="R13" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={11.9} pcbY={-2.1} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_xtal" schX={-9.0} schY={-2.8}
      connections={{ pin1: "net.CPU_XOUT", pin2: "net.CPU_XTAL_OUT" }} />
    <capacitor name="C29" capacitance="33pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1562"] }}
      pcbX={11.2} pcbY={0.5} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_xtal" schX={-13.0} schY={-6.0} schRotation={270}
      connections={{ pin1: "net.CPU_XIN", pin2: "net.GND" }} />
    <capacitor name="C30" capacitance="33pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1562"] }}
      pcbX={12.6} pcbY={0.5} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_xtal" schX={-9.0} schY={-6.0} schRotation={270}
      connections={{ pin1: "net.CPU_XTAL_OUT", pin2: "net.GND" }} />
    <resistor name="R20" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={10.0} pcbY={7.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_rst" schX={9.6} schY={1.4} schRotation={90}
      connections={{ pin1: "net.CM4_RUN_PG", pin2: "net.V3V3" }} />
    <capacitor name="C51" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={11.0} pcbY={7.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_rst" schX={10.8} schY={1.2} schRotation={270}
      connections={{ pin1: "net.CM4_RUN_PG", pin2: "net.GND" }} />
    <resistor name="R21" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={12.0} pcbY={7.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_rst" schX={13.2} schY={0.4}
      connections={{ pin1: "net.CM4_NEXTRST", pin2: "net.CM4_RUN_PG" }} />
    <resistor name="R24" resistance="27" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25100"] }}
      pcbX={6.8} pcbY={-8.3} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_usb" schX={-11.0} schY={-9.0}
      connections={{ pin1: "net.CPU_USB_DP", pin2: "net.CM4_USB_P" }} />
    <resistor name="R25" resistance="27" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25100"] }}
      pcbX={7.8} pcbY={-8.3} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_usb" schX={-11.0} schY={-9.8}
      connections={{ pin1: "net.CPU_USB_DM", pin2: "net.CM4_USB_N" }} />
    <StandardJstSwdResetUpward name="J_PROG"
      pcbX={19.727} pcbY={-11.117}
      schSheetName={sheet} schSectionName="cpu_prog" schX={11.0} schY={6.6} schWidth={1.8} schHeight={1.6} schPinArrangement={StandardJstSwdResetUpward_PINS}
      connections={{
        VOUT: "net.VIN5",
        SWDIO: "net.CPU_SWDIO",
        GND: "net.GND",
        SWCLK: "net.CPU_SWCLK",
        NRST: "net.CM4_RUN_PG",
      }} />
    <led name="D1" color="red" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C2286"] }}
      pcbX={12.0} pcbY={6.4}
      schSheetName={sheet} schSectionName="cpu_led" schX={12.8} schY={-5.4} schRotation={270}
      connections={{ anode: "net.CPU_LED_A", cathode: "net.GND" }} />
    <resistor name="R72" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={11.67} pcbY={5.727} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_led" schX={12.8} schY={-3.6} schRotation={270}
      connections={{ pin1: "net.CPU_LED", pin2: "net.CPU_LED_A" }} />
    <testpoint name="TP12" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={26.0} pcbY={-6.4} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_prog" schX={14.4} schY={7.0}
      connections={{ pin1: "net.CPU_SWCLK" }} />
    <testpoint name="TP13" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={26.0} pcbY={-8.0} layer="bottom"
      schSheetName={sheet} schSectionName="cpu_prog" schX={14.4} schY={5.8}
      connections={{ pin1: "net.CPU_SWDIO" }} />
  </>
)

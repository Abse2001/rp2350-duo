// GPU RP2354B: supplies, crystal, run/link/activity, test points
import { AOTA_B201610S3R3_101_T } from "../imports/AOTA_B201610S3R3_101_T"
import { A_2N7002 } from "../imports/A_2N7002"
import { RP2354B } from "../imports/RP2354B"
import { ABM8_272_T3 } from "../imports/ABM8_272_T3"

const sheet = "GPU"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

const RP2354B_PINS = {
  topSide: { direction: "left-to-right", pins: ["VREG_AVDD"] },
  leftSide: { direction: "top-to-bottom", pins: ["IOVDD1", "IOVDD2", "IOVDD3", "IOVDD4", "IOVDD5", "IOVDD6", "IOVDD7", "IOVDD8", "ADC_AVDD", "USB_OTP_VDD", "QSPI_IOVDD", "VREG_VIN", "DVDD1", "DVDD2", "DVDD3", "VREG_FB", "VREG_LX", "VREG_PGND", "GND", "XIN", "XOUT", "RUN", "SWCLK", "SWDIO", "USB_DP", "USB_DM", "QSPI_SS", "QSPI_SCLK", "QSPI_SD0", "QSPI_SD1", "QSPI_SD2", "QSPI_SD3"] },
  rightSide: { direction: "top-to-bottom", pins: ["GPIO0", "GPIO1", "GPIO2", "GPIO3", "GPIO4", "GPIO5", "GPIO6", "GPIO7", "GPIO8", "GPIO9", "GPIO10", "GPIO11", "GPIO12", "GPIO13", "GPIO14", "GPIO15", "GPIO16", "GPIO17", "GPIO18", "GPIO19", "GPIO20", "GPIO21", "GPIO22", "GPIO23", "GPIO24", "GPIO25", "GPIO26", "GPIO27", "GPIO28", "GPIO29", "GPIO30", "GPIO31", "GPIO32", "GPIO33", "GPIO34", "GPIO35", "GPIO36", "GPIO37", "GPIO38", "GPIO39", "GPIO40_ADC0", "GPIO41_ADC1", "GPIO42_ADC2", "GPIO43_ADC3", "GPIO44_ADC4", "GPIO45_ADC5", "GPIO46_ADC6", "GPIO47_ADC7"] },
} as const

export const GpuSheet = () => (
  <>
    <schematicsection name="gpu_mcu" displayName="RP2354B" {...onSheet} />
    <schematicsection name="gpu_dec" displayName="Decoupling" {...onSheet} />
    <schematicsection name="gpu_xtal" displayName="12 MHz crystal" {...onSheet} />
    <schematicsection name="gpu_ctl" displayName="RUN / link / reserved" {...onSheet} />
    <schematicsection name="gpu_act" displayName="Activity LED driver" {...onSheet} />
    <schematicsection name="gpu_led" displayName="Status LED" {...onSheet} />
    <schematicsection name="gpu_tp" displayName="GPU debug test points" {...onSheet} />
    <RP2354B name="U_GPU"
      pcbX={-12.8} pcbY={0.5} pcbRotation={90}
      schSheetName={sheet} schSectionName="gpu_mcu" schX={2.0} schY={-0.6} schWidth={2.6} schPinArrangement={RP2354B_PINS}
      connections={{
        IOVDD1: "net.GPU_3V3",
        IOVDD2: "net.GPU_3V3",
        IOVDD3: "net.GPU_3V3",
        IOVDD4: "net.GPU_3V3",
        IOVDD5: "net.GPU_3V3",
        IOVDD6: "net.GPU_3V3",
        IOVDD7: "net.GPU_3V3",
        IOVDD8: "net.GPU_3V3",
        DVDD1: "net.GPU_DVDD",
        DVDD2: "net.GPU_DVDD",
        DVDD3: "net.GPU_DVDD",
        ADC_AVDD: "net.GPU_3V3",
        USB_OTP_VDD: "net.GPU_3V3",
        QSPI_IOVDD: "net.GPU_3V3",
        VREG_VIN: "net.GPU_3V3",
        VREG_AVDD: "net.GPU_VREG_AVDD",
        VREG_PGND: "net.GND",
        VREG_LX: "net.GPU_VREG_LX",
        VREG_FB: "net.GPU_DVDD",
        GND: "net.GND",
        XIN: "net.GPU_XIN",
        XOUT: "net.GPU_XOUT",
        QSPI_SS: "net.GPU_QSPI_SS",
        QSPI_SCLK: "net.GPU_QSPI_SCLK",
        QSPI_SD0: "net.GPU_QSPI_SD0",
        QSPI_SD1: "net.GPU_QSPI_SD1",
        QSPI_SD2: "net.GPU_QSPI_SD2",
        QSPI_SD3: "net.GPU_QSPI_SD3",
        GPIO4: "net.GPU_PI_NLED_ACTIVITY_L",
        GPIO41_ADC1: "net.CM4_GPIO21",
        GPIO39: "net.CM4_GPIO19",
        GPIO40_ADC0: "net.CM4_GPIO20",
        GPIO33: "net.CM4_GPIO13",
        GPIO36: "net.CM4_GPIO16",
        GPIO26: "net.CM4_GPIO6",
        GPIO32: "net.CM4_GPIO12",
        GPIO25: "net.CM4_GPIO5",
        GPIO21: "net.CM4_ID_SC",
        GPIO20: "net.CM4_ID_SD",
        GPIO27: "net.CM4_GPIO7",
        GPIO31: "net.CM4_GPIO11",
        GPIO28: "net.CM4_GPIO8",
        GPIO29: "net.CM4_GPIO9",
        GPIO30: "net.CM4_GPIO10",
        GPIO38: "net.CM4_GPIO18",
        GPIO37: "net.CM4_GPIO17",
        GPIO35: "net.CM4_GPIO15",
        GPIO24: "net.CM4_GPIO4",
        GPIO34: "net.CM4_GPIO14",
        GPIO23: "net.CM4_GPIO3",
        GPIO22: "net.CM4_GPIO2",
        GPIO6: "net.CM4_BT_NDISABLE",
        GPIO5: "net.GPU_RESERVED_L",
        GPIO45_ADC5: "net.CM4_HDMI0_CEC",
        GPIO44_ADC4: "net.GPU_HDMI0_HOTPLUG_L",
        GPIO18: "net.GPU_HDMI0_TX2_P_L",
        GPIO19: "net.GPU_HDMI0_TX2_N_L",
        GPIO16: "net.GPU_HDMI0_TX1_P_L",
        GPIO17: "net.GPU_HDMI0_TX1_N_L",
        GPIO14: "net.GPU_HDMI0_TX0_P_L",
        GPIO15: "net.GPU_HDMI0_TX0_N_L",
        GPIO12: "net.GPU_HDMI0_CLK_P_L",
        GPIO13: "net.GPU_HDMI0_CLK_N_L",
        GPIO42_ADC2: "net.CM4_HDMI0_SDA",
        GPIO43_ADC3: "net.CM4_HDMI0_SCL",
        GPIO0: "net.LINK_D0",
        GPIO1: "net.LINK_D1",
        GPIO2: "net.LINK_D2",
        GPIO3: "net.LINK_D3",
        GPIO7: "net.GPU_SPARE7",
        GPIO8: "net.GPU_SPARE8",
        GPIO9: "net.LINK_STB",
        GPIO10: "net.LINK_RDY",
        GPIO11: "net.GPU_LED",
        GPIO46_ADC6: "net.VIN5_SENSE",
        GPIO47_ADC7: "net.GPU_PSRAM_CS",
        RUN: "net.GPU_RUN",
        SWCLK: "net.GPU_SWCLK",
        SWDIO: "net.GPU_SWDIO",
      }} />
    <AOTA_B201610S3R3_101_T name="L_GPU"
      pcbX={-20.1} pcbY={6.7}
      schSheetName={sheet} schSectionName="gpu_dec" schX={-8.8} schY={4.8}
      connections={{ pin1: "net.GPU_VREG_LX", pin2: "net.GPU_DVDD" }} />
    <resistor name="R14" resistance="33" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25105"] }}
      pcbX={-19.8} pcbY={4.3} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-6.6} schY={4.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GPU_VREG_AVDD" }} />
    <capacitor name="C31" capacitance="4.7uF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C23733"] }}
      pcbX={-19.8} pcbY={3.1} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-5.3} schY={4.6} schRotation={270}
      connections={{ pin1: "net.GPU_VREG_AVDD", pin2: "net.GND" }} />
    <capacitor name="C32" capacitance="4.7uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19666"] }}
      pcbX={-16.0} pcbY={2.3} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-13.4} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C33" capacitance="4.7uF" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C19666"] }}
      pcbX={-16.765} pcbY={-0.025} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-15.2} schY={4.6} schRotation={270}
      connections={{ pin1: "net.GPU_DVDD", pin2: "net.GND" }} />
    <capacitor name="C34" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-14.0} pcbY={3.4} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-12.2} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C35" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-12.111} pcbY={3.396} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-11.0} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C36" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-10.545} pcbY={3.942} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-9.8} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C37" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-9.5} pcbY={3.1} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-8.6} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C38" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-14.0} pcbY={-2.4} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-7.4} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C39" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-12.111} pcbY={-2.396} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-6.2} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C40" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-12.046} pcbY={-3.374} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-5.0} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C41" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-10.055} pcbY={-2.389} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-3.8} schY={7.8} schRotation={270}
      connections={{ pin1: "net.GPU_3V3", pin2: "net.GND" }} />
    <capacitor name="C42" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-14.0} pcbY={-3.7} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-13.9} schY={4.6} schRotation={270}
      connections={{ pin1: "net.GPU_DVDD", pin2: "net.GND" }} />
    <capacitor name="C43" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-13.139} pcbY={-4.694} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-12.6} schY={4.6} schRotation={270}
      connections={{ pin1: "net.GPU_DVDD", pin2: "net.GND" }} />
    <capacitor name="C44" capacitance="100nF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1525"] }}
      pcbX={-11.203} pcbY={-4.336} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_dec" schX={-11.3} schY={4.6} schRotation={270}
      connections={{ pin1: "net.GPU_DVDD", pin2: "net.GND" }} />
    <ABM8_272_T3 name="Y_GPU" loadCapacitance="10pF"
      pcbX={-5.4} pcbY={-1.5} pcbRotation={90}
      schSheetName={sheet} schSectionName="gpu_xtal" schX={-11.0} schY={-4.6}
      connections={{ pin1: "net.GPU_XIN", pin3: "net.GPU_XTAL_OUT", pin2: "net.GND", pin4: "net.GND" }} />
    <resistor name="R15" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={-5.4} pcbY={-4.1} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_xtal" schX={-9.0} schY={-2.8}
      connections={{ pin1: "net.GPU_XOUT", pin2: "net.GPU_XTAL_OUT" }} />
    <capacitor name="C45" capacitance="15pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1548"] }}
      pcbX={-6.1} pcbY={-1.5} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_xtal" schX={-13.0} schY={-6.0} schRotation={270}
      connections={{ pin1: "net.GPU_XIN", pin2: "net.GND" }} />
    <capacitor name="C46" capacitance="15pF" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C1548"] }}
      pcbX={-4.7} pcbY={-1.5} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_xtal" schX={-9.0} schY={-6.0} schRotation={270}
      connections={{ pin1: "net.GPU_XTAL_OUT", pin2: "net.GND" }} />
    <resistor name="R22" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-6.859} pcbY={-3.807} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_ctl" schX={9.6} schY={7.0} schRotation={90}
      connections={{ pin1: "net.GPU_RUN", pin2: "net.GPU_3V3" }} />
    <resistor name="R23" resistance="4.7k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25900"] }}
      pcbX={-4.35} pcbY={-4.4} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_ctl" schX={10.8} schY={7.0} schRotation={270}
      connections={{ pin1: "net.LINK_RDY", pin2: "net.GND" }} />
    <resistor name="R67" doNotPlace resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={-8.0} pcbY={7.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_ctl" schX={12.0} schY={3.6}
      connections={{ pin1: "net.CM4_RESERVED_104", pin2: "net.GPU_RESERVED_L" }} />
    <resistor name="R68" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-9.0} pcbY={7.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_ctl" schX={14.4} schY={4.8} schRotation={90}
      connections={{ pin1: "net.GPU_RESERVED_L", pin2: "net.GPU_3V3" }} />
    <A_2N7002 name="Q_ACT"
      pcbX={-8.675} pcbY={7.73}
      schSheetName={sheet} schSectionName="gpu_act" schX={12.4} schY={-0.6}
      connections={{ G: "net.GPU_PI_NLED_ACTIVITY_L", S: "net.GND", D: "net.CM4_PI_NLED_ACTIVITY" }} />
    <resistor name="R69" resistance="4.7k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25900"] }}
      pcbX={-8.485} pcbY={8.644} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_act" schX={10.0} schY={-1.6} schRotation={270}
      connections={{ pin1: "net.GPU_PI_NLED_ACTIVITY_L", pin2: "net.GND" }} />
    <led name="D2" color="red" footprint="0603" supplierPartNumbers={{ jlcpcb: ["C2286"] }}
      pcbX={-19.8} pcbY={-6.2} pcbRotation={90}
      schSheetName={sheet} schSectionName="gpu_led" schX={12.8} schY={-6.0} schRotation={270}
      connections={{ anode: "net.GPU_LED_A", cathode: "net.GND" }} />
    <resistor name="R73" resistance="1k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C11702"] }}
      pcbX={-19.8} pcbY={-6.2} pcbRotation={90} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_led" schX={12.8} schY={-4.4} schRotation={270}
      connections={{ pin1: "net.GPU_LED", pin2: "net.GPU_LED_A" }} />
    <testpoint name="TP8" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={-1.6} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_tp" schX={-14.0} schY={-9.6}
      connections={{ pin1: "net.GPU_SWCLK" }} />
    <testpoint name="TP9" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={-3.2} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_tp" schX={-11.8} schY={-9.6}
      connections={{ pin1: "net.GPU_SWDIO" }} />
    <testpoint name="TP10" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={-4.8} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_tp" schX={-9.6} schY={-9.6}
      connections={{ pin1: "net.GPU_RUN" }} />
    <testpoint name="TP14" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={1.6} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_tp" schX={-7.4} schY={-9.6}
      connections={{ pin1: "net.GPU_SPARE7" }} />
    <testpoint name="TP15" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"
      pcbX={-26.0} pcbY={3.2} layer="bottom"
      schSheetName={sheet} schSectionName="gpu_tp" schX={-5.2} schY={-9.6}
      connections={{ pin1: "net.GPU_SPARE8" }} />
  </>
)

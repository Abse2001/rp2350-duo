// HSTX -> HDMI: 270R series resistors, DDC pull-ups, hot-plug, CEC

const sheet = "HDMI"
// <schematicsection> takes its sheet from schSheetName like any component
const onSheet = { schSheetName: sheet } as any

export const HdmiSheet = () => (
  <>
    <schematicsection name="hdmi1_tmds" displayName="HDMI1 TMDS (CPU HSTX)" {...onSheet} />
    <schematicsection name="hdmi1_ctl" displayName="HDMI1 DDC / HPD" {...onSheet} />
    <resistor name="R40" resistance="270" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25099"] }}
      pcbX={-3.325} pcbY={-8.17} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_tmds" schX={8.0} schY={7.0}
      connections={{ pin1: "net.CPU_HDMI1_CLK_P_L", pin2: "net.CM4_HDMI1_CLK_P" }} />
    <resistor name="R41" resistance="270" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25099"] }}
      pcbX={-1.9} pcbY={-8.3} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_tmds" schX={8.0} schY={6.2}
      connections={{ pin1: "net.CPU_HDMI1_CLK_N_L", pin2: "net.CM4_HDMI1_CLK_N" }} />
    <resistor name="R42" resistance="270" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25099"] }}
      pcbX={-0.85} pcbY={-8.3} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_tmds" schX={8.0} schY={5.4}
      connections={{ pin1: "net.CPU_HDMI1_TX0_P_L", pin2: "net.CM4_HDMI1_TX0_P" }} />
    <resistor name="R43" resistance="270" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25099"] }}
      pcbX={0.2} pcbY={-8.3} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_tmds" schX={8.0} schY={4.6}
      connections={{ pin1: "net.CPU_HDMI1_TX0_N_L", pin2: "net.CM4_HDMI1_TX0_N" }} />
    <resistor name="R44" resistance="270" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25099"] }}
      pcbX={-0.024} pcbY={-6.848} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_tmds" schX={8.0} schY={3.8}
      connections={{ pin1: "net.CPU_HDMI1_TX1_P_L", pin2: "net.CM4_HDMI1_TX1_P" }} />
    <resistor name="R45" resistance="270" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25099"] }}
      pcbX={1.25} pcbY={-8.3} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_tmds" schX={8.0} schY={3.0}
      connections={{ pin1: "net.CPU_HDMI1_TX1_N_L", pin2: "net.CM4_HDMI1_TX1_N" }} />
    <resistor name="R46" resistance="270" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25099"] }}
      pcbX={2.3} pcbY={-8.3} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_tmds" schX={8.0} schY={2.2}
      connections={{ pin1: "net.CPU_HDMI1_TX2_P_L", pin2: "net.CM4_HDMI1_TX2_P" }} />
    <resistor name="R47" resistance="270" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25099"] }}
      pcbX={3.35} pcbY={-8.3} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_tmds" schX={8.0} schY={1.4}
      connections={{ pin1: "net.CPU_HDMI1_TX2_N_L", pin2: "net.CM4_HDMI1_TX2_N" }} />
    <resistor name="R48" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={-4.25} pcbY={-7.2} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_ctl" schX={4.2} schY={-3.0} schRotation={90}
      connections={{ pin1: "net.CM4_HDMI1_SDA", pin2: "net.V3V3" }} />
    <resistor name="R49" resistance="2.2k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25879"] }}
      pcbX={-4.989} pcbY={-6.234} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_ctl" schX={5.5} schY={-3.0} schRotation={90}
      connections={{ pin1: "net.CM4_HDMI1_SCL", pin2: "net.V3V3" }} />
    <resistor name="R50" resistance="10k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25744"] }}
      pcbX={-5.611} pcbY={-10.197} pcbRotation={270} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_ctl" schX={9.8} schY={-3.0}
      connections={{ pin1: "net.CM4_HDMI1_HOTPLUG", pin2: "net.CPU_HDMI1_HOTPLUG_L" }} />
    <resistor name="R51" resistance="20k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25765"] }}
      pcbX={-7.217} pcbY={-4.83} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_ctl" schX={14.6} schY={-3.0} schRotation={270}
      connections={{ pin1: "net.CPU_HDMI1_HOTPLUG_L", pin2: "net.GND" }} />
    <resistor name="R52" resistance="100k" footprint="0402" supplierPartNumbers={{ jlcpcb: ["C25741"] }}
      pcbX={-7.217} pcbY={-5.884} layer="bottom"
      schSheetName={sheet} schSectionName="hdmi1_ctl" schX={13.0} schY={-3.0} schRotation={270}
      connections={{ pin1: "net.CM4_HDMI1_HOTPLUG", pin2: "net.GND" }} />
  </>
)

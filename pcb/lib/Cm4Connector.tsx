/**
 * Hirose DF40C-100DP-0.4V(51) plug (JLC C531031, imported with `tsci import`),
 * numbered the CM4 way and mounted on the module's BOTTOM side.
 *
 * The imported part uses Hirose numbering: pins 1..50 along the row at y = -1.355
 * (x = -9.8 .. +9.8), pins 51..100 back along the row at y = +1.355
 * (x = +9.8 .. -9.8), hold-downs 101..104.  CM4 numbering (CM4 datasheet,
 * Figure 4) alternates rows: CM4 pin (first + i) sits in column c = floor(i / 2),
 * odd CM4 pins on the y = +1.355 row, even ones on the y = -1.355 row, column 0
 * at local x = -9.8 (x = +9.8 once tscircuit mirrors the part to the bottom).
 * So: odd CM4 pin in column c -> DF40 pin 100 - c; even -> DF40 pin 1 + c.
 */
import { DF40C_100DP_0_4V_51_ } from "../imports/DF40C_100DP_0_4V_51_"

type Props = {
  name: string
  /** CM4 pin number of the first pin: 1 for J1, 101 for J2 */
  firstPin: 1 | 101
  /** net selector for each CM4 pin number that is connected */
  nets: Record<number, string>
  pcbX: number
  pcbY: number
  schX?: number
  schY?: number
  schSheetName?: string
  schSectionName?: string
}

// hold-down pads tied to GND: HOLD1 (-x,-y), HOLD2 (+x,-y), HOLD3 (-x,+y), HOLD4 (+x,+y)
const HOLD_PIN = { HOLD1: 103, HOLD2: 101, HOLD3: 104, HOLD4: 102 } as const

export const Cm4Connector = ({ name, firstPin, nets, pcbX, pcbY, schX, schY, schSheetName, schSectionName }: Props) => {
  const pinLabels: Record<string, string[]> = {}
  // a board-to-board connector only passes signals through: every pin is passive
  // and none of them is the connector's own supply or ground
  const pinAttributes: Record<string, object> = {}
  for (let p = 1; p <= 104; p++) pinAttributes[`pin${p}`] = { isPassive: true, requiresGround: false, requiresPower: false }
  const connections: Record<string, string> = {}
  for (let i = 0; i < 100; i++) {
    const cm4Pin = firstPin + i
    const col = Math.floor(i / 2)
    const df40Pin = i % 2 === 0 ? 100 - col : 1 + col
    const label = `CM4_${cm4Pin}`
    pinLabels[`pin${df40Pin}`] = [label]
    if (nets[cm4Pin]) connections[label] = nets[cm4Pin]
  }
  for (const [label, pin] of Object.entries(HOLD_PIN)) {
    pinLabels[`pin${pin}`] = [label]
    connections[label] = "net.GND"
  }
  // schematic: odd CM4 pins down the left, even pins down the right (as on the
  // CM4 datasheet pinout table), hold-downs along the bottom
  const odd = Array.from({ length: 50 }, (_, c) => `CM4_${firstPin + 2 * c}`)
  const even = Array.from({ length: 50 }, (_, c) => `CM4_${firstPin + 2 * c + 1}`)
  return (
    <DF40C_100DP_0_4V_51_
      name={name}
      layer="bottom"
      pcbX={pcbX}
      pcbY={pcbY}
      pinLabels={pinLabels as any}
      pinAttributes={pinAttributes as any}
      connections={connections as any}
      schX={schX}
      schY={schY}
      schSheetName={schSheetName}
      schSectionName={schSectionName}
      schWidth={1.6}
      schPinArrangement={{
        leftSide: { direction: "top-to-bottom", pins: odd },
        rightSide: { direction: "top-to-bottom", pins: even },
        bottomSide: { direction: "left-to-right", pins: Object.keys(HOLD_PIN) },
      } as any}
    />
  )
}

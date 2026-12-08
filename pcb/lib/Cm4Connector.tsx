/**
 * Hirose DF40C-100DP-0.4V(51) plug, numbered the CM4 way and mounted on the
 * module's BOTTOM side.
 *
 * Pad geometry comes from the JLC/EasyEDA land pattern for C531031:
 * 0.4 mm pitch, 0.20 x 0.66 mm pads, rows 2.71 mm apart, four 0.30 x 0.66 mm
 * hold-down pads at x = ±10.265 mm.
 *
 * CM4 numbering (CM4 datasheet, Figure 4, viewed from the top): odd pins on the
 * row nearer the top of the drawing, pin 1 / pin 101 at the RIGHT end.
 * tscircuit mirrors a bottom-side footprint in X, so the footprint below is
 * drawn mirrored: the first pin sits at local x = -9.8 mm and lands at
 * x = +9.8 mm once the part is flipped to the bottom.
 */
const PITCH = 0.4
const ROW_Y = 1.354963
const PAD_W = 0.2
const PAD_H = 0.66

type Props = {
  name: string
  /** CM4 pin number of the first pin: 1 for J1, 101 for J2 */
  firstPin: 1 | 101
  /** net selector for each CM4 pin number that is connected */
  nets: Record<number, string>
  pcbX: number
  pcbY: number
}

export const Cm4Connector = ({ name, firstPin, nets, pcbX, pcbY }: Props) => {
  const pinLabels: Record<string, string[]> = {}
  const connections: Record<string, string> = {}
  const pads = []
  for (let i = 0; i < 100; i++) {
    const cm4Pin = firstPin + i
    const odd = i % 2 === 0
    const col = Math.floor(i / 2)
    const x = -9.8 + col * PITCH // mirrored; becomes +9.8 .. -9.8 on the bottom
    const y = odd ? ROW_Y : -ROW_Y
    const label = `CM4_${cm4Pin}`
    pinLabels[`pin${i + 1}`] = [label]
    if (nets[cm4Pin]) connections[label] = nets[cm4Pin]
    pads.push(
      <smtpad
        key={label}
        portHints={[`pin${i + 1}`]}
        pcbX={`${x}mm`}
        pcbY={`${y}mm`}
        width={`${PAD_W}mm`}
        height={`${PAD_H}mm`}
        shape="rect"
      />,
    )
  }
  // hold-down pads, tied to ground
  const hold = [
    [-10.265029, -ROW_Y],
    [10.265029, -ROW_Y],
    [-10.265029, ROW_Y],
    [10.265029, ROW_Y],
  ]
  hold.forEach(([x, y], k) => {
    const label = `HOLD${k + 1}`
    pinLabels[`pin${101 + k}`] = [label]
    connections[label] = "net.GND"
    pads.push(
      <smtpad
        key={label}
        portHints={[`pin${101 + k}`]}
        pcbX={`${x}mm`}
        pcbY={`${y}mm`}
        width="0.3mm"
        height={`${PAD_H}mm`}
        shape="rect"
      />,
    )
  })
  return (
    <chip
      name={name}
      layer="bottom"
      pcbX={pcbX}
      pcbY={pcbY}
      manufacturerPartNumber="DF40C-100DP-0.4V(51)"
      supplierPartNumbers={{ jlcpcb: ["C531031"] }}
      pinLabels={pinLabels as any}
      connections={connections as any}
      footprint={
        <footprint>
          {pads}
          <silkscreenrect pcbX="0mm" pcbY="0mm" width="20mm" height="1.2mm" strokeWidth="0.15mm" />
          <courtyardoutline
            outline={[
              { x: -11.01, y: 1.935 },
              { x: 11.01, y: 1.935 },
              { x: 11.01, y: -1.935 },
              { x: -11.01, y: -1.935 },
              { x: -11.01, y: 1.935 },
            ]}
          />
        </footprint>
      }
      cadModel={{
        objUrl:
          "https://modelcdn.tscircuit.com/easyeda_models/assets/C531031.obj?uuid=ce99aa9c9b99479886406c51319c4718",
        stepUrl:
          "https://modelcdn.tscircuit.com/easyeda_models/assets/C531031.step?uuid=ce99aa9c9b99479886406c51319c4718",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0.0005127, y: 0.0000127, z: 0 },
      }}
    />
  )
}

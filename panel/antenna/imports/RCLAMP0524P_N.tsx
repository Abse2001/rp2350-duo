import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["pin1"],
  pin2: ["pin2"],
  pin3: ["pin3"],
  pin4: ["pin4"],
  pin5: ["pin5"],
  pin6: ["pin6"],
  pin7: ["pin7"],
  pin8: ["pin8"],
  pin9: ["pin9"],
  pin10: ["pin10"]
} as const

export const RCLAMP0524P_N = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      symbol={
        <symbol>
          <schematicpath points={[{"x":-0.6,"y":0.2},{"x":-0.9,"y":0.2}]} strokeColor="#880000" />
          <schematicpath svgPath="M -0.62 -0.02 L -0.74 0.18 L -0.88 -0.02 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":-0.64,"y":-0.14},{"x":-0.84,"y":-0.14}]} strokeColor="#880000" />
          <schematicpath svgPath="M -0.62 -0.36 L -0.74 -0.16 L -0.88 -0.36 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":-0.2,"y":0.2},{"x":-0.5,"y":0.2}]} strokeColor="#880000" />
          <schematicpath svgPath="M -0.22 -0.02 L -0.34 0.18 L -0.48 -0.02 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":-0.24,"y":-0.14},{"x":-0.46,"y":-0.14}]} strokeColor="#880000" />
          <schematicpath svgPath="M -0.22 -0.36 L -0.34 -0.16 L -0.48 -0.36 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":0.2,"y":0.06},{"x":0.14,"y":0},{"x":-0.02,"y":0},{"x":-0.08,"y":-0.06}]} strokeColor="#880000" />
          <schematicpath svgPath="M 0.18 -0.22 L 0.06 -0.02 L -0.08 -0.22 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":0.6,"y":0.2},{"x":0.3,"y":0.2}]} strokeColor="#880000" />
          <schematicpath svgPath="M 0.58 -0.02 L 0.46 0.18 L 0.32 -0.02 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":0.56,"y":-0.14},{"x":0.36,"y":-0.14}]} strokeColor="#880000" />
          <schematicpath svgPath="M 0.58 -0.36 L 0.46 -0.16 L 0.32 -0.36 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":1,"y":0.2},{"x":0.7,"y":0.2}]} strokeColor="#880000" />
          <schematicpath svgPath="M 0.98 -0.02 L 0.86 0.18 L 0.72 -0.02 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":0.96,"y":-0.14},{"x":0.74,"y":-0.14}]} strokeColor="#880000" />
          <schematicpath svgPath="M 0.98 -0.36 L 0.86 -0.16 L 0.72 -0.36 Z" strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":-0.74,"y":0.2},{"x":-0.74,"y":0.38},{"x":0.86,"y":0.38},{"x":0.86,"y":0.18}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.74,"y":-0.16},{"x":-0.74,"y":-0.02}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.34,"y":-0.16},{"x":-0.34,"y":-0.02}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.06,"y":-0.54},{"x":0.06,"y":0.38}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.46,"y":-0.16},{"x":0.46,"y":-0.02}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.86,"y":-0.16},{"x":0.86,"y":-0.02}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.86,"y":-0.36},{"x":0.86,"y":-0.54},{"x":-0.74,"y":-0.54},{"x":-0.74,"y":-0.34}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.74,"y":-0.08},{"x":-0.6,"y":-0.08},{"x":-0.6,"y":-0.5}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.34,"y":-0.08},{"x":-0.2,"y":-0.08},{"x":-0.2,"y":-0.5}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.46,"y":-0.08},{"x":0.2,"y":-0.08},{"x":0.2,"y":-0.5}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.86,"y":-0.08},{"x":0.6,"y":-0.08},{"x":0.6,"y":-0.48}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.34,"y":0.18},{"x":-0.34,"y":0.38}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.46,"y":0.2},{"x":0.46,"y":0.36}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.46,"y":-0.36},{"x":0.46,"y":-0.54}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.34,"y":-0.36},{"x":-0.34,"y":-0.54}]} strokeColor="#880000" />
          <port name="pin1" pinNumber={1} aliases={["1"]} direction="down" schX={-0.6} schY={-1} schStemLength={0.4} />
          <port name="pin2" pinNumber={2} aliases={["2"]} direction="down" schX={-0.2} schY={-1} schStemLength={0.4} />
          <port name="pin3" pinNumber={3} aliases={["3"]} direction="down" schX={0} schY={-1} schStemLength={0.4} />
          <port name="pin4" pinNumber={4} aliases={["4"]} direction="down" schX={0.2} schY={-1} schStemLength={0.4} />
          <port name="pin5" pinNumber={5} aliases={["5"]} direction="down" schX={0.6} schY={-1} schStemLength={0.4} />
          <port name="pin6" pinNumber={6} aliases={["6"]} direction="up" schX={0.6} schY={1} schStemLength={0.4} />
          <port name="pin7" pinNumber={7} aliases={["7"]} direction="up" schX={0.2} schY={1} schStemLength={0.4} />
          <port name="pin8" pinNumber={8} aliases={["8"]} direction="up" schX={0} schY={1} schStemLength={0.4} />
          <port name="pin9" pinNumber={9} aliases={["9"]} direction="up" schX={-0.2} schY={1} schStemLength={0.4} />
          <port name="pin10" pinNumber={10} aliases={["10"]} direction="up" schX={-0.6} schY={1} schStemLength={0.4} />
          <schematicpath points={[{"x":0,"y":-0.6},{"x":0,"y":-0.54}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0,"y":0.6},{"x":0,"y":0.6},{"x":0,"y":0.42},{"x":-0.08,"y":0.42}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.08,"y":0.34},{"x":-0.08,"y":-0.54}]} strokeColor="#880000" />
          <schematicpath svgPath="M 0 0.6 A 0.2 0 0 0 0 0 0.6" strokeColor="#880000" />
          <schematicpath svgPath="M -0.08 0.42 C -0.12 0.38 -0.12 0.38 -0.08 0.34" strokeColor="#880000" />
          <schematicpath svgPath="M -0.6 -0.5 C -0.64 -0.54 -0.64 -0.54 -0.6 -0.6" strokeColor="#880000" />
          <schematicpath svgPath="M -0.2 -0.5 C -0.24 -0.54 -0.24 -0.54 -0.2 -0.6" strokeColor="#880000" />
          <schematicpath svgPath="M 0.2 -0.5 C 0.14 -0.54 0.18 -0.6 0.2 -0.6" strokeColor="#880000" />
          <schematicpath svgPath="M 0.6 -0.48 C 0.56 -0.54 0.56 -0.54 0.6 -0.6" strokeColor="#880000" />
          <schematicrect schX={0.03} schY={-0.05} width={2.06} height={1.3} strokeWidth={0.02} color="#880000" />
          <schematictext schX={0.03} schY={1.22} text="{NAME}" fontSize={0.2} anchor="bottom_center" />
        </symbol>
      }
      supplierPartNumbers={{
  "jlcpcb": [
    "C316044"
  ]
}}
      manufacturerPartNumber="RCLAMP0524P-N"
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="-0.999998mm" pcbY="-0.415036mm" width="0.2800096mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin2"]} pcbX="-0.499872mm" pcbY="-0.415036mm" width="0.1999996mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin3"]} pcbX="0mm" pcbY="-0.415036mm" width="0.3999992mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin4"]} pcbX="0.500126mm" pcbY="-0.415036mm" width="0.1999996mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin5"]} pcbX="0.999998mm" pcbY="-0.415036mm" width="0.2800096mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin6"]} pcbX="0.999998mm" pcbY="0.415036mm" width="0.2800096mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin7"]} pcbX="0.500126mm" pcbY="0.415036mm" width="0.1999996mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin8"]} pcbX="0mm" pcbY="0.415036mm" width="0.3999992mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin9"]} pcbX="-0.499872mm" pcbY="0.415036mm" width="0.1999996mm" height="0.6050026mm" shape="rect" />
<smtpad portHints={["pin10"]} pcbX="-0.999998mm" pcbY="0.415036mm" width="0.2800096mm" height="0.6050026mm" shape="rect" />
<silkscreenpath route={[{"x":-1.326210200000105,"y":-0.5761989999999741},{"x":-1.326210200000105,"y":0.5761990000000878}]} />
<silkscreenpath route={[{"x":1.3262101999999913,"y":-0.5761989999999741},{"x":1.3262101999999913,"y":0.5761990000000878}]} />
<silkscreencircle pcbX="-0.999998mm" pcbY="-1.017524mm" radius="0.07493mm" />
<silkscreentext text="{NAME}" pcbX="0mm" pcbY="1.7112mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-1.5000102000000197,"y":0.9675373000000036},{"x":1.499984799999993,"y":0.9675373000000036},{"x":1.499984799999993,"y":-0.9675373000000036},{"x":-1.5000102000000197,"y":-0.9675373000000036},{"x":-1.5000102000000197,"y":0.9675373000000036}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C316044.obj?uuid=c621c5ebf1564e4cb1736da0647d163e",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C316044.step?uuid=c621c5ebf1564e4cb1736da0647d163e",
        pcbRotationOffset: 90,
        modelOriginPosition: { x: 0, y: -0.000012700000070253736, z: 0 },
      }}
      {...props}
    />
  )
}
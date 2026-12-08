import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["N_CS"],
  pin2: ["SO_IO1"],
  pin3: ["WP__IO2"],
  pin4: ["VSS"],
  pin5: ["SI_IO0"],
  pin6: ["SCLK"],
  pin7: ["N_HOLD","RESET__IO3"],
  pin8: ["VCC"]
} as const

const pinAttributes = {
  pin4: {requiresGround: true},
  pin8: {requiresPower: true}
} as const

export const GD25Q128ESIGR = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C2928891"
  ]
}}
      manufacturerPartNumber="GD25Q128ESIGR"
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="-1.905mm" pcbY="-3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin2"]} pcbX="-0.635mm" pcbY="-3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin3"]} pcbX="0.635mm" pcbY="-3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin4"]} pcbX="1.905mm" pcbY="-3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin8"]} pcbX="-1.905mm" pcbY="3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin7"]} pcbX="-0.635mm" pcbY="3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin6"]} pcbX="0.635mm" pcbY="3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin5"]} pcbX="1.905mm" pcbY="3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<silkscreenpath route={[{"x":-2.6912062000000105,"y":-2.2114001999999573},{"x":-2.6912062000000105,"y":2.211400200000071},{"x":2.691206199999897,"y":2.211400200000071},{"x":2.691206199999897,"y":-2.2114001999999573},{"x":-2.6912062000000105,"y":-2.2114001999999573}]} />
<silkscreencircle pcbX="-1.905mm" pcbY="-1.458976mm" radius="0.150114mm" />
<silkscreencircle pcbX="-2.66192mm" pcbY="-3.542284mm" radius="0.150114mm" />
<silkscreentext text="{NAME}" pcbX="-0.0635mm" pcbY="5.3434mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-2.8499947999999904,"y":4.894529700000021},{"x":2.8499947999998767,"y":4.894529700000021},{"x":2.8499947999998767,"y":-4.894529700000021},{"x":-2.8499947999999904,"y":-4.894529700000021},{"x":-2.8499947999999904,"y":4.894529700000021}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2928891.obj?uuid=fc9b9a2dc0bb4458871072ce0a00885d",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2928891.step?uuid=fc9b9a2dc0bb4458871072ce0a00885d",
        pcbRotationOffset: 90,
        modelOriginPosition: { x: -0.000012699999956566899, y: 0, z: -0.049425 },
      }}
      {...props}
    />
  )
}
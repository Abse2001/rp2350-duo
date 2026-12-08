import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["N_CS"],
  pin2: ["SO"],
  pin3: ["N_WP"],
  pin4: ["VSS"],
  pin5: ["SI"],
  pin6: ["SCLK"],
  pin7: ["N_HOLD"],
  pin8: ["VCC"]
} as const

const pinAttributes = {
  pin4: {requiresGround: true},
  pin8: {requiresPower: true}
} as const

export const GD25Q128ESIG = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C2758105"
  ]
}}
      manufacturerPartNumber="GD25Q128ESIG"
      footprint={<footprint>
        <smtpad portHints={["pin5"]} pcbX="1.905mm" pcbY="3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin6"]} pcbX="0.635mm" pcbY="3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin7"]} pcbX="-0.635mm" pcbY="3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin8"]} pcbX="-1.905mm" pcbY="3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin4"]} pcbX="1.905mm" pcbY="-3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin3"]} pcbX="0.635mm" pcbY="-3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin2"]} pcbX="-0.635mm" pcbY="-3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<smtpad portHints={["pin1"]} pcbX="-1.905mm" pcbY="-3.542284mm" width="0.6089904mm" height="2.2044914mm" radius="0.3044952mm" shape="pill" />
<silkscreenpath route={[{"x":-2.6911807999999837,"y":-2.2114001999999573},{"x":-2.6911807999999837,"y":2.2114001999999573},{"x":2.6911808000000974,"y":2.2114001999999573},{"x":2.6911808000000974,"y":-2.2114001999999573},{"x":-2.6911807999999837,"y":-2.2114001999999573}]} />
<silkscreencircle pcbX="-2.66192mm" pcbY="-3.542284mm" radius="0.150114mm" />
<silkscreencircle pcbX="-1.905mm" pcbY="-1.458976mm" radius="0.150114mm" />
<silkscreentext text="{NAME}" pcbX="-0.0635mm" pcbY="5.3434mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-2.8650062000001526,"y":4.894529700000021},{"x":2.865006200000039,"y":4.894529700000021},{"x":2.865006200000039,"y":-4.894529700000021},{"x":-2.8650062000001526,"y":-4.894529700000021},{"x":-2.8650062000001526,"y":4.894529700000021}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2758105.obj?uuid=936c9d0ec3864661aa0eabcb83a0b66e",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2758105.step?uuid=936c9d0ec3864661aa0eabcb83a0b66e",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0, y: -0.000012699999956566899, z: -0.15 },
      }}
      {...props}
    />
  )
}
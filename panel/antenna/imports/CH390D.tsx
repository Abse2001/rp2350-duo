import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["VDDK"],
  pin2: ["MDIRP"],
  pin3: ["MDIRN"],
  pin4: ["MDITP"],
  pin5: ["MDITN"],
  pin6: ["AVDD331","VDDIO"],
  pin7: ["WOL"],
  pin8: ["RSVD"],
  pin9: ["SDO","MISO"],
  pin10: ["AVDD332"],
  pin11: ["SCS"],
  pin12: ["SCK"],
  pin13: ["SDI","MOSI"],
  pin14: ["INT"],
  pin15: ["GPIO3"],
  pin16: ["LED2ACT"],
  pin17: ["LED1SPD"],
  pin18: ["RSTB"],
  pin19: ["XI"],
  pin20: ["XO"],
  pin21: ["GND"]
} as const

const pinAttributes = {
  pin6: {requiresPower: true},
  pin10: {requiresPower: true},
  pin21: {requiresGround: true}
} as const

export const CH390D = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C41380359"
  ]
}}
      manufacturerPartNumber="CH390D"
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="-0.8001mm" pcbY="-1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin2"]} pcbX="-0.40005mm" pcbY="-1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin3"]} pcbX="0mm" pcbY="-1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin4"]} pcbX="0.40005mm" pcbY="-1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin5"]} pcbX="0.8001mm" pcbY="-1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin6"]} pcbX="1.407414mm" pcbY="-0.8001mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin7"]} pcbX="1.407414mm" pcbY="-0.40005mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin8"]} pcbX="1.407414mm" pcbY="0mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin9"]} pcbX="1.407414mm" pcbY="0.40005mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin10"]} pcbX="1.407414mm" pcbY="0.8001mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin11"]} pcbX="0.8001mm" pcbY="1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin12"]} pcbX="0.40005mm" pcbY="1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin13"]} pcbX="0mm" pcbY="1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin14"]} pcbX="-0.40005mm" pcbY="1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin15"]} pcbX="-0.8001mm" pcbY="1.407414mm" width="0.1999996mm" height="0.6649974mm" shape="rect" />
<smtpad portHints={["pin16"]} pcbX="-1.407414mm" pcbY="0.8001mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin17"]} pcbX="-1.407414mm" pcbY="0.40005mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin18"]} pcbX="-1.407414mm" pcbY="0mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin19"]} pcbX="-1.407414mm" pcbY="-0.40005mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin20"]} pcbX="-1.407414mm" pcbY="-0.8001mm" width="0.6649974mm" height="0.1999996mm" shape="rect" />
<smtpad portHints={["pin21"]} pcbX="0mm" pcbY="0mm" width="1.6500094mm" height="1.6500094mm" shape="rect" />
<silkscreenpath route={[{"x":-1.5761970000000929,"y":1.1025124000000233},{"x":-1.5761970000000929,"y":1.5761970000000929},{"x":-1.1025124000000233,"y":1.5761970000000929}]} />
<silkscreenpath route={[{"x":1.5761969999998655,"y":1.1025124000000233},{"x":1.5761969999998655,"y":1.5761970000000929},{"x":1.1025123999999096,"y":1.5761970000000929}]} />
<silkscreenpath route={[{"x":-1.5761970000000929,"y":-1.1025124000000233},{"x":-1.5761970000000929,"y":-1.5761969999999792},{"x":-1.1025124000000233,"y":-1.5761969999999792}]} />
<silkscreenpath route={[{"x":1.5761969999998655,"y":-1.1025124000000233},{"x":1.5761969999998655,"y":-1.5761969999999792},{"x":1.1025123999999096,"y":-1.5761969999999792}]} />
<silkscreencircle pcbX="-0.8001mm" pcbY="-2.040128mm" radius="0.07493mm" />
<silkscreentext text="{NAME}" pcbX="-0.0127mm" pcbY="2.7526mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-1.9899127000001045,"y":1.9899127000001045},{"x":1.9899126999999908,"y":1.9899127000001045},{"x":1.9899126999999908,"y":-1.9899126999999908},{"x":-1.9899127000001045,"y":-1.9899126999999908},{"x":-1.9899127000001045,"y":1.9899127000001045}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C41380359.obj?uuid=61b6ae921434449696dbd4fc3f995851",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C41380359.step?uuid=61b6ae921434449696dbd4fc3f995851",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0, y: 0, z: -0.02 },
      }}
      {...props}
    />
  )
}
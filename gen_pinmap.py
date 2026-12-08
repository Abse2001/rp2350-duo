"""Generate the RP2350 Duo CM4 200-pin map (pinmap.json, pinmap.csv)."""
import json, csv, re, os
D = os.path.dirname(os.path.abspath(__file__))
names = {int(k): v for k, v in json.load(open(os.path.join(D, 'cm4pins.json'))).items()}

HIZ = 'Hi-Z (RP2350 reset, pads isolated)'
GPU_OFF = 'Hi-Z; GPU unpowered until CPU GPIO10 enables it'
rows = {}
def put(pin, assign, func, reset='', risk='OK', note=''):
    rows[pin] = dict(pin=pin, signal=names[pin], assign=assign, func=func, reset=reset, risk=risk, note=note)

# ---- power / ground
for p, s in names.items():
    if s == 'GND':
        put(p, 'GND', 'Ground', '—', '—')
    elif s.startswith('+5V'):
        put(p, '+5V_IN', '5 V input → TPS563201 3.3 V buck, 5 V monitor divider', '—', '—')
put(84, '+3V3', 'CM4_3.3V output (buck); 600 mA total budget for carrier', 'Off while GLOBAL_EN low', '—')
put(86, '+3V3', 'CM4_3.3V output (buck)', 'Off while GLOBAL_EN low', '—')
put(88, '+1V8', 'CM4_1.8V output (LDO from +3V3)', 'Off while GLOBAL_EN low', '—')
put(90, '+1V8', 'CM4_1.8V output (LDO from +3V3)', 'Off while GLOBAL_EN low', '—')
put(78, 'CPU GPIO43 (ADC3), sense only', 'GPIO_VREF: carrier ties it to pin 84 or 88. Module only measures it (10 k series). See IOVDD correction', 'Input', 'OK',
    'Proposed: firmware keeps GPU-owned pins Hi-Z if it reads 1.8 V')
put(99, 'Buck EN + LDO EN', 'GLOBAL_EN: 100 k pull-up to +5V on module (as CM4). Low = all module rails off', 'Pulled high', '—')
put(92, 'CPU RUN', 'RUN_PG: 10 k pull-up to +3V3 + 100 nF (power-good delay; RP2350 has its own brown-out reset). Carrier can pull low to reset CPU', 'Low until 3V3 is up, then high', 'OK')
put(93, 'CPU QSPI_SS via 1 k', 'nRPIBOOT: low at reset = CPU BOOTSEL (USB mass-storage boot). Same circuit as Pico BOOTSEL', 'Floating on carrier (jumper open)', 'OK')
put(103, 'CPU USB_DM via 27 Ω', 'USB D− (90 Ω pair), ESD array', '—', 'OK')
put(105, 'CPU USB_DP via 27 Ω', 'USB D+ (90 Ω pair), ESD array', '—', 'OK')

# ---- CPU-owned CM4 GPIO22-27 -> CPU GPIO0-5
for i, n in enumerate(range(22, 28)):
    pin = [p for p, s in names.items() if s == f'GPIO{n}'][0]
    fn = {22: 'UART0 TX / I2C0 SDA / SPI0 RX', 23: 'UART0 RX / I2C0 SCL / SPI0 CSn', 24: 'I2C1 SDA / SPI0 SCK',
          25: 'I2C1 SCL / SPI0 TX', 26: 'UART1 TX / I2C0 SDA', 27: 'UART1 RX / I2C0 SCL'}[n]
    put(pin, f'CPU GPIO{i}', f'CM4 GPIO{n} → CPU. HW: {fn}; PIO', HIZ, 'OK')

# ---- GPU-owned CM4 GPIO0-21 -> GPU GPIO20-41 (contiguous, one PIO window)
gfn = {0: 'ID_SD: I2C0 SDA (HAT EEPROM)', 1: 'ID_SC: I2C0 SCL (HAT EEPROM)', 2: 'I2C1 SDA, 1.8 k pull-up on module (as CM4)',
       3: 'I2C1 SCL, 1.8 k pull-up on module (as CM4)', 14: 'UART TX (F11 aux UART on RP2350, verify) / PIO',
       15: 'UART RX (F11 aux UART, verify) / PIO', 20: 'GPU ADC0', 21: 'GPU ADC1'}
for n in range(0, 22):
    sig = {0: 'ID_SD', 1: 'ID_SC'}.get(n, f'GPIO{n}')
    pin = [p for p, s in names.items() if s == sig][0]
    dpi = {0: 'DPI PCLK', 1: 'DPI DE', 2: 'DPI VSYNC', 3: 'DPI HSYNC'}.get(n, f'DPI D{n-4}')
    put(pin, f'GPU GPIO{n+20}', f'CM4 GPIO{n} → GPU. {gfn.get(n, "PWM / PIO")}; {dpi}', GPU_OFF, 'OK',
        '3.3 V only (GPU IOVDD fixed)')

# ---- SD card (CM4 Lite) -> CPU GPIO26-31
sd = {'SD_CLK': (26, 'SD CLK (SPI1 SCK); 4-bit PIO SDIO: CLK = D0−2'), 'SD_CMD': (27, 'SD CMD (SPI1 TX), 10 k pull-up'),
      'SD_DAT0': (28, 'SD DAT0 (SPI1 RX), 10 k pull-up'), 'SD_DAT1': (29, 'SD DAT1, 10 k pull-up'),
      'SD_DAT2': (30, 'SD DAT2, 10 k pull-up'), 'SD_DAT3': (31, 'SD DAT3 / SPI CS (software), 10 k pull-up')}
for s, (g, f) in sd.items():
    pin = [p for p, v in names.items() if v == s][0]
    put(pin, f'CPU GPIO{g}', f + '. Carrier has no pull-ups (CM4 IO Board R17/R18 not fitted)', HIZ + ' + pull-up', 'OK')
for s in ['SD_DAT4', 'SD_DAT5', 'SD_DAT6', 'SD_DAT7']:
    pin = [p for p, v in names.items() if v == s][0]
    put(pin, 'NC', '8-bit eMMC data, not used (4-bit SD only)', '—', 'OK')
put(75, '10 k to +3V3 (no GPIO)', 'SD_PWR_ON: card power always on while the module runs (the IO Board default too)', 'High', 'OK')
put(73, 'NC', 'SD_VDD_OVERRIDE: input to CM4 for 1.8 V eMMC; not supported', '—', 'OK')

# ---- CPU sideband
put(80, 'CPU GPIO7 (I2C1 SCL)', 'SCL0: carrier RTC (PCF85063A 0x51), fan ctrl (EMC2301 0x2F), CSI/DSI I2C. 1.8 k pull-up on module (as CM4; carrier has none)', HIZ + ' + 1.8 k pull-up', 'OK')
put(82, 'CPU GPIO6 (I2C1 SDA)', 'SDA0: as SCL0. 1.8 k pull-up on module', HIZ + ' + 1.8 k pull-up', 'OK')
put(21, 'GPU GPIO4 → 2N7002 drain', 'Pi_nLED_Activity (LED_nACT): open-drain, 5 V tolerant, sinks 20 mA', 'Off (gate 4.7 k pull-down)', 'OK')
put(95, '1 k to GND (no GPIO)', 'PI_LED_nPWR: held low, so the carrier power LED is lit whenever the module is powered', 'Low = LED on', 'OK')
put(100, '1 k to RUN_PG (no GPIO)', 'nEXTRST: follows RUN_PG, low in reset and high once the CPU runs, like a CM4. CM4 IO Board uses it as USB hub RESET_N', 'Low until CPU runs', 'OK')
put(101, 'CPU GPIO44', 'USB_OTG_ID: CM4 IO Board drives ~2.5 V when micro-USB is plugged in (device mode), else 0 V (host via hub)', 'Input', 'OK')
put(20, 'NC', 'EEPROM_nWP: write-protects the CM4 boot EEPROM; RP2350 Duo has none. Its CPU pin now serves Ethernet', '—', 'OK')
put(104, 'GPU GPIO5 via 1 k', 'Carrier-detect strap: official carriers leave Reserved pins open (reads high via pull-up); an RP2350 Duo carrier ties it to GND', 'Input, 10 k pull-up', 'LOW',
    'CM4 says "do not connect". Verify CM5-generation carriers leave pin 104 open')
put(97, 'NC', 'Camera_GPIO: camera power enable; dropped because RP2350 Duo cannot use a CSI camera', '—', 'OK')
put(102, 'NC', 'PCIe_CLK_nREQ: no PCIe on RP2350, so not needed. Its CPU pin now serves Ethernet', '—', 'OK')
put(109, '4.7 k to GND (no GPIO)', 'PCIe_nRST: held low so a card in the slot stays in reset (RP2350 has no PCIe)', 'Low', 'OK')
put(96, 'NC', 'AnalogIP0: CM4 PMIC analog input, IO Board J2 header only; dropped to free a pin', '—', 'OK')
put(94, 'NC', 'AnalogIP1: as AnalogIP0', '—', 'OK')
put(15, 'CH390D LED2ACT (pin 16)', 'Ethernet_nLED3 (activity): driven by the Ethernet chip; magjack LED via 470 Ω to 3.3 V on CM4 IO Board', 'Off (CH390D output high/floating)', 'OK')
put(17, 'CH390D LED1SPD (pin 17)', 'Ethernet_nLED2 (speed): low = 100 Mbit, floating = 10 Mbit', 'Off', 'OK')
put(19, 'NC', 'Ethernet_nLED1: not used on CM4 IO Board', '—', 'OK')
put(16, 'NC', 'Ethernet_SYNC_IN: CM4 IO Board J2 header; labelled 1.8 V there', '—', 'OK', 'Spare candidate (GPU GPIO8/46)')
put(18, 'NC', 'Ethernet_SYNC_OUT: as SYNC_IN', '—', 'OK', 'Spare candidate')
put(89, 'ESP32-C3 EN', 'WL_nDisable: low switches the Wi-Fi/Bluetooth module off (as CM4). 10 k pull-up + 1 µF on EN; CPU GPIO46 also drives EN (open-drain)', 'High = radio on', 'OK')
put(91, 'GPU GPIO6', 'BT_nDisable: input; low tells firmware to keep Bluetooth off (as CM4). 10 k pull-up', 'Input, pulled high', 'OK')
put(76, 'NC', 'Reserved (CM4 says do not connect)', '—', 'OK', 'Could be a second carrier-detect strap')
put(106, 'NC', 'Reserved (CM4 says do not connect)', '—', 'OK', 'Could be a second carrier-detect strap')

# ---- HDMI0 -> GPU HSTX + GPU GPIO
hd = {'HDMI0_CLK_P': 'GPU GPIO12 (HSTX)', 'HDMI0_CLK_N': 'GPU GPIO13 (HSTX)', 'HDMI0_TX0_P': 'GPU GPIO14 (HSTX)',
      'HDMI0_TX0_N': 'GPU GPIO15 (HSTX)', 'HDMI0_TX1_P': 'GPU GPIO16 (HSTX)', 'HDMI0_TX1_N': 'GPU GPIO17 (HSTX)',
      'HDMI0_TX2_P': 'GPU GPIO18 (HSTX)', 'HDMI0_TX2_N': 'GPU GPIO19 (HSTX)'}
for s, a in hd.items():
    pin = [p for p, v in names.items() if v == s][0]
    put(pin, a + ' via 270 Ω', 'DVI TMDS (100 Ω pair), low-cap ESD. Lane-to-pair order and P/N swap are set in HSTX config, final order chosen at layout', GPU_OFF, 'OK')
put(199, 'GPU GPIO42 (I2C1 SDA)', 'HDMI0 DDC SDA (EDID). 1.8 k pull-up to +3V3 on module (carrier has none), ESD', GPU_OFF, 'OK')
put(200, 'GPU GPIO43 (I2C1 SCL)', 'HDMI0 DDC SCL. 1.8 k pull-up, ESD', GPU_OFF, 'OK')
put(153, 'GPU GPIO44 (ADC4)', 'HDMI0 hot-plug: 5 V from monitor → divider (10 k / 20 k) + 100 k pull-down, ESD', GPU_OFF, 'OK')
put(151, 'GPU GPIO45', 'HDMI0 CEC: open-drain, 27 k pull-up to +3V3 (as CM4), ESD', GPU_OFF, 'OK')

# ---- HDMI1 -> CPU HSTX (second display)
hd1 = {'HDMI1_CLK_P': 'CPU GPIO12 (HSTX)', 'HDMI1_CLK_N': 'CPU GPIO13 (HSTX)', 'HDMI1_TX0_P': 'CPU GPIO14 (HSTX)',
       'HDMI1_TX0_N': 'CPU GPIO15 (HSTX)', 'HDMI1_TX1_P': 'CPU GPIO16 (HSTX)', 'HDMI1_TX1_N': 'CPU GPIO17 (HSTX)',
       'HDMI1_TX2_P': 'CPU GPIO18 (HSTX)', 'HDMI1_TX2_N': 'CPU GPIO19 (HSTX)'}
for sg, a in hd1.items():
    pin = [p for p, v in names.items() if v == sg][0]
    put(pin, a + ' via 270 Ω', 'Second display: DVI TMDS from the CPU (100 Ω pair), RCLAMP0524P ESD. Lane order set in HSTX config', HIZ, 'OK')
put(145, 'CPU GPIO40 (I2C0 SDA)', 'HDMI1 DDC SDA (EDID). 1.8 k pull-up to +3V3, ESD', HIZ, 'OK')
put(147, 'CPU GPIO41 (I2C0 SCL)', 'HDMI1 DDC SCL. 1.8 k pull-up, ESD', HIZ, 'OK')
put(143, 'CPU GPIO42 (ADC2)', 'HDMI1 hot-plug: 5 V from monitor → 10 k / 20 k divider + 100 k pull-down, ESD', HIZ, 'OK')
put(149, 'NC', 'HDMI1 CEC: no pin left; HDMI0 has CEC', '—', 'OK')

# ---- Ethernet 10/100 via CH390D (pairs 0 and 1 only)
eth = {'Ethernet_Pair0_P': 'CH390D MDITP (pin 4)', 'Ethernet_Pair0_N': 'CH390D MDITN (pin 5)',
       'Ethernet_Pair1_P': 'CH390D MDIRP (pin 2)', 'Ethernet_Pair1_N': 'CH390D MDIRN (pin 3)'}
for sg, a in eth.items():
    pin = [p for p, v in names.items() if v == sg][0]
    put(pin, a, '10/100 Ethernet, 100 Ω pair to carrier magjack. CH390D has the 50 Ω terminations built in (no resistors); Auto-MDIX', 'PHY idle', 'OK',
        'Carrier magjack centre taps must go to GND via caps only (CM4 IO Board: yes)')

# ---- risky dedicated-hardware pins left unconnected in v1
risky = {
 'Ethernet_Pair': 'Unused gigabit pairs 2/3. Ethernet magjack transformer winding: P and N are DC-shorted through ~1 Ω; TPD4EUSB30 ESD on carrier. Driving P≠N shorts two GPIOs',
 'PCIe_RX': 'PCIe slot RX (carrier AC-coupling caps); a card drives these',
 'PCIe_TX': 'PCIe slot TX; CM4 has the AC caps on-module, carrier wires straight to slot',
 'PCIe_CLK': 'PCIe slot REFCLK, straight to slot',
 'CAM': 'CSI FPC connector, direct. An attached camera drives these (1.2 V-class D-PHY)',
 'DSI': 'DSI FPC connector, direct. An attached display receives these',
 'HDMI1_TX': 'HDMI1 connector, direct. The monitor terminates each line with 50 Ω to 3.3 V, so driving low sinks ~60 mA',
 'HDMI1_CLK': 'HDMI1 connector, direct (50 Ω to 3.3 V termination in the monitor)',
 'HDMI1_': 'HDMI1 connector low-speed line (5 V from monitor on HPD/DDC)',
 'VDAC': 'Composite video out (TV_OUT on carrier J2 header)',
}
for p, s in names.items():
    if p in rows: continue
    for k, why in risky.items():
        if s.startswith(k):
            put(p, 'NC', why, '—', 'HIGH if used', 'Left unconnected in v1; policy is the user\'s call')
            break
missing = [p for p in names if p not in rows]
assert not missing, [(p, names[p]) for p in missing]
out = [rows[p] for p in sorted(rows)]
json.dump(out, open(os.path.join(D, 'pinmap.json'), 'w'), indent=1)
with open(os.path.join(D, 'pinmap.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

# checks: no RP2350 GPIO used twice per chip
use = {}
for r in out:
    for chip, g in re.findall(r'(CPU|GPU) GPIO(\d+)', r['assign']):
        use.setdefault((chip, int(g)), []).append(r['pin'])
dup = {k: v for k, v in use.items() if len(v) > 1}
assert not dup, dup
from collections import Counter
print(Counter(r['assign'].split()[0] if r['assign'] in ('GND','NC') else ('CPU' if r['assign'].startswith('CPU') else 'GPU' if r['assign'].startswith('GPU') else 'power/ctl') for r in out))
print('CPU GPIOs on connector:', sorted(g for c, g in use if c == 'CPU'))
print('GPU GPIOs on connector:', sorted(g for c, g in use if c == 'GPU'))

# ---- on-module GPIO use (not on the CM4 connector)
ONMOD = {
 'CPU': {8: 'PSRAM CS1 (QMI), 1 k pull-up', 9: 'GPU RUN (10 k pull-up to GPU_VDD)', 10: 'GPU power enable (4.7 k pull-down: GPU off at reset)',
         11: 'CPU status LED', 20: 'Link D0 → GPU GPIO0', 21: 'Link D1 → GPU GPIO1', 22: 'Link D2 → GPU GPIO2', 23: 'Link D3 → GPU GPIO3',
         24: 'Link strobe → GPU GPIO9', 25: 'Link ready ← GPU GPIO10 (4.7 k pull-down)',
         32: 'UART0 TX → ESP32-C3 U0RXD (Wi-Fi/Bluetooth)', 33: 'UART0 RX ← ESP32-C3 U0TXD',
         34: 'Ethernet INT ← CH390D', 35: 'GPU SWDIO + test pad', 36: 'Ethernet SPI0 RX ← CH390D SDO', 37: 'Ethernet SPI CS → CH390D SCS',
         38: 'Ethernet SPI0 SCK → CH390D', 39: 'Ethernet SPI0 TX → CH390D SDI', 45: 'GPU SWCLK + test pad',
         46: 'ESP32-C3 EN (open-drain; lets the CPU reset the radio)', 47: 'ESP32-C3 GPIO9 boot strap (low at reset = firmware-update mode)'},
 'GPU': {0: 'Link D0 ← CPU GPIO20', 1: 'Link D1 ← CPU GPIO21', 2: 'Link D2 ← CPU GPIO22', 3: 'Link D3 ← CPU GPIO23',
         7: 'Spare → test pad', 8: 'Spare → test pad', 9: 'Link strobe ← CPU GPIO24', 10: 'Link ready → CPU GPIO25',
         11: 'GPU status LED', 46: 'ADC6: +5V monitor (100 k / 100 k divider)', 47: 'PSRAM CS1 (QMI), 10 k pull-up'},
}
chipmap = {}
for chip in ('CPU', 'GPU'):
    m = {}
    for (c, g), pins in use.items():
        if c == chip:
            m[g] = 'CM4 pin %d %s' % (pins[0], names[pins[0]])
    for g, txt in ONMOD[chip].items():
        assert g not in m, (chip, g, m.get(g), txt)
        m[g] = txt
    missing = [g for g in range(48) if g not in m]
    assert not missing, (chip, 'unused', missing)
    chipmap[chip] = [m[g] for g in range(48)]
json.dump(chipmap, open(os.path.join(D, 'chipmap.json'), 'w'), indent=1)
print('all 96 GPIOs assigned once')

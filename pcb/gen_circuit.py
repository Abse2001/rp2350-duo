"""Generate index.tsx (RP2350 Duo circuit + placement) from ../pinmap.json.

Every CM4-side net comes from the approved pin map; this script adds the
on-module circuitry and the placement. Run: python3 gen_circuit.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PINMAP = json.load(open(os.path.join(HERE, '..', 'pinmap.json')))

# ---------------------------------------------------------------- geometry
BOARD_W, BOARD_H = 55.0, 40.0
HOLES = [(-24.0, 16.5), (24.0, 16.5), (-24.0, -16.5), (24.0, -16.5)]
J1_POS = (-2.5, 17.0)   # CM4 datasheet Fig. 4: connector centre 25 mm from left edge, 3 mm from long edge
J2_POS = (-2.5, -17.0)


def sig_net(sig):
    """Net name for a CM4 signal."""
    return 'CM4_' + re.sub(r'[^A-Za-z0-9]', '_', sig).strip('_').upper()


# ---------------------------------------------------------------- CM4 pin nets
cm4_net = {}
for r in PINMAP:
    p, s, a = r['pin'], r['signal'], r['assign']
    if s == 'GND':
        cm4_net[p] = 'GND'
    elif s.startswith('+5V'):
        cm4_net[p] = 'VIN5'
    elif s.startswith('CM4_3.3V'):
        cm4_net[p] = 'V3V3'
    elif s.startswith('CM4_1.8V'):
        cm4_net[p] = 'V1V8'
    elif a == 'NC':
        continue
    else:
        cm4_net[p] = sig_net(s)


def cm4(sig):
    """Net of a CM4 signal by name (must be connected)."""
    for r in PINMAP:
        if r['signal'] == sig:
            n = cm4_net.get(r['pin'])
            assert n, f'{sig} is not connected in the pin map'
            return n
    raise KeyError(sig)


# ---------------------------------------------------------------- components
parts = []          # JSX strings
nets_used = set()
counters = {}


def ref(prefix):
    counters[prefix] = counters.get(prefix, 0) + 1
    return f'{prefix}{counters[prefix]}'


def place(x, y, rot=0, layer='top'):
    s = f'pcbX={{{x}}} pcbY={{{y}}}'
    if rot:
        s += f' pcbRotation={{{rot}}}'
    if layer == 'bottom':
        s += ' layer="bottom"'
    return s


def conn(d):
    for v in d.values():
        nets_used.add(v)
    return 'connections={{' + ', '.join(f'"{k}": "net.{v}"' for k, v in d.items()) + '}}'


def R(val, a, b, x, y, rot=0, layer='bottom', fp='0402', name=None):
    n = name or ref('R')
    parts.append(f'<resistor name="{n}" resistance="{val}" footprint="{fp}" {place(x, y, rot, layer)} {conn({"pin1": a, "pin2": b})} />')
    return n


def C(val, a, b, x, y, rot=0, layer='bottom', fp='0402', name=None):
    n = name or ref('C')
    parts.append(f'<capacitor name="{n}" capacitance="{val}" footprint="{fp}" {place(x, y, rot, layer)} {conn({"pin1": a, "pin2": b})} />')
    return n


def L(val, a, b, x, y, rot=0, layer='top', fp='0806', mpn=None, lcsc=None):
    n = ref('L')
    extra = ''
    if mpn:
        extra += f' manufacturerPartNumber="{mpn}"'
    if lcsc:
        extra += f' supplierPartNumbers={{{{ jlcpcb: ["{lcsc}"] }}}}'
    parts.append(f'<inductor name="{n}" inductance="{val}" footprint="{fp}"{extra} {place(x, y, rot, layer)} {conn({"pin1": a, "pin2": b})} />')
    return n


def TP(net, x, y, layer='bottom'):
    n = ref('TP')
    parts.append(f'<testpoint name="{n}" footprintVariant="pad" padShape="circle" padDiameter="1mm" {place(x, y, 0, layer)} {conn({"pin1": net})} />')
    return n


def LED(color, anode, cathode, x, y, layer='top'):
    n = ref('D')
    parts.append(f'<led name="{n}" color="{color}" footprint="0603" {place(x, y, 0, layer)} {conn({"anode": anode, "cathode": cathode})} />')
    return n


def chip(comp, name, x, y, connections, rot=0, layer='top'):
    parts.append(f'<{comp} name="{name}" {place(x, y, rot, layer)} {conn(connections)} />')


def rp_label(g):
    return f'GPIO{g}_ADC{g - 40}' if g >= 40 else f'GPIO{g}'


# ================================================================ power
# 3.3 V main buck (U_3V3), 1.8 V buck (U_1V8), GPU 3.3 V buck (U_GPU_PWR); all TPS563201 from +5 V.
# Vout = 0.768 V * (1 + Rtop / Rbot), Rbot = 10 k: 3.3 V -> 33 k, 1.8 V -> 13.3 k
def buck(name, out, en, x, y, rtop, rot=0):
    sw, bst, fb = f'{name}_SW', f'{name}_BST', f'{name}_FB'
    chip('TPS563201DDCR', name, x, y, {'VIN': 'VIN5', 'GND': 'GND', 'EN': en, 'SW': sw, 'VBST': bst, 'VFB': fb}, rot)
    L('2.2uH', sw, out, x + 3.4, y, 90, 'top', '1008', 'WPN252012H2R2MT', 'C279927')
    C('100nF', bst, sw, x, y + 2.2, 0, 'top')
    C('10uF', 'VIN5', 'GND', x - 2.8, y, 90, 'top', '0805')
    C('22uF', out, 'GND', x + 6.6, y + 0.8, 90, 'top', '0805')
    C('22uF', out, 'GND', x + 6.6, y - 1.6, 90, 'top', '0805')
    R(rtop, out, fb, x, y - 2.3, 0, 'top')
    R('10k', fb, 'GND', x + 1.6, y - 2.3, 0, 'top')


buck('U_3V3', 'V3V3', 'EN_3V3', -19.5, 11.5, '33k')
buck('U_1V8', 'V1V8', 'EN_1V8', -9.0, 11.0, '13.3k')
buck('U_GPU_PWR', 'GPU_3V3', 'GPU_PWR_EN', -23.0, -9.0, '33k', 0)
# GLOBAL_EN: 100 k pull-up to +5 V like a CM4; feeds 3.3 V buck EN through 10 k so the
# ESP32-C3 can also hold the module off (wake-on-wireless) via Q_PWR.
R('100k', cm4('GLOBAL_EN'), 'VIN5', -15.0, 13.4, 0, 'bottom')
R('10k', cm4('GLOBAL_EN'), 'EN_3V3', -16.6, 13.4, 0, 'bottom')
R('100k', 'EN_1V8', 'V3V3', -6.4, 13.4, 0, 'bottom')        # 1.8 V starts after 3.3 V
R('4.7k', 'GPU_PWR_EN', 'GND', -18.0, -12.5, 0, 'bottom')   # GPU off at reset
# always-on 3.3 V for the ESP32-C3 (LDO, enabled by GLOBAL_EN)
chip('ME6211C33M5G_N', 'U_ESP_LDO', 16.0, -12.0, {'VIN': 'VIN5', 'VSS': 'GND', 'CE': cm4('GLOBAL_EN'), 'VOUT': 'ESP_3V3'})
C('1uF', 'VIN5', 'GND', 13.6, -12.0, 90, 'top')
C('10uF', 'ESP_3V3', 'GND', 18.6, -12.0, 90, 'top', '0805')
# wake-on-wireless: ESP IO3 high -> Q_PWR pulls EN_3V3 low (module off)
parts.append(f'<A_2N7002 name="Q_PWR" {place(13.0, -9.2)} {conn({"G": "ESP_PWR_OFF", "S": "GND", "D": "EN_3V3"})} />')
R('100k', 'ESP_PWR_OFF', 'GND', 13.0, -7.3, 0, 'top')

# ================================================================ RP2350B x2
CHIPMAP = json.load(open(os.path.join(HERE, '..', 'chipmap.json')))


def rp2350(name, rail, core, x, y, prefix, extra):
    c = {}
    for i in range(1, 9):
        c[f'IOVDD{i}'] = rail
    for i in range(1, 4):
        c[f'DVDD{i}'] = core
    c.update({'ADC_AVDD': rail, 'USB_OTP_VDD': rail, 'QSPI_IOVDD': rail, 'VREG_VIN': rail,
              'VREG_AVDD': f'{prefix}_VREG_AVDD', 'VREG_PGND': 'GND', 'VREG_LX': f'{prefix}_VREG_LX',
              'VREG_FB': core, 'GND': 'GND', 'XIN': f'{prefix}_XIN', 'XOUT': f'{prefix}_XOUT',
              'QSPI_SS': f'{prefix}_QSPI_SS', 'QSPI_SCLK': f'{prefix}_QSPI_SCLK', 'QSPI_SD0': f'{prefix}_QSPI_SD0',
              'QSPI_SD1': f'{prefix}_QSPI_SD1', 'QSPI_SD2': f'{prefix}_QSPI_SD2', 'QSPI_SD3': f'{prefix}_QSPI_SD3'})
    c.update(extra)
    chip('RP2350B', name, x, y, c, 90)
    # core regulator, decoupling (mostly underneath, bottom side)
    L('3.3uH', f'{prefix}_VREG_LX', core, x - 6.6, y - 4.0, 0, 'top', '0806', 'AOTA-B201610S3R3-101-T')
    R('33', rail, f'{prefix}_VREG_AVDD', x + 4.2, y - 6.6, 0, 'bottom')
    C('4.7uF', f'{prefix}_VREG_AVDD', 'GND', x + 4.2, y - 7.6, 0, 'bottom')
    C('4.7uF', rail, 'GND', x - 4.2, y - 6.6, 0, 'bottom', '0603')
    C('4.7uF', core, 'GND', x - 4.2, y - 7.8, 0, 'bottom', '0603')
    for k in range(8):
        C('100nF', rail, 'GND', x - 4.0 + k * 1.15, y + 6.4, 90, 'bottom')
    for k in range(3):
        C('100nF', core, 'GND', x - 2.3 + k * 1.15, y - 6.6, 90, 'bottom')
    # 12 MHz crystal, 1 k series on XOUT, load caps (value to verify against crystal CL)
    parts.append(f'<X322512MSB4SI name="Y_{prefix}" {place(x + 7.8, y - 5.4, 90)} '
                 f'{conn({"pin1": f"{prefix}_XIN", "pin3": f"{prefix}_XTAL_OUT", "pin2": "GND", "pin4": "GND"})} />')
    R('1k', f'{prefix}_XOUT', f'{prefix}_XTAL_OUT', x + 6.0, y - 7.9, 0, 'bottom')
    C('33pF', f'{prefix}_XIN', 'GND', x + 9.8, y - 4.4, 90, 'bottom')
    C('33pF', f'{prefix}_XTAL_OUT', 'GND', x + 9.8, y - 6.4, 90, 'bottom')


def gpio_map(chipname, prefix):
    """Connections for every GPIO from chipmap/pinmap."""
    m = {}
    for r in PINMAP:
        for c, g in re.findall(r'(CPU|GPU) GPIO(\d+)', r['assign']):
            if c == chipname:
                m[rp_label(int(g))] = 'CM4_SIDE:' + r['signal']
    return m


# connector-side nets for each chip GPIO. Some go through series parts (HDMI 270 R,
# carrier-detect 1 k, GPIO_VREF 10 k, LED FET); those get a local net here.
cpu = {}
gpu = {}
for r in PINMAP:
    for c, g in re.findall(r'(CPU|GPU) GPIO(\d+)', r['assign']):
        g = int(g)
        tgt = cpu if c == 'CPU' else gpu
        sig = r['signal']
        a = r['assign']
        if 'via 270' in a or 'HOTPLUG' in sig or 'via 1 k' in a or sig == 'GPIO_VREF' or '2N7002' in a:
            tgt[rp_label(g)] = f'{c}_{re.sub(r"[^A-Za-z0-9]", "_", sig).upper()}_L'
        else:
            tgt[rp_label(g)] = cm4(sig)

# on-module CPU GPIOs
cpu.update({rp_label(8): 'CPU_PSRAM_CS', rp_label(9): 'GPU_RUN', rp_label(10): 'GPU_PWR_EN', rp_label(11): 'CPU_LED',
            rp_label(20): 'LINK_D0', rp_label(21): 'LINK_D1', rp_label(22): 'LINK_D2', rp_label(23): 'LINK_D3',
            rp_label(24): 'LINK_STB', rp_label(25): 'LINK_RDY', rp_label(32): 'ESP_RXD', rp_label(33): 'ESP_TXD',
            rp_label(34): 'ETH_INT', rp_label(35): 'GPU_SWDIO', rp_label(36): 'ETH_MISO', rp_label(37): 'ETH_CS',
            rp_label(38): 'ETH_SCK', rp_label(39): 'ETH_MOSI', rp_label(45): 'GPU_SWCLK',
            'RUN': cm4('RUN_PG'), 'SWCLK': 'CPU_SWCLK', 'SWDIO': 'CPU_SWDIO', 'USB_DP': 'CPU_USB_DP', 'USB_DM': 'CPU_USB_DM'})
gpu.update({rp_label(0): 'LINK_D0', rp_label(1): 'LINK_D1', rp_label(2): 'LINK_D2', rp_label(3): 'LINK_D3',
            rp_label(4): 'ESP_EN', rp_label(5): 'ESP_BOOT', rp_label(7): 'GPU_SPARE7', rp_label(8): 'GPU_SPARE8',
            rp_label(9): 'LINK_STB', rp_label(10): 'LINK_RDY', rp_label(11): 'GPU_LED', rp_label(46): 'VIN5_SENSE',
            rp_label(47): 'GPU_PSRAM_CS', 'RUN': 'GPU_RUN', 'SWCLK': 'GPU_SWCLK', 'SWDIO': 'GPU_SWDIO',
            'USB_DP': 'GPU_USB_DP', 'USB_DM': 'GPU_USB_DM'})
assert len([k for k in cpu if k.startswith('GPIO')]) == 48, len(cpu)
assert len([k for k in gpu if k.startswith('GPIO')]) == 48, len(gpu)

CPU_X, CPU_Y = 7.0, 0.5
GPU_X, GPU_Y = -12.0, 0.5
rp2350('U1', 'V3V3', 'CPU_DVDD', CPU_X, CPU_Y, 'CPU', cpu)
rp2350('U_GPU', 'GPU_3V3', 'GPU_DVDD', GPU_X, GPU_Y, 'GPU', gpu)

# memories: flash on top (SOIC-8 is 2.16 mm tall), PSRAM on the bottom (USON, 0.55 mm)
def memories(prefix, rail, fx, fy, px, py, cs, cs_pull):
    q = lambda s: f'{prefix}_QSPI_{s}'
    chip('GD25Q128ESIG', f'U_FL_{prefix}', fx, fy, {'N_CS': q('SS'), 'SO': q('SD1'), 'N_WP': q('SD2'), 'VSS': 'GND',
                                                     'SI': q('SD0'), 'SCLK': q('SCLK'), 'N_HOLD': q('SD3'), 'VCC': rail}, 90)
    C('100nF', rail, 'GND', fx + 3.6, fy + 3.4, 0, 'top')
    chip('APS6404L_3SQR_ZR', f'U_PS_{prefix}', px, py, {'CE': cs, 'SO': q('SD1'), 'SIO2': q('SD2'), 'VSS': 'GND',
                                                        'SI': q('SD0'), 'SCLK': q('SCLK'), 'SIO3': q('SD3'), 'VDD': rail, 'EP': 'GND'}, 0, 'bottom')
    C('100nF', rail, 'GND', px + 2.4, py, 90, 'bottom')
    R(cs_pull, cs, rail, px - 2.4, py, 90, 'bottom')


memories('CPU', 'V3V3', -3.2, 7.0, -3.2, 2.0, 'CPU_PSRAM_CS', '1k')
memories('GPU', 'GPU_3V3', -23.6, 3.0, -23.6, -2.6, 'GPU_PSRAM_CS', '10k')

# boot: nRPIBOOT -> 1 k -> CPU QSPI_SS (BOOTSEL); GPU boot strap only on a test pad
R('1k', cm4('nRPIBOOT'), 'CPU_QSPI_SS', -0.6, 10.6, 90, 'bottom')
R('1k', 'GPU_QSPI_SS', 'GPU_BOOT_TP', -20.6, 7.6, 90, 'bottom')
TP('GPU_BOOT_TP', -20.6, 9.6)
# RUN_PG: 10 k pull-up + 100 nF power-good delay; nEXTRST follows it through 1 k
R('10k', cm4('RUN_PG'), 'V3V3', 12.4, 13.6, 0, 'bottom')
C('100nF', cm4('RUN_PG'), 'GND', 12.4, 12.6, 0, 'bottom')
R('1k', cm4('nEXTRST'), cm4('RUN_PG'), 14.0, 13.6, 0, 'bottom')
# GPU RUN pull-up, link-ready pull-down
R('10k', 'GPU_RUN', 'GPU_3V3', -5.0, -3.0, 90, 'bottom')
R('4.7k', 'LINK_RDY', 'GND', -1.2, -3.0, 90, 'bottom')

# ================================================================ USB
R('27', 'CPU_USB_DP', cm4('USB_P'), 7.6, -12.4, 90, 'bottom')
R('27', 'CPU_USB_DM', cm4('USB_N'), 8.6, -12.4, 90, 'bottom')
parts.append(f'<RCLAMP0524P_N name="D_ESD_USB" {place(8.0, -14.0, 0, "bottom")} '
             f'{conn({"pin1": cm4("USB_P"), "pin2": cm4("USB_N"), "pin3": "GND", "pin8": "GND"})} />')

# ================================================================ HDMI x2
def hdmi(port, chipname, gx, base_x):
    pre = f'HDMI{port}'
    lanes = ['CLK_P', 'CLK_N', 'TX0_P', 'TX0_N', 'TX1_P', 'TX1_N', 'TX2_P', 'TX2_N']
    for k, lane in enumerate(lanes):
        sig = f'{pre}_{lane}'
        local = f'{chipname}_{sig}_L'
        R('270', local, cm4(sig), base_x + k * 0.9, -12.6, 90, 'bottom')
    for half in range(2):
        pins = {}
        for j, pn in enumerate(['pin1', 'pin2', 'pin4', 'pin5']):
            pins[pn] = cm4(f'{pre}_{lanes[half * 4 + j]}')
        pins['pin3'] = 'GND'
        pins['pin8'] = 'GND'
        parts.append(f'<RCLAMP0524P_N name="D_{pre}_{half}" {place(base_x + 1.4 + half * 3.6, -10.4, 0, "bottom")} {conn(pins)} />')
    # DDC pull-ups, hot-plug divider, CEC
    R('1.8k', cm4(f'{pre}_SDA'), 'V3V3', base_x - 1.6, -10.0, 90, 'bottom')
    R('1.8k', cm4(f'{pre}_SCL'), 'V3V3', base_x - 2.6, -10.0, 90, 'bottom')
    hp = f'{chipname}_{pre}_HOTPLUG_L'
    R('10k', cm4(f'{pre}_HOTPLUG'), hp, base_x - 1.6, -12.4, 90, 'bottom')
    R('20k', hp, 'GND', base_x - 2.6, -12.4, 90, 'bottom')
    R('100k', cm4(f'{pre}_HOTPLUG'), 'GND', base_x - 3.6, -12.4, 90, 'bottom')
    ls = {'pin1': cm4(f'{pre}_SDA'), 'pin2': cm4(f'{pre}_SCL'), 'pin4': cm4(f'{pre}_HOTPLUG'), 'pin3': 'GND', 'pin8': 'GND'}
    if port == 0:
        ls['pin5'] = cm4('HDMI0_CEC')
        R('27k', cm4('HDMI0_CEC'), 'V3V3', base_x - 3.6, -10.0, 90, 'bottom')
    parts.append(f'<RCLAMP0524P_N name="D_{pre}_LS" {place(base_x - 2.6, -8.0, 0, "bottom")} {conn(ls)} />')


hdmi(0, 'GPU', GPU_X, -15.5)
hdmi(1, 'CPU', CPU_X, -4.0)

# ================================================================ SD card pull-ups, carrier I2C, header I2C pull-ups
for i, sig in enumerate(['SD_CMD', 'SD_DAT0', 'SD_DAT1', 'SD_DAT2', 'SD_DAT3']):
    R('10k', cm4(sig), 'V3V3', -8.4 + i * 0.9, 13.4, 90, 'bottom')
R('10k', cm4('SD_PWR_ON'), 'V3V3', -3.6, 13.4, 90, 'bottom')
R('1.8k', cm4('SDA0'), 'V3V3', -2.7, 13.4, 90, 'bottom')
R('1.8k', cm4('SCL0'), 'V3V3', -1.8, 13.4, 90, 'bottom')
R('1.8k', cm4('GPIO2'), 'V3V3', 0.9, 13.4, 90, 'bottom')
R('1.8k', cm4('GPIO3'), 'V3V3', 1.8, 13.4, 90, 'bottom')

# ================================================================ misc CM4 sideband
R('1k', cm4('PI_LED_nPWR'), 'GND', 2.7, 13.4, 90, 'bottom')
R('4.7k', cm4('PCIe_nRST'), 'GND', 5.0, -13.0, 90, 'bottom')
R('10k', cm4('GPIO_VREF'), 'CPU_GPIO_VREF_L', 15.6, 4.6, 90, 'bottom')
R('1k', cm4('Reserved') if False else 'CM4_RESERVED_104', 'CPU_RESERVED_L', 16.6, 4.6, 90, 'bottom')
R('10k', 'CPU_RESERVED_L', 'V3V3', 17.6, 4.6, 90, 'bottom')
# LED_nACT: open-drain FET
parts.append(f'<A_2N7002 name="Q_ACT" {place(4.2, 12.6)} {conn({"G": "CPU_PI_NLED_ACTIVITY_L", "S": "GND", "D": cm4("Pi_nLED_Activity")})} />')
R('4.7k', 'CPU_PI_NLED_ACTIVITY_L', 'GND', 4.2, 10.8, 0, 'top')
# BT_nDisable pull-up
R('10k', cm4('BT_nDisable'), 'V3V3', 3.6, 13.4, 90, 'bottom')
# +5 V monitor divider into GPU ADC6
R('100k', 'VIN5', 'VIN5_SENSE', -26.0, -4.0, 90, 'bottom')
R('100k', 'VIN5_SENSE', 'GND', -26.0, -6.0, 90, 'bottom')
# status LEDs
LED('green', 'CPU_LED_A', 'GND', 12.6, 7.6)
R('1k', 'CPU_LED', 'CPU_LED_A', 12.6, 6.0, 0, 'top')
LED('green', 'GPU_LED_A', 'GND', -18.4, 7.0)
R('1k', 'GPU_LED', 'GPU_LED_A', -18.4, 5.4, 0, 'top')

# ================================================================ Ethernet: CH390D
chip('CH390D', 'U_ETH', 12.0, 11.0, {
    'VDDK': 'ETH_VDDK', 'RSVD': 'ETH_VDDK', 'AVDD331': 'V3V3', 'AVDD332': 'V3V3', 'GND': 'GND',
    'MDITP': cm4('Ethernet_Pair0_P'), 'MDITN': cm4('Ethernet_Pair0_N'),
    'MDIRP': cm4('Ethernet_Pair1_P'), 'MDIRN': cm4('Ethernet_Pair1_N'),
    'SDO': 'ETH_MISO', 'SCS': 'ETH_CS', 'SCK': 'ETH_SCK', 'SDI': 'ETH_MOSI', 'INT': 'ETH_INT',
    'RSTB': cm4('RUN_PG'), 'LED2ACT': cm4('Ethernet_nLED3'), 'LED1SPD': cm4('Ethernet_nLED2'),
    'XI': 'ETH_XI', 'XO': 'ETH_XO'})
C('1uF', 'ETH_VDDK', 'GND', 9.2, 11.0, 90, 'top')
C('10uF', 'V3V3', 'GND', 14.8, 11.6, 90, 'top', '0805')
C('100nF', 'V3V3', 'GND', 14.8, 9.4, 90, 'top')
C('100nF', 'V3V3', 'GND', 12.0, 8.6, 0, 'top')
parts.append(f'<X322525MOB4SI name="Y_ETH" {place(17.6, 11.0, 90)} {conn({"pin1": "ETH_XI", "pin3": "ETH_XO", "pin2": "GND", "pin4": "GND"})} />')

# ================================================================ Wi-Fi + Bluetooth: ESP32-C3-MINI-1U
esp = {'3V3': 'ESP_3V3', 'EN': 'ESP_EN', 'RXD0': 'ESP_RXD', 'TXD0': 'ESP_TXD', 'IO9': 'ESP_BOOT',
       'IO3': 'ESP_PWR_OFF', 'IO8': 'ESP_IO8', 'IO2': 'ESP_IO2'}
for k in ['GND1', 'GND2', 'GND3', 'GND4'] + [f'GND{i}' for i in range(5, 31)]:
    esp[k] = 'GND'
chip('ESP32_C3_MINI_1U_N4', 'U_WIFI', 20.4, 1.0, esp, 0)
C('10uF', 'ESP_3V3', 'GND', 14.2, 5.6, 90, 'top', '0805')
C('100nF', 'ESP_3V3', 'GND', 14.2, 3.6, 90, 'top')
R('10k', 'ESP_EN', 'ESP_3V3', 14.2, -2.2, 90, 'top')
C('1uF', 'ESP_EN', 'GND', 14.2, -4.0, 90, 'top')
R('10k', cm4('WL_nDisable'), 'ESP_EN', 15.2, -5.8, 0, 'top')   # carrier can switch the radio off
R('10k', 'ESP_BOOT', 'ESP_3V3', 16.8, -5.8, 0, 'top')
R('10k', 'ESP_IO8', 'ESP_3V3', 18.4, -5.8, 0, 'top')
R('10k', 'ESP_IO2', 'ESP_3V3', 20.0, -5.8, 0, 'top')

# ================================================================ test points (bottom side)
for net, (x, y) in {'VIN5': (-25.5, 9.0), 'V3V3': (-25.5, 7.0), 'V1V8': (-25.5, -10.0), 'GPU_3V3': (-25.5, -12.0),
                    'ESP_3V3': (22.0, -10.5), 'CPU_DVDD': (11.5, -4.5), 'GPU_DVDD': (-7.5, -4.5),
                    'GPU_SWCLK': (-6.0, 4.0), 'GPU_SWDIO': (-6.0, 6.0), 'GPU_RUN': (-4.2, -4.6),
                    'CPU_SWCLK': (20.0, 12.5), 'CPU_SWDIO': (22.0, 12.5), 'GPU_SPARE7': (-14.0, 8.0),
                    'GPU_SPARE8': (-12.0, 8.0), 'GND': (24.0, 10.5)}.items():
    TP(net, x, y)

# ================================================================ CM4 connectors + board
def jnets(first):
    return {p: f'net.{cm4_net[p]}' for p in range(first, first + 100) if p in cm4_net}


for n in cm4_net.values():
    nets_used.add(n)

hole_jsx = '\n'.join(
    f'    <platedhole name="MH{i + 1}" shape="circle" holeDiameter="2.7mm" outerDiameter="5.2mm" pcbX={{{x}}} pcbY={{{y}}} connections={{{{ pin1: "net.GND" }}}} />'
    for i, (x, y) in enumerate(HOLES))
# keep-outs: screw head / standoff area around each hole, and the mating zone of each carrier
# receptacle on the bottom side (DF40C-100DS-0.4V body, with margin)
keep_jsx = '\n'.join(
    f'    <keepout shape="circle" radius="3.2mm" pcbX={{{x}}} pcbY={{{y}}} layers={{["top", "bottom"]}} />' for x, y in HOLES)
for (x, y) in (J1_POS, J2_POS):
    keep_jsx += f'\n    <keepout shape="rect" width="25mm" height="5.6mm" pcbX={{{x}}} pcbY={{{y}}} layers={{["bottom"]}} />'

imports = sorted({re.match(r'<(\w+)', p).group(1) for p in parts} - {'resistor', 'capacitor', 'inductor', 'testpoint', 'led'})
imp_src = {'A_2N7002': 'A_2N7002', 'ESP32_C3_MINI_1U_N4': 'ESP32_C3_MINI_1U_N4', 'RCLAMP0524P_N': 'RCLAMP0524P_N'}
import_lines = '\n'.join(f'import {{ {c} }} from "./imports/{imp_src.get(c, c)}"' for c in imports)

src = f'''// GENERATED by gen_circuit.py from ../pinmap.json — edit the generator, not this file.
import {{ Cm4Connector }} from "./lib/Cm4Connector"
{import_lines}

export default () => (
  <board width="{BOARD_W}mm" height="{BOARD_H}mm" layers={{4}} thickness="1.2mm" routingDisabled>
    <Cm4Connector name="J1" firstPin={{1}} nets={{{json.dumps(jnets(1))}}} pcbX={{{J1_POS[0]}}} pcbY={{{J1_POS[1]}}} />
    <Cm4Connector name="J2" firstPin={{101}} nets={{{json.dumps(jnets(101))}}} pcbX={{{J2_POS[0]}}} pcbY={{{J2_POS[1]}}} />
{hole_jsx}
{keep_jsx}
''' + '\n'.join('    ' + p for p in parts) + '\n  </board>\n)\n'
open(os.path.join(HERE, 'index.tsx'), 'w').write(src)
print(f'{len(parts)} parts, {len(nets_used)} nets')

"""Generate index.tsx (RP2350 Duo circuit + placement) from ../pinmap.json.

Every CM4-side net comes from the approved pin map (../gen_pinmap.py); this
script adds the on-module circuitry and the placement.  All parts are JLC
parts chosen for stock (tools/jlc_stock.py) and price.

Run: python3 gen_circuit.py && npx tsci build index.tsx
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PINMAP = json.load(open(os.path.join(HERE, '..', 'pinmap.json')))

# ---------------------------------------------------------------- options
# Parts kept on the board but not populated by default, to hold the parts cost
# under $20 (live JLC prices, Dec 2026). Set to False to populate.
DNP_GPU_FLASH = True     # GPU then runs from RAM; the CPU loads it over SWD at boot
DNP_GPU_PSRAM = True

# ---------------------------------------------------------------- geometry
BOARD_W, BOARD_H = 55.0, 40.0
HOLES = [(-24.0, 16.5), (24.0, 16.5), (-24.0, -16.5), (24.0, -16.5)]
J1_POS = (-2.5, 17.0)   # CM4 datasheet Fig. 4: connector centre 25 mm from left edge, 3 mm from long edge
J2_POS = (-2.5, -17.0)

# ---------------------------------------------------------------- JLC parts
# value/package -> LCSC (live JLC stock checked with tools/jlc_stock.py)
LCSC = {
    ('R', '27', '0402'): 'C25100', ('R', '33', '0402'): 'C25105', ('R', '270', '0402'): 'C25099',
    ('R', '1k', '0402'): 'C11702', ('R', '2.2k', '0402'): 'C25879', ('R', '4.7k', '0402'): 'C25900',
    ('R', '10k', '0402'): 'C25744', ('R', '15k', '0402'): 'C25756', ('R', '20k', '0402'): 'C25765',
    ('R', '27k', '0402'): 'C25771', ('R', '33k', '0402'): 'C25779', ('R', '100k', '0402'): 'C25741',
    ('C', '33pF', '0402'): 'C1562', ('C', '100nF', '0402'): 'C1525', ('C', '1uF', '0402'): 'C52923',
    ('C', '4.7uF', '0402'): 'C23733', ('C', '4.7uF', '0603'): 'C19666', ('C', '10uF', '0603'): 'C19702',
    ('C', '10uF', '0805'): 'C15850', ('C', '22uF', '0805'): 'C45783',
}


def sig_net(sig):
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
cm4_net[104] = 'CM4_RESERVED_104'


def cm4(sig):
    for r in PINMAP:
        if r['signal'] == sig:
            n = cm4_net.get(r['pin'])
            assert n, f'{sig} is not connected in the pin map'
            return n
    raise KeyError(sig)


# ---------------------------------------------------------------- emit helpers
# Every part is recorded as a dict; "soft" parts (passives, test points, LEDs) are
# legalised at the end: moved to the nearest free spot on their side of the board.
parts = []
counters = {}


def ref(prefix):
    counters[prefix] = counters.get(prefix, 0) + 1
    return f'{prefix}{counters[prefix]}'


def place(x, y, rot=0, layer='top'):
    s = f'pcbX={{{round(x, 3)}}} pcbY={{{round(y, 3)}}}'
    if rot:
        s += f' pcbRotation={{{rot}}}'
    if layer == 'bottom':
        s += ' layer="bottom"'
    return s


def conn(d):
    return 'connections={{' + ', '.join(f'"{k}": "net.{v}"' for k, v in d.items()) + '}}'


def spn(lcsc):
    return f'supplierPartNumbers={{{{ jlcpcb: ["{lcsc}"] }}}}'


def add(name, head, tail, x, y, rot, layer, soft, fp=None):
    parts.append(dict(name=name, head=head, tail=tail, x=x, y=y, rot=rot, layer=layer, soft=soft, fp=fp))


def R(val, a, b, x, y, rot=0, layer='bottom', fp='0402', name=None, soft=True):
    n = name or ref('R')
    add(n, f'<resistor name="{n}" resistance="{val}" footprint="{fp}" {spn(LCSC[("R", val, fp)])}',
        conn({"pin1": a, "pin2": b}), x, y, rot, layer, soft, fp)
    return n


def C(val, a, b, x, y, rot=0, layer='bottom', fp='0402', name=None, soft=True):
    n = name or ref('C')
    add(n, f'<capacitor name="{n}" capacitance="{val}" footprint="{fp}" {spn(LCSC[("C", val, fp)])}',
        conn({"pin1": a, "pin2": b}), x, y, rot, layer, soft, fp)
    return n


def imp(comp, name, x, y, connections, rot=0, layer='top', extra='', soft=False):
    add(name, f'<{comp} name="{name}" {extra}', conn(connections), x, y, rot, layer, soft)


def TP(net, x, y, layer='bottom'):
    n = ref('TP')
    add(n, f'<testpoint name="{n}" footprintVariant="pad" padShape="circle" padDiameter="0.9mm"',
        conn({"pin1": net}), x, y, 0, layer, True, 'tp')


def LED(anode, cathode, x, y, rot=0, layer='top'):
    n = ref('D')
    add(n, f'<led name="{n}" color="red" footprint="0603" {spn("C2286")}',
        conn({"anode": anode, "cathode": cathode}), x, y, rot, layer, True, '0603')


def rp_label(g):
    return f'GPIO{g}_ADC{g - 40}' if g >= 40 else f'GPIO{g}'


# ================================================================ placement table
# (x, y, rotation). Top side parts <= 2.4 mm tall; bottom side only parts
# <= 1.0 mm tall, kept off the carrier's DF40 receptacle zones and the standoffs.
P = {
    'U_GPU': (-12.8, 0.5, 90), 'U1': (4.6, 0.5, 90),
    'U_FL_GPU': (-24.3, 0.0, 0), 'U_PS_GPU': (-24.3, -9.2, 0),
    'U_FL_CPU': (-3.95, 9.4, 0), 'U_PS_CPU': (-3.95, -9.6, 0),
    'Y_GPU': (-5.4, -1.5, 90), 'Y_CPU': (11.9, 0.5, 90),
    'L_GPU': (-20.1, 6.7, 0), 'L_CPU': (-3.4, 2.75, 90),
    'U_WIFI': (20.5, -1.5, 0),
    'U_ETH': (12.4, 17.2, 0), 'Y_ETH': (16.6, 17.2, 0),
    'BUCK_3V3': (-17.6, 18.0), 'BUCK_1V8': (12.2, 11.6), 'BUCK_GPU': (-17.6, -18.0),
    'U_ESP_LDO': (12.4, -17.4, 0), 'Q_PWR': (16.4, -17.4, 0), 'Q_ACT': (-8.6, 7.6, 0),
}


# ================================================================ power
# TPS563201 bucks from +5 V. Vout = 0.768 V * (1 + Rtop/Rbot):
#   3.3 V: 33 k / 10 k = 3.302 V      1.8 V: 20 k / 15 k = 1.792 V
def buck(name, out, en, pos, rtop, rbot, flip=False, horizontal=False):
    """Vertical block (IC, inductor, 2 x 22 uF going down, or up if flip), or horizontal (going right)."""
    x, y = pos
    d = 1 if flip else -1
    sw, bst, fb = f'{name}_SW', f'{name}_BST', f'{name}_FB'
    imp('TPS563201DDCR', name, x, y, {'VIN': 'VIN5', 'GND': 'GND', 'EN': en, 'SW': sw, 'VBST': bst, 'VFB': fb})
    if horizontal:
        imp('WIP201610P_2R2ML', f'L_{name}', x + 3.8, y, {'pin1': sw, 'pin2': out}, 90)
        C('22uF', out, 'GND', x + 6.6, y, 90, 'top', '0805')
        C('22uF', out, 'GND', x + 8.7, y, 90, 'top', '0805')
    else:
        imp('WIP201610P_2R2ML', f'L_{name}', x, y + d * 3.0, {'pin1': sw, 'pin2': out}, 0)
        C('22uF', out, 'GND', x, y + d * 5.3, 0, 'top', '0805')
        C('22uF', out, 'GND', x, y + d * 7.3, 0, 'top', '0805')
    # small parts underneath on the bottom side
    C('10uF', 'VIN5', 'GND', x, y, 0, 'bottom', '0603')
    C('100nF', bst, sw, x, y - d * 1.3, 0, 'bottom')
    R(rtop, out, fb, x - 0.7, y + d * 1.6, 90, 'bottom')
    R(rbot, fb, 'GND', x + 0.7, y + d * 1.6, 90, 'bottom')


buck('U_3V3', 'V3V3', 'EN_3V3', P['BUCK_3V3'], '33k', '10k')
buck('U_1V8', 'V1V8', 'EN_1V8', P['BUCK_1V8'], '20k', '15k', horizontal=True)
buck('U_GPU_PWR', 'GPU_3V3', 'GPU_PWR_EN', P['BUCK_GPU'], '33k', '10k', flip=True)
# GLOBAL_EN: 100 k pull-up to +5 V like a CM4; feeds the 3.3 V buck EN through 10 k so
# the ESP32-C3 can also hold the module off (wake on Wi-Fi/Bluetooth) via Q_PWR.
R('100k', cm4('GLOBAL_EN'), 'VIN5', -20.0, 10.6, 90, 'bottom')
R('10k', cm4('GLOBAL_EN'), 'EN_3V3', -19.0, 10.6, 90, 'bottom')
R('100k', 'EN_1V8', 'V3V3', -21.0, 10.6, 90, 'bottom')         # 1.8 V starts after 3.3 V
R('4.7k', 'GPU_PWR_EN', 'GND', -20.0, -12.6, 90, 'bottom')     # GPU off at reset
# always-on 3.3 V for the ESP32-C3, enabled by GLOBAL_EN
x, y, _ = P['U_ESP_LDO']
imp('ME6211C33M5G_N', 'U_ESP_LDO', x, y, {'VIN': 'VIN5', 'VSS': 'GND', 'CE': cm4('GLOBAL_EN'), 'VOUT': 'ESP_3V3'})
C('1uF', 'VIN5', 'GND', x - 2.2, y, 90, 'top')
C('10uF', 'ESP_3V3', 'GND', x, y + 2.4, 0, 'top', '0805')
# wake on wireless: ESP IO3 high -> Q_PWR pulls EN_3V3 low (module off)
x, y, _ = P['Q_PWR']
imp('A_2N7002', 'Q_PWR', x, y, {'G': 'ESP_PWR_OFF', 'S': 'GND', 'D': 'EN_3V3'})
R('100k', 'ESP_PWR_OFF', 'GND', x + 2.2, y, 90, 'top')

# ================================================================ RP2350B x2
cpu, gpu = {}, {}
for r in PINMAP:
    for c, g in re.findall(r'(CPU|GPU) GPIO(\d+)', r['assign']):
        g = int(g)
        tgt = cpu if c == 'CPU' else gpu
        sig, a = r['signal'], r['assign']
        if 'via 270' in a or 'HOTPLUG' in sig or 'via 1 k' in a or sig == 'GPIO_VREF' or '2N7002' in a:
            tgt[rp_label(g)] = f'{c}_{re.sub(r"[^A-Za-z0-9]", "_", sig).upper()}_L'
        else:
            tgt[rp_label(g)] = cm4(sig)
cpu.update({rp_label(8): 'CPU_PSRAM_CS', rp_label(9): 'GPU_RUN', rp_label(10): 'GPU_PWR_EN', rp_label(11): 'CPU_LED',
            rp_label(20): 'LINK_D0', rp_label(21): 'LINK_D1', rp_label(22): 'LINK_D2', rp_label(23): 'LINK_D3',
            rp_label(24): 'LINK_STB', rp_label(25): 'LINK_RDY', rp_label(32): 'ESP_RXD', rp_label(33): 'ESP_TXD',
            rp_label(34): 'ETH_INT', rp_label(35): 'GPU_SWDIO', rp_label(36): 'ETH_MISO', rp_label(37): 'ETH_CS',
            rp_label(38): 'ETH_SCK', rp_label(39): 'ETH_MOSI', rp_label(45): 'GPU_SWCLK',
            rp_label(46): 'ESP_EN', rp_label(47): 'ESP_BOOT',
            'RUN': cm4('RUN_PG'), 'SWCLK': 'CPU_SWCLK', 'SWDIO': 'CPU_SWDIO', 'USB_DP': 'CPU_USB_DP', 'USB_DM': 'CPU_USB_DM'})
gpu.update({rp_label(0): 'LINK_D0', rp_label(1): 'LINK_D1', rp_label(2): 'LINK_D2', rp_label(3): 'LINK_D3',
            rp_label(7): 'GPU_SPARE7', rp_label(8): 'GPU_SPARE8',
            rp_label(9): 'LINK_STB', rp_label(10): 'LINK_RDY', rp_label(11): 'GPU_LED', rp_label(46): 'VIN5_SENSE',
            rp_label(47): 'GPU_PSRAM_CS', 'RUN': 'GPU_RUN', 'SWCLK': 'GPU_SWCLK', 'SWDIO': 'GPU_SWDIO'})
assert len([k for k in cpu if k.startswith('GPIO')]) == 48
assert len([k for k in gpu if k.startswith('GPIO')]) == 48


def rp2350(name, rail, core, prefix, extra, xtal, ind):
    x, y, rot = P[name]
    c = {f'IOVDD{i}': rail for i in range(1, 9)}
    c.update({f'DVDD{i}': core for i in range(1, 4)})
    c.update({'ADC_AVDD': rail, 'USB_OTP_VDD': rail, 'QSPI_IOVDD': rail, 'VREG_VIN': rail,
              'VREG_AVDD': f'{prefix}_VREG_AVDD', 'VREG_PGND': 'GND', 'VREG_LX': f'{prefix}_VREG_LX',
              'VREG_FB': core, 'GND': 'GND', 'XIN': f'{prefix}_XIN', 'XOUT': f'{prefix}_XOUT',
              'QSPI_SS': f'{prefix}_QSPI_SS', 'QSPI_SCLK': f'{prefix}_QSPI_SCLK', 'QSPI_SD0': f'{prefix}_QSPI_SD0',
              'QSPI_SD1': f'{prefix}_QSPI_SD1', 'QSPI_SD2': f'{prefix}_QSPI_SD2', 'QSPI_SD3': f'{prefix}_QSPI_SD3'})
    c.update(extra)
    imp('RP2350B', name, x, y, c, rot)
    lx, ly, lrot = P[ind]
    imp('AOTA_B201610S3R3_101_T', ind, lx, ly, {'pin1': f'{prefix}_VREG_LX', 'pin2': core}, lrot)
    # decoupling under the chip on the bottom side (0402, 0.35 mm tall)
    R('33', rail, f'{prefix}_VREG_AVDD', x - 7.0, y + 3.8, 0, 'bottom')
    C('4.7uF', f'{prefix}_VREG_AVDD', 'GND', x - 7.0, y + 2.6, 0, 'bottom')
    C('4.7uF', rail, 'GND', x - 3.2, y + 1.8, 0, 'bottom', '0603')
    C('4.7uF', core, 'GND', x - 3.2, y + 0.4, 0, 'bottom', '0603')
    for k in range(8):
        C('100nF', rail, 'GND', x - 1.2 + (k % 4) * 1.2, y + (2.6 if k < 4 else -2.6), 90, 'bottom')
    for k in range(3):
        C('100nF', core, 'GND', x - 1.2 + k * 1.2, y - 4.2, 90, 'bottom')
    # 12 MHz crystal (CL 20 pF): 1 k series on XOUT, 33 pF load caps (bottom, under the crystal)
    xx, xy, xrot = P[xtal]
    imp('X322512MSB4SI', xtal, xx, xy, {'pin1': f'{prefix}_XIN', 'pin3': f'{prefix}_XTAL_OUT', 'pin2': 'GND', 'pin4': 'GND'},
        xrot, extra='loadCapacitance="20pF"')
    R('1k', f'{prefix}_XOUT', f'{prefix}_XTAL_OUT', xx, xy - 2.6, 0, 'bottom')
    C('33pF', f'{prefix}_XIN', 'GND', xx - 0.7, xy, 90, 'bottom')
    C('33pF', f'{prefix}_XTAL_OUT', 'GND', xx + 0.7, xy, 90, 'bottom')


rp2350('U1', 'V3V3', 'CPU_DVDD', 'CPU', cpu, 'Y_CPU', 'L_CPU')
rp2350('U_GPU', 'GPU_3V3', 'GPU_DVDD', 'GPU', gpu, 'Y_GPU', 'L_GPU')


def memories(prefix, rail, cs, cs_pull, dnp_flash, dnp_psram):
    q = lambda s: f'{prefix}_QSPI_{s}'
    fx, fy, frot = P[f'U_FL_{prefix}']
    imp('GD25Q128ESIGR', f'U_FL_{prefix}', fx, fy, {'N_CS': q('SS'), 'SO_IO1': q('SD1'), 'WP__IO2': q('SD2'), 'VSS': 'GND',
        'SI_IO0': q('SD0'), 'SCLK': q('SCLK'), 'N_HOLD': q('SD3'), 'VCC': rail}, frot,
        extra='doNotPlace' if dnp_flash else '')
    C('100nF', rail, 'GND', fx, fy, 90, 'bottom')
    px, py, prot = P[f'U_PS_{prefix}']
    imp('APS6404L_3SQR_SN', f'U_PS_{prefix}', px, py, {'N_CE': cs, 'SO': q('SD1'), 'SIO_2_': q('SD2'), 'VSS': 'GND',
        'SI': q('SD0'), 'SCLK': q('SCLK'), 'SIO_3_': q('SD3'), 'VDD': rail}, prot,
        extra='doNotPlace' if dnp_psram else '')
    C('100nF', rail, 'GND', px - 0.7, py, 90, 'bottom')
    R(cs_pull, cs, rail, px + 0.7, py, 90, 'bottom')


memories('CPU', 'V3V3', 'CPU_PSRAM_CS', '1k', False, False)
memories('GPU', 'GPU_3V3', 'GPU_PSRAM_CS', '10k', DNP_GPU_FLASH, DNP_GPU_PSRAM)

# boot: nRPIBOOT -> 1 k -> CPU QSPI_SS (BOOTSEL); GPU boot strap only on a test pad
R('1k', cm4('nRPIBOOT'), 'CPU_QSPI_SS', -1.4, 10.6, 90, 'bottom')
R('1k', 'GPU_QSPI_SS', 'GPU_BOOT_TP', -18.6, 2.0, 90, 'bottom')
# RUN_PG: 10 k pull-up + 100 nF power-good delay; nEXTRST follows it through 1 k
R('10k', cm4('RUN_PG'), 'V3V3', 10.0, 7.2, 90, 'bottom')
C('100nF', cm4('RUN_PG'), 'GND', 11.0, 7.2, 90, 'bottom')
R('1k', cm4('nEXTRST'), cm4('RUN_PG'), 12.0, 7.2, 90, 'bottom')
# GPU RUN pull-up, link-ready pull-down
R('10k', 'GPU_RUN', 'GPU_3V3', -6.4, -4.4, 90, 'bottom')
R('4.7k', 'LINK_RDY', 'GND', -5.4, -4.4, 90, 'bottom')

# ================================================================ USB (bottom, by J2's USB pins)
R('27', 'CPU_USB_DP', cm4('USB_P'), 6.8, -8.3, 270, 'bottom')
R('27', 'CPU_USB_DM', cm4('USB_N'), 7.8, -8.3, 270, 'bottom')


# ================================================================ HDMI x2 (bottom, above J2)
FLOW = {'pin1': 'pin10', 'pin2': 'pin9', 'pin4': 'pin7', 'pin5': 'pin6'}


MODULE_ESD = False   # ESD belongs at the HDMI/USB jacks on the carrier (decided with the user)


def esd(name, lines, x, y):
    if not MODULE_ESD:
        return
    """RClamp0524P: lines on pins 1/2/4/5, GND on 3/8.  Pins 10/9/7/6 have no internal
    connection (they only exist for flow-through layouts), so they are left unconnected:
    the line just has to touch its I/O pin."""
    pins = {'pin3': 'GND', 'pin8': 'GND'}
    for pn, net in zip(['pin1', 'pin2', 'pin4', 'pin5'], lines):
        if net:
            pins[pn] = net
    imp('RCLAMP0524P_N', name, x, y, pins, 0, 'bottom', soft=True)


def hdmi(port, chipname, base_x):
    """Connector -> ESD (flow-through, nearest the connector) -> 270 R series -> chip."""
    pre = f'HDMI{port}'
    lanes = ['CLK_P', 'CLK_N', 'TX0_P', 'TX0_N', 'TX1_P', 'TX1_N', 'TX2_P', 'TX2_N']
    for half in range(2):
        esd(f'D_{pre}_{half}', [cm4(f'{pre}_{lanes[half * 4 + j]}') for j in range(4)], base_x + 1.1 + half * 3.0, -10.6)
    for k, lane in enumerate(lanes):
        # rotation 270: the connector-side pad (pin2) faces the connector
        R('270', f'{chipname}_{pre}_{lane}_L', cm4(f'{pre}_{lane}'), base_x + k * 0.75, -8.3, 270, 'bottom')
    ls = [cm4(f'{pre}_SDA'), cm4(f'{pre}_SCL'), cm4(f'{pre}_HOTPLUG'), cm4('HDMI0_CEC') if port == 0 else None]
    esd(f'D_{pre}_LS', ls, base_x - 2.6, -10.6)
    R('2.2k', cm4(f'{pre}_SDA'), 'V3V3', base_x - 1.0, -7.2, 90, 'bottom')
    R('2.2k', cm4(f'{pre}_SCL'), 'V3V3', base_x - 2.0, -7.2, 90, 'bottom')
    hp = f'{chipname}_{pre}_HOTPLUG_L'
    R('10k', cm4(f'{pre}_HOTPLUG'), hp, base_x - 1.0, -8.3, 270, 'bottom')
    if port == 1:
        # HPD divider bottom leg sits right above the 100 k so their GND pads can be tied (fanout TIE)
        R('20k', hp, 'GND', -7.217, -4.83, 0, 'bottom', soft=False)
        R('100k', cm4(f'{pre}_HOTPLUG'), 'GND', -7.217, -5.884, 0, 'bottom', soft=False)
    else:
        R('20k', hp, 'GND', base_x - 2.0, -8.3, 90, 'bottom')
        R('100k', cm4(f'{pre}_HOTPLUG'), 'GND', base_x - 3.0, -8.3, 90, 'bottom')
    if port == 0:
        R('27k', cm4('HDMI0_CEC'), 'V3V3', base_x - 3.0, -7.2, 90, 'bottom')


hdmi(0, 'GPU', -12.0)    # J2 pins 170-200 sit at x -6.5 .. -12.3
hdmi(1, 'CPU', -3.4)     # J2 pins 143-166 sit at x -1.1 .. -5.7
esd('D_ESD_USB', [cm4('USB_P'), cm4('USB_N'), None, None], 7.4, -10.6)

# ================================================================ SD pull-ups, carrier I2C, header I2C pull-ups (bottom, below J1)
for i, sig in enumerate(['SD_CMD', 'SD_DAT0', 'SD_DAT1', 'SD_DAT2', 'SD_DAT3']):
    R('10k', cm4(sig), 'V3V3', -9.0 + i * 0.9, 10.6, 90, 'bottom')
R('10k', cm4('SD_PWR_ON'), 'V3V3', -4.5, 10.6, 90, 'bottom')
R('2.2k', cm4('SDA0'), 'V3V3', -3.6, 10.6, 90, 'bottom')
R('2.2k', cm4('SCL0'), 'V3V3', -2.7, 10.6, 90, 'bottom')
R('2.2k', cm4('GPIO2'), 'V3V3', 0.0, 10.6, 90, 'bottom')
R('2.2k', cm4('GPIO3'), 'V3V3', 0.9, 10.6, 90, 'bottom')
R('1k', cm4('PI_LED_nPWR'), 'GND', 1.8, 10.6, 90, 'bottom')
R('10k', cm4('BT_nDisable'), 'V3V3', 2.7, 10.6, 90, 'bottom')
R('4.7k', cm4('PCIe_nRST'), 'GND', 4.4, -10.4, 90, 'bottom')
R('10k', cm4('GPIO_VREF'), 'CPU_GPIO_VREF_L', 7.0, 7.2, 90, 'bottom')
R('1k', 'CM4_RESERVED_104', 'GPU_RESERVED_L', -8.0, 7.2, 90, 'bottom')
R('10k', 'GPU_RESERVED_L', 'GPU_3V3', -9.0, 7.2, 90, 'bottom')
# LED_nACT: open-drain FET (sinks the carrier's 5 V-tolerant LED line)
x, y, _ = P['Q_ACT']
imp('A_2N7002', 'Q_ACT', x, y, {'G': 'GPU_PI_NLED_ACTIVITY_L', 'S': 'GND', 'D': cm4('Pi_nLED_Activity')}, soft=True)
R('4.7k', 'GPU_PI_NLED_ACTIVITY_L', 'GND', x, y, 0, 'bottom')

# 5-pin JST SH programming/test port (tscircuit/standard-jst-programmer, Raspberry Pi debug pinout + power + reset):
# CPU SWD, NRST = CPU RUN, VOUT feeds the 5 V input so the whole module runs without a carrier (programmer set to 5 V)
imp('StandardJstSwdResetUpward', 'J_PROG', 19.5, -12.6, {'VOUT': 'VIN5', 'SWDIO': 'CPU_SWDIO', 'GND': 'GND', 'SWCLK': 'CPU_SWCLK', 'NRST': cm4('RUN_PG')}, 0, 'top', soft=True)
# +5 V monitor divider into GPU ADC6
R('100k', 'VIN5', 'VIN5_SENSE', -20.0, -9.0, 90, 'bottom')
R('100k', 'VIN5_SENSE', 'GND', -19.0, -9.0, 90, 'bottom')
# status LEDs (top) with 1 k
LED('CPU_LED_A', 'GND', 12.0, 6.4)
R('1k', 'CPU_LED', 'CPU_LED_A', 12.0, 6.4, 0, 'bottom')
LED('GPU_LED_A', 'GND', -19.8, -6.2, 90)
R('1k', 'GPU_LED', 'GPU_LED_A', -19.8, -6.2, 90, 'bottom')

# ================================================================ Ethernet: CH390D (top, by J1's Ethernet pins)
x, y, rot = P['U_ETH']
imp('CH390D', 'U_ETH', x, y, {
    'VDDK': 'ETH_VDDK', 'RSVD': 'ETH_VDDK', 'AVDD331': 'V3V3', 'AVDD332': 'V3V3', 'GND': 'GND',
    'MDITP': cm4('Ethernet_Pair0_P'), 'MDITN': cm4('Ethernet_Pair0_N'),
    'MDIRP': cm4('Ethernet_Pair1_P'), 'MDIRN': cm4('Ethernet_Pair1_N'),
    'SDO': 'ETH_MISO', 'SCS': 'ETH_CS', 'SCK': 'ETH_SCK', 'SDI': 'ETH_MOSI', 'INT': 'ETH_INT',
    'RSTB': cm4('RUN_PG'), 'LED2ACT': cm4('Ethernet_nLED3'), 'LED1SPD': cm4('Ethernet_nLED2'),
    'XI': 'ETH_XI', 'XO': 'ETH_XO'}, rot)
C('1uF', 'ETH_VDDK', 'GND', x - 2.4, y, 90, 'bottom')
C('10uF', 'V3V3', 'GND', x, y - 2.8, 0, 'top', '0603')
C('100nF', 'V3V3', 'GND', x + 2.4, y + 0.6, 90, 'bottom')
C('100nF', 'V3V3', 'GND', x + 2.4, y - 1.4, 90, 'bottom')
x, y, rot = P['Y_ETH']
imp('X322525MOB4SI', 'Y_ETH', x, y, {'pin1': 'ETH_XI', 'pin3': 'ETH_XO', 'pin2': 'GND', 'pin4': 'GND'}, rot,
    extra='loadCapacitance="12pF"')

# ================================================================ Wi-Fi + Bluetooth: ESP32-C3-MINI-1U
esp = {'3V3': 'ESP_3V3', 'EN': 'ESP_EN', 'RXD0': 'ESP_RXD', 'TXD0': 'ESP_TXD', 'IO9': 'ESP_BOOT',
       'IO3': 'ESP_PWR_OFF', 'IO8': 'ESP_IO8', 'IO2': 'ESP_IO2'}
for k in [f'GND{i}' for i in range(1, 31)]:
    esp[k] = 'GND'
x, y, rot = P['U_WIFI']
imp('ESP32_C3_MINI_1U_N4', 'U_WIFI', x, y, esp, rot)
C('10uF', 'ESP_3V3', 'GND', x - 3.0, y + 3.0, 0, 'bottom', '0603')
C('100nF', 'ESP_3V3', 'GND', x - 3.0, y + 1.8, 0, 'bottom')
R('10k', 'ESP_EN', 'ESP_3V3', x - 3.0, y + 0.6, 0, 'bottom')
C('1uF', 'ESP_EN', 'GND', x - 3.0, y - 0.6, 0, 'bottom')
R('10k', cm4('WL_nDisable'), 'ESP_EN', x - 3.0, y - 1.8, 0, 'bottom')   # carrier can switch the radio off
R('10k', 'ESP_BOOT', 'ESP_3V3', x - 3.0, y - 3.0, 0, 'bottom')
R('10k', 'ESP_IO8', 'ESP_3V3', x - 3.0, y - 4.2, 0, 'bottom')
R('10k', 'ESP_IO2', 'ESP_3V3', x - 3.0, y - 5.4, 0, 'bottom')

# ================================================================ test points (bottom)
for net, (x, y) in {'VIN5': (-26.0, 8.0), 'V3V3': (-26.0, 6.4), 'V1V8': (-26.0, 4.8), 'GPU_3V3': (-26.0, -8.0),
                    'ESP_3V3': (26.0, -9.6), 'CPU_DVDD': (2.6, -4.6), 'GPU_DVDD': (-15.0, -4.6),
                    'GPU_SWCLK': (-26.0, -1.6), 'GPU_SWDIO': (-26.0, -3.2), 'GPU_RUN': (-26.0, -4.8),
                    'GPU_BOOT_TP': (-26.0, 0.0), 'CPU_SWCLK': (26.0, -6.4), 'CPU_SWDIO': (26.0, -8.0),
                    'GPU_SPARE7': (-26.0, 1.6), 'GPU_SPARE8': (-26.0, 3.2), 'GND': (26.0, -11.2)}.items():
    TP(net, x, y)


# ================================================================ connectors, holes, board
def jnets(first):
    return {p: f'net.{cm4_net[p]}' for p in range(first, first + 100) if p in cm4_net}


hole_jsx = '\n'.join(
    f'    <platedhole name="MH{i + 1}" shape="circle" holeDiameter="2.7mm" outerDiameter="5.0mm" '
    f'pcbX={{{x}}} pcbY={{{y}}} connections={{{{ pin1: "net.GND" }}}} />' for i, (x, y) in enumerate(HOLES))

# ================================================================ legalise soft parts
import legalize
legalize.run(parts, sizes_file=os.path.join(HERE, 'dist', 'index', 'circuit.json'))

imports = sorted({re.match(r'<(\w+)', p['head']).group(1) for p in parts} - {'resistor', 'capacitor', 'testpoint', 'led'})
import_lines = '\n'.join(f'import {{ {c} }} from "@tsci/tscircuit.standard-jst-programmer"' if c.startswith('StandardJst') else f'import {{ {c} }} from "./imports/{c}"' for c in imports)
jsx = [f"{p['head']} {place(p['x'], p['y'], p['rot'], p['layer'])} {p['tail']} />" for p in parts]

PATHS = os.path.join(HERE, 'route', 'paths.json')
USE_PATHS = os.path.exists(PATHS) and not os.environ.get('NO_PATHS')
ROUTING = '' if (os.environ.get('ROUTE') or USE_PATHS) else ' routingDisabled'
if USE_PATHS:
    ROUTING += ' routeRemaining={false}'
EFFORT = os.environ.get('EFFORT', '1x')
# nets touching 0.4 mm-pitch RP2350 pins start at 0.15 mm (the router widens power traces where it can)
POWER = {'VIN5': 0.4, 'V3V3': 0.127, 'GPU_3V3': 0.127, 'V1V8': 0.3, 'ESP_3V3': 0.3, 'CPU_DVDD': 0.127, 'GPU_DVDD': 0.127,
         'U_3V3_SW': 0.4, 'U_1V8_SW': 0.3, 'U_GPU_PWR_SW': 0.3, 'CPU_VREG_LX': 0.127, 'GPU_VREG_LX': 0.127}
NETS = '    <net name="GND" isGroundNet />\n' + ''.join(
    f'    <net name="{n}" isPowerNet nominalTraceWidth="{w}mm" />\n' for n, w in POWER.items())
NETS += '    <copperpour layer="inner1" connectsTo="net.GND" unbroken />\n'
# inner2 power planes: same geometry as tools/fanout.py (GPU_3V3 island, V3V3 in the band between the connectors)
_fan = os.path.join(HERE, 'route', 'srj_fan.json')
if os.path.exists(_fan):
    _pl = json.load(open(_fan)).get('planes')
    if _pl:
        gx0, gx1, gy0, gy1 = _pl['gpu_island']
        band = max(r[3] for r in _pl['v3v3_rects'])
        xmin, xmax = -BOARD_W / 2 + 0.3, BOARD_W / 2 - 0.3
        v3 = [(xmin, -band), (xmax, -band), (xmax, band), (xmin, band), (xmin, gy1 + 0.3), (gx1 + 0.3, gy1 + 0.3),
              (gx1 + 0.3, gy0 - 0.3), (xmin, gy0 - 0.3)]
        isl = [(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1)]
        fmt = lambda pts: json.dumps([{'x': round(a, 3), 'y': round(b, 3)} for a, b in pts])
        NETS += f'    <copperpour layer="inner2" connectsTo="net.V3V3" unbroken outline={{{fmt(v3)}}} />\n'
        NETS += f'    <copperpour layer="inner2" connectsTo="net.GPU_3V3" unbroken outline={{{fmt(isl)}}} />\n'
BOARD_DATA = os.path.exists(os.path.join(HERE, 'board-data', 'index.ts')) and not os.environ.get('NO_BOARD_DATA')
if BOARD_DATA:
    # routed copper saved from the verified board (tools/gen_board_data.py): no autorouting, no plane recompute
    ROUTING = ' routingDisabled'
    NETS = NETS.split('    <copperpour')[0]
    NETS += '''    {data.traces.map((t: any, i: number) => (
      <pcbtrace key={`t${i}`} route={t.route} source_trace_id={t.st ?? undefined} />
    ))}
    {data.vias.map((v: any, i: number) => (
      <via key={`v${i}`} pcbX={v.x} pcbY={v.y} fromLayer="top" toLayer="bottom" holeDiameter={v.hole} outerDiameter={v.d} connectsTo={`net.${v.net}`} />
    ))}
    {data.pours.map((p: any, i: number) => (
      <copperpour key={`p${i}`} connectsTo={`net.${p.net}`} layer={p.layer} outline={p.outline} clearance={0} />
    ))}
'''
if USE_PATHS:
    NETS += '    <autoroutingphase pcbTracePaths={savedPaths} />\n'
src = f'''// GENERATED by gen_circuit.py from ../pinmap.json; edit the generator, not this file.
import {{ Cm4Connector }} from "./lib/Cm4Connector"
{"import savedPaths from './route/paths.json'" if USE_PATHS else ''}{'import data from "./board-data"' if BOARD_DATA else ''}
{import_lines}

export default () => (
  <board width="{BOARD_W}mm" height="{BOARD_H}mm" layers={{4}} thickness="1.2mm" schematicDisabled{ROUTING}
    doubleSidedAssembly fabricatorPreset="jlcpcb_economy" minTraceWidth="0.1mm" nominalTraceWidth="0.127mm"
    minViaHoleDiameter="0.3mm" minViaPadDiameter="0.45mm" autorouterEffortLevel="{EFFORT}"{" isViaInPadAllowed" if BOARD_DATA else ""}>
{NETS}
    <Cm4Connector name="J1" firstPin={{1}} nets={{{json.dumps(jnets(1))}}} pcbX={{{J1_POS[0]}}} pcbY={{{J1_POS[1]}}} />
    <Cm4Connector name="J2" firstPin={{101}} nets={{{json.dumps(jnets(101))}}} pcbX={{{J2_POS[0]}}} pcbY={{{J2_POS[1]}}} />
{hole_jsx}
''' + '\n'.join('    ' + p for p in jsx) + '\n  </board>\n)\n'
open(os.path.join(HERE, 'index.tsx'), 'w').write(src)
print(f'{len(parts)} parts')

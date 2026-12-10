#!/usr/bin/env python3
"""Open the solder mask over the panel fiducials in the exported Gerbers.

tscircuit (checked with 0.0.3247 and 0.0.3328) marks <fiducial> pads placed in a <panel> as covered with solder
mask, so F_Mask / B_Mask get no opening and the pick-and-place cameras would not see them. This reads the
fiducial pads from the built circuit.json (1 mm circular pads on the panel rails, outside both boards) and
adds a circular opening of pad diameter + 2 x soldermask margin on the matching mask layer.

  python3 tools/fiducial_mask.py dist/index/circuit.json fab/gerbers.zip
"""
import io, json, re, sys, zipfile

cj, zpath = sys.argv[1], sys.argv[2]
d = json.load(open(cj))
boards = [e for e in d if e["type"] == "pcb_board"]
def on_board(x, y):
    return any(abs(x - b["center"]["x"]) <= b["width"] / 2 and abs(y - b["center"]["y"]) <= b["height"] / 2 for b in boards)
fids = [e for e in d if e["type"] == "pcb_smtpad" and e["shape"] == "circle" and not e.get("pcb_component_id", "").startswith("x")
        and not on_board(e["x"], e["y"]) and abs(e["radius"] - 0.5) < 1e-6]
with zipfile.ZipFile(zpath) as zf:
    items = [(i, zf.read(i.filename)) for i in zf.infolist()]
files = {i.filename: data.decode() if i.filename.endswith(".gbr") else data for i, data in items}
added = 0
for side, name in (("top", "F_Mask.gbr"), ("bottom", "B_Mask.gbr")):
    key = next(k for k in files if k.endswith(name))
    s = files[key]
    dec = int(re.search(r"%FSLAX\d(\d)Y", s).group(1))
    pads = [f for f in fids if f["layer"] == side]
    have = {(int(m.group(1)), int(m.group(2))) for m in re.finditer(r"X(-?\d+)Y(-?\d+)D03", s)}
    todo = [p for p in pads if (round(p["x"] * 10**dec), round(p["y"] * 10**dec)) not in have]
    if not todo:
        continue
    dcode = max(int(m) for m in re.findall(r"%ADD(\d+)", s)) + 1
    dia = 2 * (todo[0]["radius"] + (todo[0].get("soldermask_margin") or 0.5))
    last = list(re.finditer(r"%ADD\d+[^%]*\*%\n?", s))[-1]
    s = s[:last.end()] + f"%ADD{dcode}C,{dia:.6f}*%\n" + s[last.end():]
    block = ["G04 fiducial mask openings (tools/fiducial_mask.py)*", "%LPD*%", "%LR0*%", f"D{dcode}*"]
    block += [f"X{round(p['x'] * 10**dec)}Y{round(p['y'] * 10**dec)}D03*" for p in todo]
    i = s.rfind("M02*")
    files[key] = s[:i] + "\n".join(block) + "\n" + s[i:]
    added += len(todo)
    print(f"{name}: {len(todo)} fiducial openings, {dia:.2f} mm")
if added:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for info, data in items:
            v = files[info.filename]
            out.writestr(info, v.encode() if isinstance(v, str) else v)
    open(zpath, "wb").write(buf.getvalue())
print(f"{len(fids)} fiducials, {added} openings added")

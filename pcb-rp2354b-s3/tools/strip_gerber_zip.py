#!/usr/bin/env python3
"""Keep only Gerber and drill files in a gerbers.zip.

tsci export puts its own bom.csv and pick_and_place.csv into the Gerber zip. JLCPCB reads them from the zip
in place of the verified fab/bom.csv and fab/cpl.csv: on the panel their designators repeat across the two
boards (no S3_ / ANT_ prefix), and their rotations are not the JLC-footprint-verified ones.

  python3 tools/strip_gerber_zip.py fab/gerbers.zip
"""
import io, sys, zipfile
for path in sys.argv[1:]:
    with zipfile.ZipFile(path) as zf:
        items = [(i, zf.read(i.filename)) for i in zf.infolist()]
    keep = [(i, d) for i, d in items if i.filename.lower().endswith((".gbr", ".drl", ".gbrjob"))]
    dropped = sorted(i.filename for i, _ in items if (i, _) not in keep)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for info, data in keep:
            out.writestr(info, data)
    open(path, "wb").write(buf.getvalue())
    print(f"{path}: kept {len(keep)} Gerber/drill files, removed {dropped or 'nothing'}")

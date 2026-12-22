import os, zipfile, tempfile, hashlib, xml.etree.ElementTree as ET

ROOT = os.path.expanduser("~/amiga1200-vector-engine")
ZIP_P = os.path.join(ROOT, "releases/THEA1200_Stock_v1.0.5_Demos_Pack.zip")

MERGE_PY = '''import os, sys, xml.etree.ElementTree as ET
usb = sys.argv[1] if len(sys.argv) > 1 else "."
db = os.path.join(usb, "THEA1200/whdboot/game-data/whdload_db.xml")
app = os.path.join(usb, "THEA1200/whdboot/game-data/whdload_db_append.xml")
txt = open(db, encoding="utf-8").read()
add = open(app, encoding="utf-8").read()
for g in ET.fromstring("<r>" + add + "</r>").findall("game"):
    fn = g.attrib["filename"]
    if f'filename="{fn}"' not in txt:
        txt = txt.replace("</whdbooter>", add + "</whdbooter>")
        break
open(db, "w", encoding="utf-8").write(txt)
print("OK: zaktualizowano", db)
'''

#!/usr/bin/env python3
"""Build index.html: src/app.html with the equipment database (data/equipment, assembled by tools/equipment_db.py) embedded at /*LIB*/."""
import json, pathlib, sys
r = pathlib.Path(__file__).parent
sys.path.insert(0, str(r / 'tools'))
import equipment_db  # noqa: E402

if not equipment_db.check():
    sys.exit('Equipment database has problems (above); index.html was not built.')
equipment_db.write_index(quiet=True)
lib = equipment_db.assemble()
# Explicit UTF-8 and LF so the build is identical on Windows (default cp1252/CRLF) and Linux.
html = (r/'src/app.html').read_text(encoding='utf-8', newline='')
(r/'index.html').write_bytes(html.replace('/*LIB*/', json.dumps(lib, separators=(',', ':'))).encode('utf-8'))
print(f'built index.html (equipment database version {lib["version"]}, {len(lib["items"])} models)')

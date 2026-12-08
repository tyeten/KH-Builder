#!/usr/bin/env python3
"""Build index.html: src/app.html with data/library.json embedded at /*LIB*/."""
import json, pathlib
r = pathlib.Path(__file__).parent
lib = json.loads((r/'data/library.json').read_text())
(r/'index.html').write_text((r/'src/app.html').read_text().replace('/*LIB*/', json.dumps(lib, separators=(',', ':'))))
print('built index.html')

#!/usr/bin/env python3
"""Build index.html: src/app.html with data/library.json embedded at /*LIB*/."""
import json, pathlib
r = pathlib.Path(__file__).parent
# Explicit UTF-8 and LF so the build is identical on Windows (default cp1252/CRLF) and Linux.
lib = json.loads((r/'data/library.json').read_text(encoding='utf-8'))
html = (r/'src/app.html').read_text(encoding='utf-8', newline='')
(r/'index.html').write_bytes(html.replace('/*LIB*/', json.dumps(lib, separators=(',', ':'))).encode('utf-8'))
print('built index.html')

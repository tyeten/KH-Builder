#!/usr/bin/env python3
"""Build index.html: src/app.html with data/core.json (jack types, cables and categories used when the
equipment database can't be loaded) embedded at /*CORE*/. The equipment database itself is not built in:
the page loads it from the KH Equipment Database (see the loader in src/app.html)."""
import json, pathlib
r = pathlib.Path(__file__).parent
core = json.loads((r / 'data/core.json').read_text(encoding='utf-8'))
core.pop('about', None)
# Explicit UTF-8 and LF so the build is identical on Windows (default cp1252/CRLF) and Linux.
html = (r / 'src/app.html').read_text(encoding='utf-8', newline='')
(r / 'index.html').write_bytes(html.replace('/*CORE*/', json.dumps(core, separators=(',', ':'), ensure_ascii=False)).encode('utf-8'))
print('built index.html')

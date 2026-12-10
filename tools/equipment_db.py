#!/usr/bin/env python3
"""KH Builder equipment database: data/equipment/.

Layout (see data/equipment/README.md):
  db.json                     database header: version, updated, change log, categories, port types, cables
  index.json                  generated list of every model (do not edit by hand: run `index`)
  <category-slug>/<id>.json   one file per model
  <category-slug>/<id>.<ext>  the model's card image, when it has one (the model file names it in "img")
  schema/*.schema.json        JSON Schema (draft 2020-12) for db.json and model files

Commands:
  python tools/equipment_db.py check            validate every file against the schema and cross-check ids, types, files
  python tools/equipment_db.py index            rebuild index.json (also moves model files whose category changed)
  python tools/equipment_db.py import <zip>     apply a kh-equipment-db.zip exported from the app in Admin mode
  python tools/equipment_db.py split <library.json>   one-time: build data/equipment from an old library.json
build.py calls assemble() to embed the database in index.html.
"""
import base64, json, mimetypes, pathlib, re, shutil, sys, zipfile
from datetime import date, datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB = ROOT / 'data' / 'equipment'
IMG_EXT = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp', 'image/gif': '.gif', 'image/svg+xml': '.svg'}


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', str(s).lower()).strip('-') or 'other'


def rj(p):
    return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))


def wj(p, o):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


def head():
    return rj(DB / 'db.json')


def model_files():
    """every model file: [(path, model)]"""
    return [(p, rj(p)) for p in sorted(DB.glob('*/*.json')) if p.parent.name != 'schema']


def order(h, models):
    """category order from db.json, then name"""
    ci = {c['name']: k for k, c in enumerate(h['categories'])}
    return sorted(models, key=lambda m: (ci.get(m[1].get('category'), 99), str(m[1].get('name', '')).lower(), m[1]['id']))


def write_index(h=None, quiet=False):
    h = h or head()
    rows = []
    for p, m in order(h, model_files()):
        want = DB / slug(m['category']) / (m['id'] + '.json')
        if p != want:  # category changed: move the model file and its image
            want.parent.mkdir(parents=True, exist_ok=True)
            if m.get('img') and (p.parent / m['img']).exists():
                shutil.move(str(p.parent / m['img']), str(want.parent / m['img']))
            shutil.move(str(p), str(want))
            p = want
        rows.append({'id': m['id'], 'name': m.get('name', ''), 'category': m['category'], 'brand': m.get('brand', ''),
                     'model': m.get('model', ''), 'file': p.relative_to(DB).as_posix(),
                     'img': (p.parent / m['img']).relative_to(DB).as_posix() if m.get('img') else None,
                     'jacks': len(m.get('ports') or []), 'docs': len(m.get('docs') or []),
                     'added': m.get('added'), 'updated': m.get('updated')})
    old = rj(DB / 'index.json') if (DB / 'index.json').exists() else {}
    if old.get('models') == rows and old.get('dbVersion') == h['version']:
        return rows  # unchanged: keep the file (and its generated time) as is
    wj(DB / 'index.json', {'app': 'kh-equipment-index', 'dbVersion': h['version'],
                           'generated': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'count': len(rows), 'models': rows})
    if not quiet:
        print(f'index.json: {len(rows)} models, database version {h["version"]}')
    return rows


def assemble():
    """the library object the app embeds at /*LIB*/ (images become data URLs)"""
    h = head()
    items = []
    for p, m in order(h, model_files()):
        m = dict(m)
        if m.get('img'):
            f = p.parent / m['img']
            mime = mimetypes.guess_type(f.name)[0] or 'image/png'
            m['img'] = f'data:{mime};base64,' + base64.b64encode(f.read_bytes()).decode()
        items.append(m)
    lib = {k: h[k] for k in ('version', 'updated', 'source', 'categories', 'portTypes', 'cables', 'changelog') if k in h}
    lib['items'] = items
    return lib


# ---------- schema check (the subset of JSON Schema the schema files use) ----------
TYPES = {'string': str, 'boolean': bool, 'object': dict, 'array': list, 'null': type(None)}


def _type_ok(v, t):
    if t == 'integer':
        return isinstance(v, int) and not isinstance(v, bool)
    if t == 'number':
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    return isinstance(v, TYPES[t])


def validate(v, s, root, path, errs):
    if '$ref' in s:
        s = root['$defs'][s['$ref'].split('/')[-1]]
    t = s.get('type')
    if t:
        ts = t if isinstance(t, list) else [t]
        if not any(_type_ok(v, x) for x in ts):
            errs.append(f'{path}: should be {" or ".join(ts)}')
            return
    if 'enum' in s and v not in s['enum']:
        errs.append(f'{path}: {v!r} is not one of {s["enum"]}')
    if isinstance(v, str):
        if len(v) < s.get('minLength', 0):
            errs.append(f'{path}: is empty')
        if 'pattern' in s and not re.search(s['pattern'], v):
            errs.append(f'{path}: {v!r} does not match {s["pattern"]}')
    if isinstance(v, (int, float)) and not isinstance(v, bool) and 'minimum' in s and v < s['minimum']:
        errs.append(f'{path}: below {s["minimum"]}')
    if isinstance(v, dict):
        for k in s.get('required', []):
            if k not in v:
                errs.append(f'{path}: missing "{k}"')
        props = s.get('properties', {})
        for k, x in v.items():
            if k in props:
                validate(x, props[k], root, f'{path}.{k}', errs)
            elif s.get('additionalProperties') is False:
                errs.append(f'{path}: unknown field "{k}"')
            elif isinstance(s.get('additionalProperties'), dict):
                validate(x, s['additionalProperties'], root, f'{path}.{k}', errs)
    if isinstance(v, list):
        if len(v) < s.get('minItems', 0):
            errs.append(f'{path}: needs at least {s["minItems"]} entries')
        if 'items' in s:
            for k, x in enumerate(v):
                validate(x, s['items'], root, f'{path}[{k}]', errs)


def check():
    errs = []
    h = head()
    sdb, smod = rj(DB / 'schema' / 'db.schema.json'), rj(DB / 'schema' / 'model.schema.json')
    validate(h, sdb, sdb, 'db.json', errs)
    cats = {c['name'] for c in h.get('categories', [])}
    types = set(h.get('portTypes', {}))
    for c in h.get('cables', []):
        for e in c.get('ends', []):
            if e not in types:
                errs.append(f'db.json cable {c.get("id")}: unknown jack type "{e}"')
    if h.get('changelog') and h['changelog'][0].get('version') != h.get('version'):
        errs.append('db.json: the newest change log entry (first) should have the database version')
    ids = {}
    for p, m in model_files():
        rel = p.relative_to(DB).as_posix()
        validate(m, smod, smod, rel, errs)
        mid = m.get('id')
        if mid in ids:
            errs.append(f'{rel}: id "{mid}" also used by {ids[mid]}')
        ids[mid] = rel
        if p.stem != mid:
            errs.append(f'{rel}: file name should be {mid}.json')
        if m.get('category') not in cats:
            errs.append(f'{rel}: category "{m.get("category")}" is not in db.json')
        elif p.parent.name != slug(m['category']):
            errs.append(f'{rel}: belongs in {slug(m["category"])}/ (run index to move it)')
        pids = set()
        for q in m.get('ports') or []:
            if q.get('id') in pids:
                errs.append(f'{rel}: jack id "{q.get("id")}" is used twice')
            pids.add(q.get('id'))
            if q.get('type') not in types:
                errs.append(f'{rel}: jack "{q.get("label")}" has unknown type "{q.get("type")}"')
            if q.get('type') in ('usb', 'sfp', 'rj45') and q.get('dir') != 'bi':
                errs.append(f'{rel}: jack "{q.get("label")}" ({q.get("type")}) must be two-way (bi)')
        for k in (m.get('pp') or {}):
            if k not in pids:
                errs.append(f'{rel}: image position for unknown jack "{k}"')
        if m.get('img') and not (p.parent / m['img']).is_file():
            errs.append(f'{rel}: image file {m["img"]} is missing')
        for d in m.get('docs') or []:
            if d.get('kind') == 'file' and d.get('file') and not (ROOT / d['file']).is_file():
                errs.append(f'{rel}: document file {d["file"]} is missing')
    idx = DB / 'index.json'
    if idx.exists():
        listed = {r['id'] for r in rj(idx).get('models', [])}
        if listed != set(ids):
            errs.append('index.json is out of date (run: python tools/equipment_db.py index)')
    for e in errs:
        print('ERROR', e)
    print(f'{len(ids)} models checked, database version {h.get("version")}: ' + ('OK' if not errs else f'{len(errs)} problem(s)'))
    return not errs


def save_model(m, img_bytes=None, img_ext=None):
    """write one model file (and its image) in its category folder"""
    d = DB / slug(m['category'])
    if img_bytes is not None:
        m['img'] = m['id'] + img_ext
        (d).mkdir(parents=True, exist_ok=True)
        (d / m['img']).write_bytes(img_bytes)
    wj(d / (m['id'] + '.json'), m)


def from_data_url(u):
    mm = re.match(r'data:([^;,]+)(;base64)?,(.*)$', u, re.S)
    if not mm:
        return None, None
    data = base64.b64decode(mm.group(3)) if mm.group(2) else mm.group(3).encode()
    return data, IMG_EXT.get(mm.group(1), '.png')


def split(src):
    lib, today = rj(src), date.today().isoformat()
    if model_files():
        sys.exit('data/equipment already has models; not overwriting')
    h = {'app': 'kh-equipment-db', 'schema': 1, 'version': 1, 'updated': today, 'source': lib.get('source', ''),
         'categories': lib['categories'], 'portTypes': lib['portTypes'], 'cables': lib['cables'],
         'changelog': [{'version': 1, 'date': today, 'changes': [f'Database created from data/library.json ({len(lib["items"])} models).']}]}
    wj(DB / 'db.json', h)
    for it in lib['items']:
        it = dict(it)
        it.setdefault('added', today)
        it.setdefault('updated', today)
        img = it.pop('img', None)
        b, ext = from_data_url(img) if img else (None, None)
        save_model(it, b, ext)
    write_index(h)


def import_zip(zp):
    """apply kh-equipment-db.zip: replace data/equipment (schema files kept), copy manuals"""
    z = zipfile.ZipFile(zp)
    names = z.namelist()
    if 'data/equipment/db.json' not in names:
        sys.exit('not an equipment database zip (no data/equipment/db.json)')
    for p, _ in model_files():
        p.unlink()
    for p in DB.glob('*/*'):
        if p.parent.name != 'schema' and p.suffix != '.json':
            p.unlink()
    for n in names:
        if n.endswith('/') or n.startswith('data/equipment/schema/'):
            continue
        if not (n.startswith('data/equipment/') or n.startswith('manuals/')):
            print('skipped', n)
            continue
        t = ROOT / n
        t.parent.mkdir(parents=True, exist_ok=True)
        t.write_bytes(z.read(n))
    for d in list(DB.iterdir()):
        if d.is_dir() and d.name != 'schema' and not any(d.iterdir()):
            d.rmdir()
    write_index()
    return check()


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'check':
        sys.exit(0 if check() else 1)
    elif a[0] == 'index':
        write_index()
    elif a[0] == 'split' and len(a) > 1:
        split(a[1])
    elif a[0] == 'import' and len(a) > 1:
        sys.exit(0 if import_zip(a[1]) else 1)
    else:
        print(__doc__)
        sys.exit(2)

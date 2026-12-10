#!/usr/bin/env python3
"""Keep the repo's equipment documents complete and indexed.

For every document on every model in the equipment database (data/equipment/<category>/<id>.json):
  - kind "link": unless the document has "copy": false (very large files, script-only web pages), download a copy into manuals/<model-id>/<type>-<slug>.<ext> (skipped if the copy
    already exists, unless --refresh) and record file, mime, size, sha256 and fetched on the document.
  - kind "file" (uploaded in the app, exported in the database zip): check the file is present and fill
    in size and sha256 if they are missing.
Then rebuild manuals/index.json, the manifest the parsing module reads.

Usage: python tools/fetch_manuals.py [--refresh] [--dry-run]
"""
import hashlib, json, mimetypes, pathlib, re, sys, urllib.parse, urllib.request
from datetime import date, datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import equipment_db  # noqa: E402
MAN = ROOT / 'manuals'
EXT = {'application/pdf': '.pdf', 'text/html': '.html', 'application/xhtml+xml': '.html',
       'application/msword': '.doc', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
       'application/rtf': '.rtf', 'text/plain': '.txt', 'image/png': '.png', 'image/jpeg': '.jpg',
       'image/gif': '.gif', 'image/webp': '.webp'}


def slug(s):
    s = re.sub(r'\.[a-z0-9]+$', '', str(s or 'document').lower())
    return (re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:40]) or 'document'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fetch(url):
    url = urllib.parse.quote(url, safe=':/?&=%#+~@!$,;')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (KH-Builder manual fetcher)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), (r.headers.get_content_type() or '').lower()


def main():
    refresh, dry = '--refresh' in sys.argv, '--dry-run' in sys.argv
    files = equipment_db.model_files()
    before = {p: json.dumps(m, sort_keys=True) for p, m in files}
    lib = {'items': [m for _, m in files]}
    changed, problems, by_url = False, [], {}
    for it in lib.get('items', []):  # documents that share a link share one downloaded copy
        for d in it.get('docs') or []:
            if d.get('kind') == 'link' and d.get('file') and (ROOT / d['file']).exists():
                by_url.setdefault(d['url'], d)
    for it in lib.get('items', []):
        docs = it.get('docs') or []
        for d in docs:
            if d.get('kind') == 'link':
                if d.get('copy') is False:
                    continue
                have = d.get('file') and (ROOT / d['file']).exists()
                if have and not refresh:
                    continue
                twin = by_url.get(d['url'])
                if twin is not None and twin is not d and not refresh:
                    d.update({k: twin.get(k) for k in ('file', 'mime', 'size', 'sha256', 'fetched')})
                    changed = True
                    continue
                print('fetch', it['id'], d.get('url'))
                if dry:
                    continue
                try:
                    data, ctype = fetch(d['url'])
                except Exception as e:  # keep going; report at the end
                    problems.append(f"{it['id']}: {d.get('url')} ({e})")
                    continue
                ext = EXT.get(ctype) or pathlib.PurePosixPath(d['url'].split('?')[0]).suffix.lower() or '.bin'
                rel = d.get('file') if have else None
                if not rel:
                    base, k = f"manuals/{it['id']}/{d.get('type', 'other')}-{slug(d.get('title'))}", 2
                    rel = base + ext
                    used = {x.get('file') for x in docs if x is not d}
                    while rel in used or (ROOT / rel).exists():
                        rel, k = f'{base}-{k}{ext}', k + 1
                p = ROOT / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
                d.update(file=rel, mime=ctype or mimetypes.guess_type(rel)[0] or '', size=len(data), sha256=sha(data),
                         fetched=date.today().isoformat())
                by_url.setdefault(d['url'], d)
                changed = True
            elif d.get('kind') == 'file':
                p = ROOT / (d.get('file') or '')
                if not d.get('file') or not p.is_file():
                    problems.append(f"{it['id']}: missing uploaded file {d.get('file')} (export the database zip from the app in Admin mode and apply it with tools/equipment_db.py import)")
                    continue
                b = p.read_bytes()
                if d.get('sha256') != sha(b) or d.get('size') != len(b):
                    d.update(size=len(b), sha256=sha(b))
                    changed = True
    if dry:
        return
    if changed:
        for p, m in files:
            if json.dumps(m, sort_keys=True) != before[p]:
                equipment_db.wj(p, m)
                print('updated', p.relative_to(ROOT).as_posix())
    docs = []
    for it in lib.get('items', []):
        for d in it.get('docs') or []:
            docs.append({'model': it['id'], 'modelName': it.get('name', ''), 'brand': it.get('brand', ''), 'part': it.get('model', ''),
                         'category': it.get('category', ''), 'id': d.get('id'), 'type': d.get('type'), 'title': d.get('title'),
                         'kind': d.get('kind'), 'copy': d.get('copy', True), 'note': d.get('note'), 'file': d.get('file'), 'url': d.get('url'), 'mime': d.get('mime'),
                         'size': d.get('size'), 'sha256': d.get('sha256'), 'added': d.get('added'), 'fetched': d.get('fetched')})
    MAN.mkdir(exist_ok=True)
    manifest = {'app': 'kh-manuals', 'version': 1, 'generated': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'docs': docs}
    (MAN / 'index.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    print(f'manuals/index.json: {len(docs)} documents')
    for p in problems:
        print('PROBLEM', p)
    if changed:
        print('Run python build.py to rebuild index.html.')


if __name__ == '__main__':
    main()

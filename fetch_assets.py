#!/usr/bin/env python3
"""TRIPPEDD Animation Studio - on-demand asset fetcher.

Reads manifests/sources/*.json (lists of items) and downloads each item into
library/<group>/<source>/<id>/ . Idempotent (a .done marker per item), records
every downloaded file with SHA-256 in library/_fetch_log.jsonl, and refuses to
fetch anything whose license is not on the commercial-safe allow-list.

Usage:
  fetch_assets.py                          # fetch everything in all manifests
  fetch_assets.py --manifest hdris         # only manifests/sources/hdris.json
  fetch_assets.py --only kenney:city-kit-roads,polyhaven:brown_photostudio_02
  fetch_assets.py --group env --dry-run
  fetch_assets.py --budget-gb 15 --min-free-gb 19 --jobs 6
"""
import argparse, concurrent.futures as cf, hashlib, io, json, os, re, shutil, sys, threading, time, urllib.parse, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get('STUDIO_LIBRARY', os.path.join(HERE, 'library'))
MAN = os.path.join(HERE, 'manifests', 'sources')
UA = {'User-Agent': 'Mozilla/5.0 (TRIPPEDD-Animation-Studio fetch_assets.py)'}
ALLOWED = ('CC0', 'CC-BY', 'MIT', 'Apache', 'BSD', 'OFL', 'Zlib', 'Unlicense', 'Public Domain', 'Royalty-free-commercial', 'CMU-free-use')
LOCK = threading.Lock()
STATS = {'bytes': 0, 'ok': 0, 'skip': 0, 'fail': 0}


def get(url, timeout=300, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


def get_file(url, path, timeout=900, tries=3, headers=None, opener=None):
    """Stream a (possibly large) download to disk without holding it in RAM."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers or UA)
            with (opener.open(req, timeout=timeout) if opener else urllib.request.urlopen(req, timeout=timeout)) as r, open(path, 'wb') as f:
                shutil.copyfileobj(r, f, 1 << 20)
            return path
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


def unzip_file(zpath, dest, keep=None, strip_root=False, flatten_prefix=None):
    out = []
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if not n.endswith('/')]
        root = names[0].split('/')[0] + '/' if strip_root and names else ''
        for n in names:
            rel = n[len(root):] if root and n.startswith(root) else n
            if flatten_prefix and rel.startswith(flatten_prefix):
                rel = rel[len(flatten_prefix):]
            if keep and not re.search(keep, rel, re.I):
                continue
            if '..' in rel.split('/') or rel.startswith('__MACOSX'):
                continue
            out.append(save(os.path.join(dest, rel), z.read(n)))
    return out


def tmpfile(name):
    d = os.path.join(LIB, '_tmp'); os.makedirs(d, exist_ok=True)
    return os.path.join(d, f'{threading.get_ident()}_{re.sub(r"[^A-Za-z0-9_.-]", "_", name)}')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def log(rec):
    with LOCK:
        with open(os.path.join(LIB, '_fetch_log.jsonl'), 'a') as f:
            f.write(json.dumps(rec) + '\n')


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)
    with LOCK:
        STATS['bytes'] += len(data)
    return {'path': os.path.relpath(path, LIB), 'sha256': sha(data), 'bytes': len(data)}


def unzip(data, dest, keep=None, flatten_prefix=None):
    z = zipfile.ZipFile(io.BytesIO(data))
    out = []
    for n in z.namelist():
        if n.endswith('/'):
            continue
        if keep and not re.search(keep, n, re.I):
            continue
        rel = n
        if flatten_prefix and rel.startswith(flatten_prefix):
            rel = rel[len(flatten_prefix):]
        if '..' in rel.split('/'):
            continue
        out.append(save(os.path.join(dest, rel), z.read(n)))
    return out


# ---------------------------------------------------------------- source handlers
def h_polyhaven(it, dest):
    aid = it['asset_id']; kind = it['kind']; res = it.get('res', '2k' if kind == 'hdri' else '1k')
    files = json.loads(get(f'https://api.polyhaven.com/files/{aid}'))
    out = []
    if kind == 'hdri':
        u = files['hdri'][res]['hdr']['url']; out.append(save(os.path.join(dest, os.path.basename(u)), get(u)))
        if it.get('preview', True):  # small 512px thumbnail (the full tonemapped JPG is ~25 MB)
            out.append(save(os.path.join(dest, aid + '_preview.png'), get(f'https://cdn.polyhaven.com/asset_img/thumbs/{aid}.png?width=512&height=256')))
    elif kind == 'texture':
        for m in ['Diffuse', 'nor_gl', 'Rough', 'arm', 'Displacement', 'AO', 'Metal']:
            if m in files and res in files[m]:
                f = files[m][res].get('jpg') or files[m][res].get('png')
                if f:
                    out.append(save(os.path.join(dest, os.path.basename(f['url'])), get(f['url'])))
    else:
        g = files['gltf'][res]['gltf']
        out.append(save(os.path.join(dest, os.path.basename(g['url'])), get(g['url'])))
        for rel, f in g.get('include', {}).items():
            out.append(save(os.path.join(dest, rel), get(f['url'])))
    return out


def h_ambientcg(it, dest):
    aid = it['asset_id']; res = it.get('res', '1K-JPG')
    t = get_file(f'https://ambientcg.com/get?file={aid}_{res}.zip', tmpfile(aid + '.zip'))
    try:
        return unzip_file(t, dest, keep=r'\.(jpg|png|mtlx)$')
    finally:
        os.remove(t)


def h_kenney(it, dest):
    slug = it['asset_id']
    page = get('https://kenney.nl/assets/' + slug).decode('utf8', 'ignore')
    m = re.search(r'https://kenney\.nl/media/pages/assets/[^"\']+\.zip', page)
    if not m:
        raise RuntimeError('no zip link on kenney page')
    if 'CC0' not in page and 'Creative Commons' not in page:
        raise RuntimeError('kenney page license field not found')
    t = get_file(m.group(0), tmpfile(slug + '.zip'))
    try:
        return unzip_file(t, dest, keep=it.get('keep'))  # keep= regex, e.g. GLB/OGG only to stay compact
    finally:
        os.remove(t)


def h_url(it, dest):
    name = it.get('filename') or os.path.basename(urllib.parse.urlparse(it['url']).path)
    if it.get('unzip'):
        t = get_file(it['url'], tmpfile(name))
        try:
            return unzip_file(t, dest, keep=it.get('keep'), flatten_prefix=it.get('strip'))
        finally:
            os.remove(t)
    return [save(os.path.join(dest, name), get(it['url']))]


def h_github(it, dest):
    """GitHub repo subset via codeload zip (it['repo'], it['ref'], it['keep'] regex)."""
    url = f"https://codeload.github.com/{it['repo']}/zip/{it.get('ref', 'HEAD')}"
    t = get_file(url, tmpfile(it['asset_id'] + '.zip'))
    try:
        return unzip_file(t, dest, keep=it.get('keep'), strip_root=True)
    finally:
        os.remove(t)


def h_itch(it, dest):
    """itch.io name-your-price ($0) download flow (no account): page csrf -> download_url -> file/<upload>."""
    import http.cookiejar
    cj = http.cookiejar.CookieJar(); op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    H = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36'}
    def rd(u, data=None):
        return op.open(urllib.request.Request(u, data=data, headers=H), timeout=120).read().decode('utf8', 'ignore')
    base = f"https://{it['author']}.itch.io/{it['asset_id']}"
    page = rd(base)
    tok = re.search(r'csrf_token" value="([^"]+)', page).group(1)
    durl = json.loads(rd(base + '/download_url', urllib.parse.urlencode({'csrf_token': tok}).encode()))['url']
    dl = rd(durl); tok2 = re.search(r'csrf_token" value="([^"]+)', dl).group(1)
    ups = list(zip(re.findall(r'data-upload_id="(\d+)"', dl), re.findall(r'class="name"[^>]*>([^<]*)<', dl)))
    pat = it.get('upload_match')
    sel = [u for u in ups if (re.search(pat, u[1], re.I) if pat else True)] or ups[:1]
    out = []
    for uid, name in sel[: it.get('max_uploads', 1)]:
        j = json.loads(rd(f"{base}/file/{uid}?source=game_download", urllib.parse.urlencode({'csrf_token': tok2}).encode()))
        t = get_file(j['url'], tmpfile(f'{uid}.zip'), headers=H)
        try:
            if zipfile.is_zipfile(t):
                out += unzip_file(t, dest, keep=it.get('keep'))
            else:
                out.append(save(os.path.join(dest, name), open(t, 'rb').read()))
        finally:
            os.remove(t)
        it.setdefault('uploads_fetched', []).append({'upload_id': uid, 'name': name})
    return out


def h_github_files(it, dest):
    out = []
    for p in it['files']:
        u = f"https://raw.githubusercontent.com/{it['repo']}/{it.get('ref', 'HEAD')}/{urllib.parse.quote(p)}"
        out.append(save(os.path.join(dest, os.path.basename(p)), get(u)))
    return out


def h_polypizza(it, dest):
    s = get('https://poly.pizza/m/' + it['asset_id']).decode('utf8', 'ignore')
    g = re.search(r'https://static\.poly\.pizza/([0-9a-f-]{36})\.glb', s)
    if not g:
        raise RuntimeError('no glb link')
    name = re.sub(r'[^A-Za-z0-9_.-]+', '_', it.get('name', it['asset_id'])) + '.glb'
    return [save(os.path.join(dest, name), get(g.group(0)))]


def oga_info(slug):
    s = get('https://opengameart.org/content/' + slug).decode('utf8', 'ignore')
    lic = re.search(r'field-name-field-art-licenses(.*?)field-name-(collect|favorites)', s, re.S)
    lics = sorted(set(l.strip() for l in re.findall(r"class='license-name'>([^<]+)<", lic.group(1)))) if lic else []
    auth = re.findall(r'field-name-author-submitter.*?<a href="/users/[^"]+">([^<]+)</a>', s, re.S)[:1]
    fs = re.search(r'field-name-field-art-files(.*?)</div></div></div>', s, re.S)
    files = list(dict.fromkeys(re.findall(r'<a href="(https://opengameart\.org/sites/default/files/[^"]+)" type="[^"]*length=(\d+)', fs.group(1)))) if fs else []
    t = re.search(r'<title>(.*?)</title>', s)
    import html as _h
    return {'licenses': lics, 'author': auth[0] if auth else None, 'files': files,
            'title': _h.unescape(t.group(1)).split('|')[0].strip() if t else slug}


def h_oga(it, dest):
    """OpenGameArt page: verifies the page License field is CC0 or plain CC-BY (no SA/NC) before downloading."""
    i = oga_info(it['asset_id']); lic = i['licenses']
    if 'CC0' in lic:  # OGA multi-licensing lets the user pick any listed license -> select CC0
        cls = 'CC0-1.0'
        if lic != ['CC0']: it['license_note'] = f'multi-licensed on OGA {lic}; CC0 option selected'
    elif lic and all(l.startswith('CC-BY') and 'SA' not in l and 'NC' not in l for l in lic):
        cls = lic[0]
        it['attribution'] = f'"{i["title"]}" by {i["author"]} (https://opengameart.org/content/{it["asset_id"]}), {" / ".join(lic)}'
    else:
        raise RuntimeError(f'license not commercial-safe on page: {lic}')
    it['license'] = cls; it['name'] = i['title']; it['authors'] = [i['author']] if i['author'] else []
    out = []
    for f, n in i['files']:
        if int(n) > it.get('max_bytes', 60_000_000):
            continue
        fn = urllib.parse.unquote(f.rsplit('/', 1)[1])
        if fn.lower().endswith('.zip'):
            t = get_file(f, tmpfile(fn))
            try:
                out += unzip_file(t, os.path.join(dest, fn[:-4]), keep=it.get('keep', r'\.(png|jpg|wav|ogg|mp3|flac|txt)$'))
            finally:
                os.remove(t)
        elif re.search(it.get('keep', r'\.(png|jpg|wav|ogg|mp3|flac|txt)$'), fn, re.I):
            out.append(save(os.path.join(dest, fn), get(f)))
    if not out:
        raise RuntimeError('no matching files')
    return out


HANDLERS = {'polyhaven': h_polyhaven, 'ambientcg': h_ambientcg, 'kenney': h_kenney, 'url': h_url,
            'github': h_github, 'itch': h_itch, 'oga': h_oga, 'github_files': h_github_files, 'polypizza': h_polypizza}


def license_ok(lic):
    return any(lic.upper().startswith(a.upper()) for a in ALLOWED)


def dest_of(it):
    return os.path.join(LIB, it['group'], it['source'], it.get('dest_id', it['asset_id']))


def free_gb():
    st = os.statvfs(LIB); return st.f_bavail * st.f_frsize / 1e9


def fetch(it, args):
    key = f"{it['source']}:{it['asset_id']}"
    dest = dest_of(it); done = os.path.join(dest, '.done')
    if os.path.exists(done):
        with LOCK: STATS['skip'] += 1
        return key, 'skip'
    sie = it.get('skip_if_exists')
    if sie and os.path.exists(os.path.expandvars(sie.replace('$STUDIO_BOX_ROOT', os.environ.get('STUDIO_BOX_ROOT', '/workspace')))):
        with LOCK: STATS['skip'] += 1
        return key, 'skip (already staged on this machine: ' + sie + ')'
    if it.get('optional') and not args.include_optional:
        return key, 'skip (optional; pass --include-optional)'
    if not license_ok(it.get('license', '')):
        return key, 'REFUSED license ' + it.get('license', 'UNKNOWN')
    if STATS['bytes'] / 1e9 > args.budget_gb or free_gb() < args.min_free_gb:
        return key, 'STOP budget/disk guard'
    if args.dry_run:
        return key, 'would fetch -> ' + os.path.relpath(dest, LIB)
    try:
        files = HANDLERS[it['source']](it, dest)
        meta = {k: v for k, v in it.items() if k not in ('keep',)}
        meta.update(files=files, fetched_at=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
        with open(os.path.join(dest, 'asset.json'), 'w') as f:
            json.dump(meta, f, indent=1)
        open(done, 'w').write(time.strftime('%Y-%m-%dT%H:%M:%S%z'))
        log({'key': key, 'dest': os.path.relpath(dest, LIB), 'n_files': len(files), 'bytes': sum(x['bytes'] for x in files), 'license': it['license']})
        with LOCK: STATS['ok'] += 1
        return key, f'ok {len(files)} files {sum(x["bytes"] for x in files)/1e6:.1f} MB'
    except Exception as e:
        shutil.rmtree(dest, ignore_errors=True)
        with LOCK: STATS['fail'] += 1
        log({'key': key, 'error': str(e)[:300]})
        return key, 'FAIL ' + str(e)[:200]


def load_items(manifests=None):
    items = []
    for fn in sorted(os.listdir(MAN)):
        if not fn.endswith('.json') or (manifests and fn[:-5] not in manifests):
            continue
        for it in json.load(open(os.path.join(MAN, fn)))['items']:
            it.setdefault('manifest', fn[:-5]); items.append(it)
    return items


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--manifest', action='append'); ap.add_argument('--only'); ap.add_argument('--group')
    ap.add_argument('--budget-gb', type=float, default=15); ap.add_argument('--min-free-gb', type=float, default=float(os.environ.get('STUDIO_MIN_FREE_GB', 5)), help='stop when free disk drops below this (studio box: export STUDIO_MIN_FREE_GB=19)')
    ap.add_argument('--jobs', type=int, default=6); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--include-optional', action='store_true', help='also fetch items marked optional (large datasets)')
    ap.add_argument('--core', action='store_true', help='only the small core set used by the templates (manifests/core.json)')
    args = ap.parse_args()
    os.makedirs(LIB, exist_ok=True)
    items = load_items(args.manifest)
    if args.core:
        core = set(json.load(open(os.path.join(HERE, 'manifests', 'core.json')))['keys'])
        items = [i for i in items if f"{i['source']}:{i['asset_id']}" in core]
    if args.only:
        want = set(args.only.split(','))
        items = [i for i in items if f"{i['source']}:{i['asset_id']}" in want]
    if args.group:
        items = [i for i in items if i['group'] == args.group]
    print(f'{len(items)} items; free {free_gb():.1f} GB; budget {args.budget_gb} GB', flush=True)
    with cf.ThreadPoolExecutor(args.jobs) as ex:
        for key, st in ex.map(lambda i: fetch(i, args), items):
            print(f'{key}: {st}', flush=True)
    print(json.dumps(STATS | {'gb': round(STATS['bytes'] / 1e9, 3), 'free_gb': round(free_gb(), 1)}))


if __name__ == '__main__':
    main()

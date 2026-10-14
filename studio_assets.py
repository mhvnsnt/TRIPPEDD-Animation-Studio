"""Shared helpers: resolve asset refs, decode GLBs for Blender, hashing."""
import hashlib, json, os, re, sqlite3, struct, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get('STUDIO_CACHE', os.path.join(os.path.expanduser('~'), '.cache', 'trippedd-studio'))
NODE_TOOLS = os.path.join(HERE, 'tools', 'node')
BLENDER = os.environ.get('STUDIO_BLENDER') or os.environ.get('BLENDER') or next((p for p in ['/workspace/oss/blender/blender-4.2.3-linux-x64/blender', '/usr/bin/blender', '/usr/local/bin/blender'] if os.path.exists(p)), 'blender')

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def _glob1(p):
    """'**' / '*' in a ref -> first sorted match (lets fallbacks survive differing zip layouts); literal paths untouched."""
    if '*' not in p: return p
    import glob as _g
    m = sorted(_g.glob(p, recursive=True))
    return m[0] if m else p

def resolve(ref, spec_dir=None):
    """Asset ref forms: library:<p> | box:<p> | repo:<name>:<p> | find:type=hdri,tag=night[,tag=..][,text=..] | abs/rel path."""
    if ref is None: return None
    if isinstance(ref, (list, tuple)):  # fallbacks: first ref that exists on this machine wins
        last = None
        for r in ref:
            try:
                last = resolve(r, spec_dir)
                if last and os.path.exists(last): return last
            except FileNotFoundError:
                continue
        return last
    if ref.startswith('library:'): return _glob1(os.path.join(os.environ.get('STUDIO_LIBRARY', os.path.join(HERE, 'library')), ref[8:]))
    if ref.startswith('box:'): return _glob1(os.path.join(os.environ.get('STUDIO_BOX_ROOT', '/workspace'), ref[4:]))
    if ref.startswith('repo:'):
        _, name, p = ref.split(':', 2)
        base = os.environ.get('STUDIO_REPO_' + name.upper().replace('-', '_'))
        if not base and os.path.basename(os.path.dirname(HERE)) == 'vendor': base = os.path.dirname(os.path.dirname(HERE))
        return os.path.join(base or '.', p)
    if ref.startswith('find:'):
        q = dict(kv.split('=', 1) for kv in ref[5:].split(',') if '=' in kv)
        tags = [kv.split('=', 1)[1] for kv in ref[5:].split(',') if kv.startswith('tag=')]
        c = sqlite3.connect(os.path.join(HERE, 'catalog', 'catalog.sqlite'))
        sql, p = 'SELECT root, path FROM assets WHERE 1=1', []
        if 'type' in q: sql += ' AND type=?'; p.append(q['type'])
        for t in tags: sql += ' AND tags LIKE ?'; p.append(f'% {t} %')
        if 'text' in q: sql += ' AND name LIKE ?'; p.append(f"%{q['text']}%")
        for root, path in c.execute(sql + ' ORDER BY name', p):
            r = resolve(f'{root}:{path}' if root in ('library', 'box') else f'{root}:{path}')
            if r and os.path.exists(r): return r
        raise FileNotFoundError('no catalog match for ' + ref)
    if spec_dir and not os.path.isabs(ref): return os.path.normpath(os.path.join(spec_dir, ref))
    return ref

def glb_ext(path):
    try:
        with open(path, 'rb') as f:
            h = f.read(20)
            if h[:4] != b'glTF': return []
            return json.loads(f.read(struct.unpack('<I', h[12:16])[0])).get('extensionsUsed', [])
    except Exception:
        return []

def blender_ready(path):
    """Return a path Blender can import (decodes meshopt/webp into the cache; source untouched)."""
    if not path or not path.lower().endswith('.glb'): return path
    if not set(glb_ext(path)) & {'EXT_meshopt_compression', 'EXT_texture_webp', 'KHR_draco_mesh_compression'}: return path
    os.makedirs(os.path.join(CACHE, 'decoded'), exist_ok=True)
    out = os.path.join(CACHE, 'decoded', sha256(path)[:16] + '_' + os.path.basename(path))
    if not os.path.exists(out):
        subprocess.run(['node', os.path.join(NODE_TOOLS, 'decode_glb.mjs'), path, out], check=True, capture_output=True)
    return out

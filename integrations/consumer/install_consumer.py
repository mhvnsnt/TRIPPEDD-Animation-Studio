#!/usr/bin/env python3
"""Wire a consumer repo (game / show / studio repo) to TRIPPEDD-Animation-Studio.

  install_consumer.py --consumer /path/to/checkout --repo Brutal-Fist --mode submodule|config \
      --studio-url https://github.com/mhvnsnt/TRIPPEDD-Animation-Studio.git --studio-commit <sha> --index repo_assets.json

Adds ONLY new paths (plus one appended .gitmodules entry in submodule mode, and an appended AGENTS.md section if AGENTS.md exists):
  vendor/animation-studio                (submodule gitlink pinned to --studio-commit; config mode: cloned by the setup script, never committed)
  tools/studio-pipeline/README.md        (how to use + playbook pointer)
  tools/studio-pipeline/studio.config.json  (repo cast / clips / stages -> shared catalog refs)
  tools/studio-pipeline/repo_assets.json (this repo's own media, contributed to the shared index)
  tools/studio-pipeline/studio.sh        (wrapper: render / validate / find / index)
  tools/studio-pipeline/shots/example_<cast>.yaml  (example shot using this repo's own cast)
  scripts/setup-animation.sh             (one command: init submodule / pinned clone, venv, fetch core assets, validate)
Never overwrites an existing file (exits non-zero instead).
"""
import argparse, json, os, re, subprocess, sys

PLAYBOOK_POINTER = """## Playbooks (read first)
Before making any video, kit, or animation from this repo, read the studio playbooks in
`vendor/animation-studio/docs/playbooks/` (index: `docs/playbooks/README.md` in
[TRIPPEDD-Animation-Studio](https://github.com/mhvnsnt/TRIPPEDD-Animation-Studio/tree/main/docs/playbooks)).
**The media proof standard (`media-proof-standard.md`) is mandatory**: reopen output bytes, ffprobe, SHA-256, look at check frames;
UNKNOWN is never PASS.
"""

AGENTS_APPEND = """
<!-- trippedd-animation-studio:start -->
## Animation / video / kit work (TRIPPEDD Animation Studio)
Before making videos, kits, or animation, read the studio playbooks at `vendor/animation-studio/docs/playbooks/`
(run `scripts/setup-animation.sh` first; see `tools/studio-pipeline/README.md`). The media proof standard is mandatory.
<!-- trippedd-animation-studio:end -->
"""

def write_new(path, text, mode=0o644):
    if os.path.exists(path): sys.exit(f'refusing to overwrite existing {path}')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f: f.write(text)
    os.chmod(path, mode)

def env_name(repo): return 'STUDIO_REPO_' + repo.upper().replace('-', '_')

def pick_cast(assets, limit):
    ch = [a for a in assets if a['type'] == 'character' and a['path'].lower().endswith(('.glb', '.gltf', '.vrm', '.fbx'))
          and not a.get('lfs_pointer') and not a['license'].startswith('UNKNOWN')]
    variant = re.compile(r'(_rig\d+|_rigready|_skinned|_rigged|_orig|_dec|_severed|_minion|_proxy|_lod\d|_test|_old|_backup|_tmp|_draft)', re.I)
    def score(a):
        n = os.path.splitext(os.path.basename(a['path']))[0]
        return (bool(variant.search(n)), 'public/models' not in a['path'], len(n), a['path'])
    ch.sort(key=score)
    return ch[:limit]

def pick_clip(assets):
    for a in assets:
        p = a['path'].lower()
        if a['type'] == 'motion' and p.endswith('.bvh') and not a.get('lfs_pointer'): return a
    for a in assets:
        p = a['path'].lower()
        if a['type'] == 'motion' and p.endswith(('.fbx', '.glb')) and not a.get('lfs_pointer') and not a['license'].startswith('UNKNOWN'): return a
    return None

CMU_CLIP = '[box:oss-anim-staging/cmu-mocap-bvh/bvh/014/14_01.bvh, library:motion/cmu/github_files/cmu-014/14_01.bvh]'

def example_spec(repo, cast, clip):
    slug = re.sub(r'[^a-z0-9]+', '_', repo.lower()).strip('_')
    L = [f'# Example shot for {repo}: this repo\'s own cast on a CC0 studio stage (orbit camera, retargeted mocap, dust, music).',
         '# Validate:  tools/studio-pipeline/studio.sh validate tools/studio-pipeline/shots/' + f'example_{slug}.yaml',
         '# Preview:   tools/studio-pipeline/studio.sh render tools/studio-pipeline/shots/' + f'example_{slug}.yaml --preview',
         '# Render:    tools/studio-pipeline/studio.sh render tools/studio-pipeline/shots/' + f'example_{slug}.yaml',
         f'scene: {slug}_cast_turntable', 'fps: 24', 'duration: 6', 'resolution: [960, 540]', 'engine: cycles', 'samples: 12',
         "render: {bounces: 3, noise_threshold: 0.1, texture_limit: '1024'}", '',
         'hdri: {asset: library:env/hdri/polyhaven/photo_studio_loft_hall/photo_studio_loft_hall_2k.hdr, strength: 0.35, background_strength: 0.06, rotation: 0}',
         'set:', '  ground: {texture: library:env/texture/polyhaven/concrete_floor_02, size: 30, uv_scale: 10, z: 0}', '', 'characters:']
    stand_in = not cast
    if stand_in:
        L += ['  # MODEL_MISSING: no rigged character GLB found in this repo -> STAND-IN from the CC0 library (Quaternius universal base character).',
              '  - name: STAND-IN', '    glb: "library:characters/**/Superhero_Male_FullBody.gltf"', f'    clip: {CMU_CLIP}',
              '    clip_range: [240, 960]', '    clip_fps: 120', '    height: 1.8', '    mark: [0, 0, 0]', '    in_place: true']
    for i, a in enumerate(cast):
        x = 0 if len(cast) == 1 else (-0.9 if i == 0 else 0.9)
        L += [f'  - name: {os.path.splitext(os.path.basename(a["path"]))[0]}', f'    glb: "repo:{repo}:{a["path"]}"   # this repo\'s own cast (read-only)']
        if clip and clip['path'].lower().endswith('.bvh'):
            L += [f'    clip: "repo:{repo}:{clip["path"]}"   # this repo\'s own clip']
        elif clip:
            L += [f'    clip: "repo:{repo}:{clip["path"]}"   # this repo\'s own clip (multi-clip files: set clip_name)']
        else:
            L += [f'    clip: {CMU_CLIP}   # STAND-IN motion: CMU 14_01 boxing (CMU free-use); swap for this repo\'s own clip',
                  '    clip_range: [240, 960]', '    clip_fps: 120']
        L += ['    height: 1.85', f'    mark: [{x}, 0, 0]', f'    facing: {0 if len(cast) == 1 else (-25 if i == 0 else 25)}', '    in_place: true']
    L += ['', 'camera:', '  type: orbit', '  center: [0, 0, 1.0]', '  radius: 4.2', '  height: 1.3', '  start_deg: -40', '  end_deg: 40', '  lens: 40',
          '  dof: {fstop: 3.5, focus: char0:spine1}', '',
          'lights:', '  - {type: area, pos: [-2.5, -2.5, 3.0], target: char0:head, power: 450, color: [1.0, 0.92, 0.82], size: 2.5}',
          '  - {type: area, pos: [2.8, -1.5, 2.2], target: char0:head, power: 160, color: [0.8, 0.9, 1.0], size: 3}',
          '  - {type: spot, pos: [0, 3.0, 3.6], target: char0:spine1, power: 700, color: [0.55, 0.7, 1.0], cone: 60}', '',
          'vfx:', '  - {type: dust, at: [0, 0, 0.5], radius: 3.0, count: 250, start: 0, end: 6, life: 4.0}', '',
          'audio:', '  music: {asset: library:audio/music/oga/battle-theme-a/battleThemeA.mp3, gain_db: -6, fade_out: 1.0}', '',
          'post:', '  grade: teal_orange', '  grain: 4', '  vignette: true', '  fade_in: 0.4', '  fade_out: 0.6',
          f'  lower_third: {{name: "{(cast[0]["path"].rsplit("/", 1)[-1].rsplit(".", 1)[0] if cast else "STAND-IN").replace("_", " ")}", sub: "{repo}  |  studio pipeline example' + (' (STAND-IN cast)' if stand_in else '') + '", start: 0.8, end: 4.5, font: Anton, sub_font: Oswald}']
    return slug, '\n'.join(L) + '\n'

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--consumer', required=True); ap.add_argument('--repo', required=True); ap.add_argument('--mode', choices=['submodule', 'config'], required=True)
    ap.add_argument('--studio-url', required=True); ap.add_argument('--studio-commit', required=True); ap.add_argument('--index', required=True)
    ap.add_argument('--reason', default=''); ap.add_argument('--cast-limit', type=int, default=2)
    a = ap.parse_args()
    C = os.path.abspath(a.consumer); repo = a.repo; idx = json.load(open(a.index)); assets = idx['assets']
    here = os.path.dirname(os.path.abspath(__file__))
    tp = os.path.join(C, 'tools', 'studio-pipeline')
    if os.path.exists(os.path.join(C, 'vendor', 'animation-studio')) or os.path.exists(tp): sys.exit('already wired (vendor/animation-studio or tools/studio-pipeline exists)')
    cast_all = [a2 for a2 in assets if a2['type'] == 'character']
    cast = pick_cast(assets, a.cast_limit); clip = pick_clip(assets)
    def ref(x): return f'repo:{repo}:{x["path"]}'
    cfg = {'repo': repo, 'studio': {'url': a.studio_url, 'commit': a.studio_commit, 'path': 'vendor/animation-studio', 'mode': a.mode,
                                    'mode_reason': a.reason or ('git submodule' if a.mode == 'submodule' else 'config-only: pinned clone by scripts/setup-animation.sh')},
           'repo_root_env': env_name(repo), 'catalog_fragment': 'tools/studio-pipeline/repo_assets.json', 'indexed_commit': idx.get('commit'),
           'counts_by_type': idx.get('counts_by_type', {}),
           'cast': [{'name': os.path.splitext(os.path.basename(x['path']))[0], 'ref': ref(x), 'bytes': x.get('bytes'), 'protected': x.get('protected', False), 'license': x['license']} for x in cast_all[:300]],
           'clips': [{'name': os.path.splitext(os.path.basename(x['path']))[0], 'ref': ref(x), 'format': os.path.splitext(x['path'])[1].lstrip('.')} for x in assets if x['type'] == 'motion'][:500],
           'stages': [{'name': os.path.splitext(os.path.basename(x['path']))[0], 'ref': ref(x)} for x in assets if x['type'] == 'stage'][:300],
           'props': [{'name': os.path.splitext(os.path.basename(x['path']))[0], 'ref': ref(x)} for x in assets if x['type'] == 'prop'][:300],
           'audio': [{'name': os.path.splitext(os.path.basename(x['path']))[0], 'ref': ref(x), 'type': x['type']} for x in assets if x['type'] in ('music', 'sfx')][:300],
           'notes': ['Baked game JSON clips (three.js BF format) are cataloged but not yet importable in Blender (pending converter).',
                     'Protected = canonical roster/motion: read-only; the pipeline decodes copies to ~/.cache/trippedd-studio/decoded.',
                     'sha256 UNKNOWN in repo_assets.json until verified (studio.sh index --hash in a full checkout).']}
    slug, spec = example_spec(repo, cast, clip)
    write_new(os.path.join(tp, 'studio.config.json'), json.dumps(cfg, indent=1) + '\n')
    write_new(os.path.join(tp, 'repo_assets.json'), json.dumps(idx, indent=1) + '\n')
    write_new(os.path.join(tp, 'shots', f'example_{slug}.yaml'), spec)
    sh = open(os.path.join(here, 'studio.sh.in')).read().replace('@REPO@', repo).replace('@ENV@', env_name(repo))
    write_new(os.path.join(tp, 'studio.sh'), sh, 0o755)
    setup = open(os.path.join(here, 'setup-animation.sh.in')).read().replace('@REPO@', repo).replace('@URL@', a.studio_url).replace('@COMMIT@', a.studio_commit).replace('@MODE@', a.mode)
    sp = os.path.join(C, 'scripts', 'setup-animation.sh')
    if os.path.exists(sp): print('scripts/setup-animation.sh exists - left untouched; use tools/studio-pipeline/studio.sh setup')
    else: write_new(sp, setup, 0o755)
    # README
    counts = ', '.join(f'{k}: {v}' for k, v in sorted(idx.get('counts_by_type', {}).items())) or 'none found'
    mode_txt = ('`vendor/animation-studio` is a **git submodule** pinned to `' + a.studio_commit[:10] + '`.') if a.mode == 'submodule' else \
               ('**Config-only mode**: no submodule is committed (' + (a.reason or 'a submodule would affect this repo\'s build/deploy') + '). `scripts/setup-animation.sh` clones the studio at the pinned commit `' + a.studio_commit[:10] + '` into `vendor/animation-studio` (git-excluded locally).')
    cast_lines = '\n'.join(f'| {c["name"]} | `{c["ref"]}` |' + (' protected |' if c['protected'] else ' |') for c in cfg['cast'][:25]) or '| (none: example uses a labelled STAND-IN) | | |'
    readme = f"""# tools/studio-pipeline - {repo} x TRIPPEDD Animation Studio

This repo uses [TRIPPEDD-Animation-Studio](https://github.com/mhvnsnt/TRIPPEDD-Animation-Studio) (single source of truth for 3D animation / CGI:
asset catalog, fetchers, retargeting, Blender shot renderer, ffmpeg post, media proof).

{PLAYBOOK_POINTER}
## One-command setup
```bash
scripts/setup-animation.sh          # init studio ({a.mode} mode), venv + pyyaml, fetch the core CC0 asset set, validate the example shot
```
{mode_txt}
Needs: python3, ffmpeg, Blender 4.2 LTS (`export STUDIO_BLENDER=/path/to/blender`), node/npm (only for meshopt/webp GLBs), read access to the studio repo.

## Use
```bash
tools/studio-pipeline/studio.sh validate tools/studio-pipeline/shots/example_{slug}.yaml   # resolve every asset ref, no render
tools/studio-pipeline/studio.sh render   tools/studio-pipeline/shots/example_{slug}.yaml --preview
tools/studio-pipeline/studio.sh render   tools/studio-pipeline/shots/example_{slug}.yaml   # -> vendor/animation-studio/renders/<scene>/vNNN + proof
tools/studio-pipeline/studio.sh find --type character --root repo:{repo}                  # this repo's assets in the shared catalog
tools/studio-pipeline/studio.sh find --type hdri --tag night                               # shared CC0 library
tools/studio-pipeline/studio.sh retarget --target <char.glb> --source <clip.bvh|fbx|glb> --out out.glb --preview out.png
tools/studio-pipeline/studio.sh index                                                     # refresh repo_assets.json from this checkout
```
Asset refs in shot specs: `repo:{repo}:<path>` (this repo, via `${env_name(repo)}` = repo root, set by studio.sh), `library:<path>` (shared CC0 library),
`find:type=..,tag=..` (catalog query). Full format: `vendor/animation-studio/shots/SPEC.md`.

## What this repo contributes to the shared index
`repo_assets.json` ({counts}) - indexed at commit `{(idx.get('commit') or '')[:10]}`; the same fragment lives in the studio repo at
`catalog/repo_index/{repo}.json`, so every repo can `find` this cast. Licenses: own media = `PROPRIETARY-TRIPPEDD`; third-party-looking paths = `UNKNOWN-third-party (verify)`.

| cast (first 25 of {len(cfg['cast'])}) | ref | |
|---|---|---|
{cast_lines}

Example shot: `shots/example_{slug}.yaml` ({'own cast: ' + ', '.join(os.path.basename(c['path']) for c in cast) if cast else 'MODEL_MISSING: no rigged character in this repo, STAND-IN used'}; motion: {('own clip ' + clip['path']) if clip else 'STAND-IN CMU 14_01 (CMU free-use)'}).

## Rules (studio law)
Canonical models / motion are read-only. Donor-first. Record licenses. Never generate AI faces for TRIPPEDD characters.
Renders are versioned, never overwritten; render claims need reopened bytes + SHA-256 (`post/proof.py` runs automatically).
"""
    write_new(os.path.join(tp, 'README.md'), readme)
    # AGENTS.md append (only if it exists; never overwrite)
    ag = os.path.join(C, 'AGENTS.md')
    if os.path.exists(ag):
        s = open(ag).read()
        if 'trippedd-animation-studio:start' not in s:
            with open(ag, 'a') as f: f.write(('' if s.endswith('\n') else '\n') + AGENTS_APPEND)
    # submodule gitlink without cloning
    if a.mode == 'submodule':
        gm = os.path.join(C, '.gitmodules'); s = open(gm).read() if os.path.exists(gm) else ''
        if 'vendor/animation-studio' not in s:
            with open(gm, 'a') as f:
                f.write(('' if (not s or s.endswith('\n')) else '\n') + f'[submodule "vendor/animation-studio"]\n\tpath = vendor/animation-studio\n\turl = {a.studio_url}\n\tbranch = main\n')
        subprocess.run(['git', '-C', C, 'update-index', '--add', '--cacheinfo', f'160000,{a.studio_commit},vendor/animation-studio'], check=True)
        subprocess.run(['git', '-C', C, 'add', '.gitmodules'], check=True)
    print(json.dumps({'repo': repo, 'mode': a.mode, 'cast_example': [c['path'] for c in cast], 'clip': clip['path'] if clip else None, 'n_assets': len(assets), 'agents_appended': os.path.exists(ag)}))

if __name__ == '__main__':
    main()

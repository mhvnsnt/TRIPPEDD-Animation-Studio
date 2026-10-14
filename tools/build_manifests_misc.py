#!/usr/bin/env python3
"""Writes the curated non-Poly-Haven manifests (Kenney, KayKit, Quaternius, ambientCG, fonts, audio, VFX)."""
import json, os, subprocess
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(HERE, 'manifests', 'sources')
def w(name, desc, items):
    json.dump({'description': desc, 'items': items}, open(os.path.join(S, name + '.json'), 'w'), indent=1); print(name, len(items))

K3D = r'(GLB format/|GLTF format/.*\.(gltf|bin|png)$|Textures/|colormap|License|Preview\.png$|Overview\.html$)'
kenney3d = {
 'city-kit-suburban': ['city', 'suburban', 'houses'], 'city-kit-industrial': ['city', 'industrial', 'factory'],
 'city-kit-commercial': ['city', 'commercial', 'skyscraper'], 'retro-urban-kit': ['city', 'urban', 'retro', 'street'],
 'space-kit': ['space', 'sci-fi'], 'space-station-kit': ['space', 'sci-fi', 'interior'], 'castle-kit': ['castle', 'medieval'],
 'pirate-kit': ['pirate', 'ship', 'tropical'], 'graveyard-kit': ['graveyard', 'halloween', 'horror'], 'holiday-kit': ['holiday', 'christmas'],
 'food-kit': ['food', 'props'], 'survival-kit': ['survival', 'camp', 'props'], 'platformer-kit': ['platformer', 'game'],
 'fantasy-town-kit': ['fantasy', 'town', 'medieval'], 'mini-dungeon': ['dungeon'], 'racing-kit': ['racing', 'track', 'cars'],
 'train-kit': ['train', 'rail'], 'watercraft-pack': ['boats', 'water'], 'blaster-kit': ['weapons', 'sci-fi'],
 'prototype-kit': ['prototype', 'blockout'], 'conveyor-kit': ['factory', 'industrial'], 'mini-arena': ['arena', 'fight'],
 'mini-market': ['market', 'shop', 'interior'], 'building-kit': ['buildings', 'modular'], 'modular-buildings': ['buildings', 'modular', 'city'],
 'tower-defense-kit': ['tower', 'game'], 'minigolf-kit': ['minigolf'], 'animated-characters-1': ['character', 'rigged', 'humanoid'],
 'animated-characters-2': ['character', 'rigged', 'humanoid'], 'animated-characters-3': ['character', 'rigged', 'humanoid'],
 'blocky-characters': ['character', 'rigged', 'blocky'], 'mini-characters-1': ['character', 'rigged', 'mini'],
 'weapon-pack': ['weapons', 'props'], 'car-kit': None, 'city-kit-roads': None, 'nature-kit': None, 'furniture-kit': None,
}
items = []
for slug, tags in kenney3d.items():
    if tags is None:  # already staged on the box (oss-anim-staging/stage-assets/*/kenney) -> catalogued in place, not re-downloaded
        continue
    grp = 'characters' if 'character' in tags else 'env/model'
    items.append({'source': 'kenney', 'asset_id': slug, 'kind': 'pack', 'group': grp, 'keep': K3D if 'character' not in tags else None,
                  'tags': tags, 'authors': ['Kenney (www.kenney.nl)'], 'license': 'CC0-1.0',
                  'license_evidence': 'kenney.nl asset page License: Creative Commons CC0 + License.txt in archive', 'source_url': f'https://kenney.nl/assets/{slug}'})
w('kenney_3d', 'Kenney 3D packs (GLB/glTF subset kept); CC0', items)

k2d = {'particle-pack': (['vfx', 'particles', 'sprites'], 'vfx'), 'smoke-particles': (['vfx', 'smoke', 'sprites'], 'vfx'),
       'splat-pack': (['vfx', 'splat', 'decals'], 'vfx'), 'ui-pack': (['ui', 'hud'], 'ui'), 'kenney-fonts': (['font', 'ui'], 'fonts'),
       'interface-sounds': (['sfx', 'ui'], 'audio/sfx'), 'sci-fi-sounds': (['sfx', 'sci-fi', 'laser', 'whoosh'], 'audio/sfx'),
       'digital-audio': (['sfx', 'digital', 'power-up'], 'audio/sfx'), 'casino-audio': (['sfx', 'cards', 'chips'], 'audio/sfx'),
       'ui-audio': (['sfx', 'ui', 'click'], 'audio/sfx'), 'voiceover-pack': (['sfx', 'voice', 'announcer'], 'audio/sfx'),
       'foley-sounds': (['sfx', 'foley', 'footsteps'], 'audio/sfx'), 'retro-sounds': (['sfx', 'retro'], 'audio/sfx'),
       'music-loops': (['music', 'loops'], 'audio/music'), 'crosshair-pack': (['ui', 'crosshair'], 'ui'), 'emotes-pack': (['ui', 'emotes'], 'ui')}
items = [{'source': 'kenney', 'asset_id': s, 'kind': 'pack', 'group': g, 'tags': t, 'authors': ['Kenney (www.kenney.nl)'], 'license': 'CC0-1.0',
          'keep': r'(\.(png|ogg|wav|ttf|otf|svg)$|License)' , 'license_evidence': 'kenney.nl asset page License: CC0', 'source_url': f'https://kenney.nl/assets/{s}'}
         for s, (t, g) in k2d.items()]
w('kenney_2d_audio', 'Kenney VFX/UI/audio/font packs; CC0', items)

KK = r'(\.(glb|gltf|bin)$|textures?/.*\.png$|LICEN[SC]E|README)'
kay = {'KayKit-Dungeon-Remastered-1.0': ['dungeon', 'fantasy'], 'KayKit-City-Builder-Bits-1.0': ['city', 'roads'],
       'KayKit-Character-Pack-Skeletons-1.0': ['character', 'rigged', 'skeleton'], 'KayKit-Restaurant-Bits-1.0': ['restaurant', 'interior', 'food'],
       'KayKit-Space-Base-Bits-1.0': ['space', 'sci-fi', 'base'], 'KayKit-Prototype-Bits-1.0': ['prototype', 'blockout'],
       'KayKit-Halloween-Bits-1.0': ['halloween', 'horror'], 'KayKit-Furniture-Bits-1.0': ['furniture', 'interior'],
       'KayKit-Medieval-Hexagon-Pack-1.0': ['medieval', 'hex', 'terrain']}
items = [{'source': 'github', 'asset_id': r, 'repo': f'KayKit-Game-Assets/{r}', 'kind': 'pack', 'group': 'characters' if 'character' in t else 'env/model',
          'keep': KK, 'tags': t, 'authors': ['Kay Lousberg (www.kaylousberg.com)'], 'license': 'CC0-1.0',
          'license_evidence': 'repo LICENSE / License.txt (CC0 1.0); kaylousberg.itch.io asset license CC0', 'source_url': f'https://github.com/KayKit-Game-Assets/{r}'}
         for r, t in kay.items()]
w('kaykit', 'KayKit packs from official KayKit-Game-Assets GitHub (GLB/glTF subset); CC0', items)

Q = r'(\.(glb|gltf|bin)$|\.png$|License|LICENSE|README)'
quat = {'downtown-city-megakit': ['city', 'downtown', 'street'], 'modular-sci-fi-megakit': ['sci-fi', 'modular', 'interior'],
        'stylized-nature-megakit': ['nature', 'trees', 'rocks'], 'fantasy-props-megakit': ['fantasy', 'props'],
        'medieval-village-megakit': ['medieval', 'village'], 'universal-base-characters': ['character', 'rigged', 'humanoid', 'base'],
        'lowpoly-modular-street': ['street', 'city'], 'sci-fi-essentials-kit': ['sci-fi', 'props'], '50-lowpoly-guns': ['weapons'],
        'lowpoly-cars': ['cars', 'vehicles'], 'modular-character-outfits-fantasy': ['character', 'rigged', 'outfits']}
items = [{'source': 'itch', 'author': 'quaternius', 'asset_id': s, 'kind': 'pack', 'group': 'characters' if 'character' in t else 'env/model',
          'upload_match': r'(standard|free|gltf|glb)', 'keep': Q, 'tags': t, 'authors': ['Quaternius'], 'license': 'CC0-1.0',
          'license_evidence': 'itch.io page: Free to use in personal, educational and commercial projects (CC0); quaternius.com', 'source_url': f'https://quaternius.itch.io/{s}'}
         for s, t in quat.items()]
w('quaternius', 'Quaternius free-tier packs via itch $0 flow (glTF subset); CC0', items)

acg = ['Asphalt031', 'Concrete046', 'Concrete044A', 'Bricks101', 'Bricks088', 'Metal049A', 'Metal053C', 'MetalPlates013', 'DiamondPlate008C',
       'CorrugatedSteel005A', 'Rust007', 'PaintedMetal017', 'Wood092', 'WoodFloor051', 'WoodFloor064', 'Planks037B', 'Plastic018A', 'Leather037',
       'Fabric062', 'Carpet016', 'Tiles132A', 'Tiles074', 'Marble016', 'Ground068', 'Ground054', 'Gravel040', 'Rock051', 'Grass004', 'Moss002',
       'Snow010A', 'PavingStones138', 'Plaster003', 'PaintedPlaster017', 'Facade020A', 'Graffiti002', 'Chainmail004', 'Fence007A', 'Lava004',
       'Ice004', 'Sponge003', 'Rubber004', 'Cardboard004', 'Paper006', 'Terrazzo018', 'Leather026', 'SheetMetal004', 'Foil002', 'MetalWalkway010',
       'OfficeCeiling006', 'Road007']
items = [{'source': 'ambientcg', 'asset_id': a, 'kind': 'texture', 'res': '1K-JPG', 'group': 'env/texture', 'tags': ['pbr'],
          'authors': ['ambientCG (Lennart Demes)'], 'license': 'CC0-1.0', 'license_evidence': 'https://docs.ambientcg.com/license/',
          'source_url': f'https://ambientcg.com/view?id={a}'} for a in acg]
w('ambientcg', 'ambientCG PBR materials 1K-JPG; CC0', items)

# OFL display fonts from google/fonts (exact files listed via the GitHub API at manifest-build time)
fonts = ['anton', 'bebasneue', 'oswald', 'blackopsone', 'bungee', 'russoone', 'teko', 'orbitron', 'monoton', 'permanentmarker',
         'rubikmonoone', 'bangers', 'metalmania', 'pirataone', 'staatliches', 'archivoblack', 'righteous', 'audiowide', 'pressstart2p',
         'sairastencilone', 'creepster', 'nosifer', 'rye', 'graduate', 'squadaone', 'fjallaone', 'barlowcondensed', 'bigshouldersdisplay',
         'exo2', 'kanit', 'chakrapetch', 'blackhansans', 'bowlbyone', 'alfaslabone', 'ultra', 'shrikhand', 'faustina', 'unifrakturmaguntia',
         'newrocker', 'specialelite', 'vt323', 'syncopate', 'michroma', 'sixcaps', 'passionone', 'luckiestguy', 'titanone', 'rammettoone']
items = []
for f in fonts:
    try:
        ls = json.loads(subprocess.check_output(['gh', 'api', f'repos/google/fonts/contents/ofl/{f}'], timeout=60))
    except Exception as e:
        print('font miss', f, e); continue
    files = [x['path'] for x in ls if x['name'].endswith(('.ttf', '.otf')) or x['name'] in ('OFL.txt', 'METADATA.pb')]
    if not any(p.endswith(('.ttf', '.otf')) for p in files):
        print('no ttf', f); continue
    items.append({'source': 'github_files', 'asset_id': f, 'repo': 'google/fonts', 'ref': 'main', 'files': files, 'kind': 'font', 'group': 'fonts',
                  'tags': ['font', 'display', 'title'], 'license': 'OFL-1.1', 'license_evidence': 'OFL.txt shipped alongside (google/fonts ofl/)',
                  'source_url': f'https://github.com/google/fonts/tree/main/ofl/{f}'})
w('fonts_ofl', 'OFL display/title fonts from google/fonts', items)

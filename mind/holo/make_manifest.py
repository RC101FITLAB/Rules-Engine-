# Builds mind/holo/manifest.json from Astra's clip JSON files (copied next to their .mp4 files). Run after adding a batch.
import json, glob, os, hashlib
here = os.path.dirname(os.path.abspath(__file__)); clips = []
for f in sorted(glob.glob(os.path.join(here, '*.json'))):
    if f.endswith('manifest.json') or f.endswith('pose.json') or f.endswith('faces.json'): continue
    j = json.load(open(f)); mp4 = os.path.join(here, j['file'])
    if not os.path.exists(mp4): continue
    clips.append({'file': j['file'], 'state': j['state'], 'fps': j.get('fps', 24), 'frames': j['frames'], 'loop': [j.get('loop_start_frame', 0), j.get('loop_end_frame_exclusive', j['frames'])],
                  'source': j.get('source', 'recorded'), 'once': bool(j.get('play_once') or j.get('playback') == 'one-shot'), 'next': j.get('next_state'),
                  'voice': j.get('optional_voice_cue'), 'cues': (j.get('emoji_cue') or {}).get('beats'), 'hold': j.get('hold_loop'), 'weight': j.get('weight', 1), 'accent': j.get('accent_frame'), 'variant': j.get('variant'), 'scale': j.get('scale'), 'ref': j.get('portrait_reference_box'), 'hand': j.get('hand_track'), 'look': j.get('look_xy'), 'feet': j.get('feet_xy'), 'jump': j.get('jump_frames'), 'mime': j.get('mime_set'), 'range': j.get('active_range'), 'hide': j.get('hide_frame'), 'fold': j.get('fold_frame'), 'loading': j.get('loading_loop'), 'seat': j.get('seated_range'), 'dist': j.get('distance'), 'reply': j.get('reply_state'), 'fx': j.get('projection_effect'), 'playback': j.get('playback'), 'beats': j.get('beat_frames'), 'bpm': j.get('bpm'), 'ears': j.get('headphone_ear_track'), 'body': j.get('full_body'), 'box': j.get('figure_box'), 'tint': j.get('color_gain'), 'fit': j.get('face_fit'), 'prop': j.get('prop_track'), 'title': j.get('title') if str(j.get('state','')).startswith('dance_evo') else None, 'wardrobe': j.get('wardrobe'), 'sha256': hashlib.sha256(open(mp4, 'rb').read()).hexdigest()})
faces = json.load(open(os.path.join(here, 'faces.json'))) if os.path.exists(os.path.join(here, 'faces.json')) else {}   # her face box [cx, cy, h] (fractions of the video) in the first and last frame, measured by tests/measure_faces.py: lets the player match her face across a cut
for c in clips:
    if faces.get(c['file']): c['face'] = faces[c['file']]
# v4.35 (Jason, UAT: "the head is constantly resizing"): her takes frame her head differently (a whole group about 13% smaller and
# higher). 'norm' = [s, ax, ay, dx, dy]: scale her by s about her face (ax, ay, fractions of her box) and shift by (dx, dy), so in every
# portrait take her face is the median size (0.370 of her box) at the median place (0.51, 0.44). Takes framed on purpose (walls, floor,
# tiny, home scenes, full body) are left alone.
REF_H, REF_X, REF_Y = .370, .51, .44
SKIP = ('catch_wall', 'land_floor', 'tiny_', 'home_', 'doze', 'wake', 'popcorn_dramatic')
def base_q(c):
    if c.get('body'): return None
    if c.get('fit') and not c.get('scale'): k = 1 / c['fit']; return (.5 * (1 - k), .3 * (1 - k), k, k)
    if c.get('scale') and c.get('ref'): k = 1 / c['scale']; return (-c['ref'][0] * k, -c['ref'][1] * k, k, k)
    return (0, 0, 1, 1)
for c in clips:
    q, f = base_q(c), c.get('face')
    if not q or not f or c['state'].startswith(SKIP): continue
    fs = [x for x in f if x and x[2] > .12]
    if not fs: continue
    cx = sum(q[0] + x[0] * q[2] for x in fs) / len(fs); cy = sum(q[1] + x[1] * q[3] for x in fs) / len(fs); h = sum(x[2] * q[3] for x in fs) / len(fs)
    s = REF_H / h
    if not (.8 <= s <= 1.25) or cy > .8: continue
    dx = max(-.06, min(.06, REF_X - cx)); dy = max(-.09, min(.09, REF_Y - cy))
    if abs(s - 1) < .01 and abs(dx) < .005 and abs(dy) < .005: continue
    c['norm'] = [round(s, 4), round(cx, 4), round(cy, 4), round(dx, 4), round(dy, 4)]
# a gesture's in, loop and out are one performance: they share the in's correction, so the seams stay seams
G = {}
for c in clips:
    if c.get('mime') and c['state'].startswith('mime_'): G.setdefault(c['mime'], {})[c['state'].rsplit('_', 1)[1]] = c
for g in G.values():
    base = g.get('in') and g['in'].get('norm')
    for part in ('loop', 'out'):
        if part in g:
            if base: g[part]['norm'] = base
            else: g[part].pop('norm', None)
json.dump({'by': 'Astra (performances, Elena v2 face) for Jason Jenkins and Wick; player by Claude', 'clips': clips}, open(os.path.join(here, 'manifest.json'), 'w'), indent=1)
print(len(clips), 'clips:', sorted(set(c['state'] for c in clips)))

# Builds mind/holo/manifest.json from Astra's clip JSON files (copied next to their .mp4 files). Run after adding a batch.
import json, glob, os, hashlib
here = os.path.dirname(os.path.abspath(__file__)); clips = []
for f in sorted(glob.glob(os.path.join(here, '*.json'))):
    if f.endswith('manifest.json') or f.endswith('pose.json'): continue
    j = json.load(open(f)); mp4 = os.path.join(here, j['file'])
    if not os.path.exists(mp4): continue
    clips.append({'file': j['file'], 'state': j['state'], 'fps': j.get('fps', 24), 'frames': j['frames'], 'loop': [j.get('loop_start_frame', 0), j.get('loop_end_frame_exclusive', j['frames'])],
                  'source': j.get('source', 'recorded'), 'once': bool(j.get('play_once') or j.get('playback') == 'one-shot'), 'next': j.get('next_state'),
                  'voice': j.get('optional_voice_cue'), 'cues': (j.get('emoji_cue') or {}).get('beats'), 'hold': j.get('hold_loop'), 'weight': j.get('weight', 1), 'accent': j.get('accent_frame'), 'variant': j.get('variant'), 'scale': j.get('scale'), 'ref': j.get('portrait_reference_box'), 'hand': j.get('hand_track'), 'look': j.get('look_xy'), 'feet': j.get('feet_xy'), 'jump': j.get('jump_frames'), 'mime': j.get('mime_set'), 'range': j.get('active_range'), 'hide': j.get('hide_frame'), 'fold': j.get('fold_frame'), 'loading': j.get('loading_loop'), 'seat': j.get('seated_range'), 'dist': j.get('distance'), 'reply': j.get('reply_state'), 'fx': j.get('projection_effect'), 'playback': j.get('playback'), 'beats': j.get('beat_frames'), 'bpm': j.get('bpm'), 'ears': j.get('headphone_ear_track'), 'body': j.get('full_body'), 'box': j.get('figure_box'), 'tint': j.get('color_gain'), 'fit': j.get('face_fit'), 'prop': j.get('prop_track'), 'title': j.get('title') if str(j.get('state','')).startswith('dance_evo') else None, 'wardrobe': j.get('wardrobe'), 'sha256': hashlib.sha256(open(mp4, 'rb').read()).hexdigest()})
faces = json.load(open(os.path.join(here, 'faces.json'))) if os.path.exists(os.path.join(here, 'faces.json')) else {}   # her face box [cx, cy, h] (fractions of the video) in the first and last frame, measured by tests/measure_faces.py: lets the player match her face across a cut
for c in clips:
    if faces.get(c['file']): c['face'] = faces[c['file']]
json.dump({'by': 'Astra (performances, Elena v2 face) for Jason Jenkins and Wick; player by Claude', 'clips': clips}, open(os.path.join(here, 'manifest.json'), 'w'), indent=1)
print(len(clips), 'clips:', sorted(set(c['state'] for c in clips)))

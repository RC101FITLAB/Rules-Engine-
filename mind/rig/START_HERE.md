# WICk · Elena character rig

Open **WICk_Pose_Room.html** in a WebGL 2 browser to turn Elena, play her three motions and move her face controls. The page includes its own copy of the GLB. Select **Full body** to see the feet, or **Wireframe** to inspect her geometry. Press **Neutral** before starting a new expression. Sliders can be combined.

## Working files

| File | Use |
| --- | --- |
| WICk_Elena.blend | Editable Blender 4.3 character, packed textures, shape keys, studio lighting and portrait camera |
| WICk_Elena.glb | Skinned glTF 2.0 model, embedded textures, expression targets and animation clips |
| WICkControls.mjs | Three.js helper for setting linked face weights and looking up bones by their original names |
| Rig.json | Exact exported bone hierarchy, mesh and morph names, clip durations and axis conventions |
| WICk_Pose_Room.html | Standalone interactive preview |
| WICk_Rig_Preview.mp4 | Ten-second comparison of the approved close-up and the animated GLB |

## What was matched

The face surface uses 468 landmarks from the approved Elena v2 listening clip. The eyes, eyelids, lips and underlying mouth opening have separate deformable geometry. The freckles, brows and blue fringe use the portrait as texture. Her proportions and clothes follow the full-body Tiny WICk jump reference from Section P. Scale is an artistic working scale of about 1.65 m.

The source material shows her primarily from the front. The back of her bob, skull depth, ear depth and rear clothing are modeled interpretations. Some illumination is baked into the photographic textures. Front and shallow three-quarter angles give the closest match. The hair is a textured volume with separate flyaways and three manual sway bones. The shoulder and hip surfaces are constructed in overlapping sections. Review close-up contact poses and large arm lifts from the shot camera. Speech shapes are hand-authored starting points for animation. The study has no audio.

## Animate in Blender

Select **WICk Rig**, enter Pose Mode, select a bone and rotate it. **Root** moves the entire character. **Hips** carries the torso and legs. **Clavicle**, **UpperArm**, **Forearm**, **Hand** and all thirty finger joints support gestures. The legs end in separate foot and toe bones. **Hair.L**, **Hair.R** and **Hair.Back** control the bob ends. The skeletal rig uses forward kinematics.

The scene opens with the **Listen** NLA track enabled. Each clip uses correspondingly named tracks on the armature and the affected mesh shape-key datablocks. For a custom shot, mute the sample tracks on the armature and the animated shape-key datablocks. Pose the bones, then insert rotation keyframes. Set matching shape key values on every mesh listed for a channel in **Rig.json**, then key those values. This keeps the eye surface with the eyelids and the oral cavity with the lips. Blender frames 1–73 span three seconds at 24 fps, with matching endpoints for the loop.

## Animate in Three.js

The GLB stands at ground level with Y up and its face toward +Z. Left and right refer to Elena's own body. Find clips by the names **Listen**, **Wave** and **SpeechStudy**. Each lasts three seconds. The following example assumes the host already has a Three.js scene, renderer and camera.

~~~js
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { bindWICk } from './WICkControls.mjs';

const gltf = await new GLTFLoader().loadAsync('./WICk_Elena.glb');
scene.add(gltf.scene);
const wick = bindWICk(gltf);
const mixer = new THREE.AnimationMixer(gltf.scene);
const listen = THREE.AnimationClip.findByName(gltf.animations, 'Listen');
mixer.clipAction(listen).play();

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  mixer.update(clock.getDelta());
  // Apply live speech or gaze overrides here, after the mixer updates.
  renderer.render(scene, camera);
});
~~~

For a manual pose, stop clip playback, call `wick.clearFace()`, then try `wick.setFace('viseme_OH', 0.65)` or `wick.setFace('blink.L', 1)`. Return the channel to zero to release it. `wick.bone('Index1.L')` returns the base knuckle of Elena’s left index finger. Use the helper for the original dotted names when Three.js sanitizes object names.

| Channel | Use |
| --- | --- |
| blink.L, blink.R | Close each eye independently |
| gazeLeft, gazeRight, gazeUp, gazeDown | Shift the gaze within the eyelid openings |
| browUp.L, browUp.R, browKnit | Brows raised or drawn together |
| smile.L, smile.R | Independent mouth corners |
| jawOpen | Neutral jaw opening |
| viseme_AA, viseme_EE, viseme_OH, viseme_OO | Four vowel mouth shapes |
| viseme_MBP, viseme_FV | Bilabial closure and lower-lip contact |

For a talking clip, derive timing from the recorded or synthesized line and crossfade neighboring visemes. The vowel keys already move the lower jaw. Start with a single vowel at a time before layering extra jaw motion. The GLB carries no automatic audio-to-viseme processing.

## Match a shot or drive a visualization

For an overlay, start with a near-frontal camera and a neutral face. Align the pupil centers, nose tip and chin to one video frame. Then match the head rotation before adjusting the expression. A transparent render from that camera can supply a silhouette, occlusion mask or projected line effect over the existing clip.

For a fingertip effect, attach an anchor to **Index3.L** or **Index3.R** and offset it toward the fingertip. In a web scene, project the anchor's world position through the active camera to get the screen contact point. For WICk’s scanning projection, animate a thin height band through the posed mesh in character-local space. This follows the live silhouette as her head and hands move.

This pack is an independent asset. Existing Section P MP4 and JSON pairs keep their normal clip workflow.

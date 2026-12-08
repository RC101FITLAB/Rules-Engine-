/* Rules Engine v3.89, Tiny Wick in 3D: Astra's rigged Elena, small, posed by code. The page moves her around the field (the game
   logic lives there); this module only poses and draws her: idle (her Listen clip), wave (her Wave clip), and procedural run,
   jump, punch, carry and fall, built by rotating her real bones from their rest pose. */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
export async function makeTiny(url) {
  const canvas = document.createElement('canvas'), renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, premultipliedAlpha: false }); renderer.setClearColor(0, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(22, 0.75, .1, 30), gltf = await new GLTFLoader().loadAsync(url), root = gltf.scene, rig = new THREE.Group(); rig.add(root); scene.add(rig);
  scene.add(new THREE.HemisphereLight(0xdff6ff, 0x3a5a70, 3.2)); const key = new THREE.DirectionalLight(0xffffff, 2.2);   /* lit brightly: a small hologram has to read against dark code */ key.position.set(1, 2, 3); scene.add(key);
  root.traverse(o => { if (o.isMesh) { o.frustumCulled = false; const m = o.material; if (m) { m.transparent = true; m.depthWrite = true; if (/bob|locks/i.test(o.name)) m.opacity = .92; } } });
  const bone = {}; root.traverse(o => { if (o.isBone) bone[o.name.replace(/[^A-Za-z]/g, '')] = o; });
  const rest = {}; for (const k in bone) rest[k] = bone[k].quaternion.clone();
  const mixer = new THREE.AnimationMixer(root), A = n => { const c = THREE.AnimationClip.findByName(gltf.animations, n); return c ? mixer.clipAction(c) : null; }, listen = A('Listen'), wave = A('Wave');
  if (listen) listen.play();
  const q = new THREE.Quaternion(), ax = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) };
  const turn = (b, axis, a) => { const B = bone[b]; if (!B) return; q.setFromAxisAngle(ax[axis], a); B.quaternion.multiply(q); };
  cam.position.set(0, .85, 6.2); cam.lookAt(0, .82, 0);
  let last = performance.now(), mode = 'idle';
  return { canvas, bones: Object.keys(bone), turn, rest,
    render({ w = 96, h = 128, dpr = 1, pose = 'idle', ph = 0, face = 1, yaw = .55, t = 0, lift = 0 }) {
      const W = Math.round(w * dpr), H = Math.round(h * dpr); if (canvas.width !== W || canvas.height !== H) { renderer.setSize(W, H, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
      const now = performance.now(), dt = Math.min(.1, (now - last) / 1000); last = now;
      if (pose === 'wave' && wave) { if (mode !== 'wave') { listen && listen.stop(); wave.reset().play(); } } else if (mode === 'wave' || !listen.isRunning()) { wave && wave.stop(); listen && listen.play(); }
      mode = pose === 'wave' ? 'wave' : 'other'; mixer.update(dt);
      if (pose !== 'idle' && pose !== 'wave') for (const k of Object.keys(rest)) if (bone[k]) bone[k].quaternion.copy(rest[k]); if (false) for (const k of ['ThighL', 'ThighR', 'ShinL', 'ShinR', 'UpperArmL', 'UpperArmR', 'ForearmL', 'ForearmR', 'Spine', 'Hips']) if (bone[k]) bone[k].quaternion.copy(rest[k]);
      const s = Math.sin(ph), c = Math.cos(ph);
      if (pose === 'test') { const [b, axis, a] = ph; turn(b, axis, a); }
      const fwd = (b, a) => turn(b, 'x', -a), knee = (b, a) => turn(b, 'x', a), elbow = (b, a) => turn(b, 'x', -a), up = (a) => { turn('UpperArmL', 'z', -a); turn('UpperArmR', 'z', a); };   /* calibrated from side renders: legs and arms swing forward on -x, knees bend on +x, arms lift sideways on z */
      if (pose === 'run') { fwd('ThighL', s * .8); fwd('ThighR', -s * .8); knee('ShinL', Math.max(0, -s) * 1.2 + .2); knee('ShinR', Math.max(0, s) * 1.2 + .2); fwd('UpperArmL', -s * .7); fwd('UpperArmR', s * .7); elbow('ForearmL', .9); elbow('ForearmR', .9); }
      if (pose === 'jump') { fwd('ThighL', .9); fwd('ThighR', .4); knee('ShinL', 1.4); knee('ShinR', 1.0); up(2.5); elbow('ForearmL', .3); elbow('ForearmR', .3); }
      if (pose === 'punch') { const k = Math.min(1, ph); fwd('UpperArmR', 1.5 * k); elbow('ForearmR', .15); fwd('UpperArmL', .5); elbow('ForearmL', 1.6); fwd('ThighL', .35); knee('ShinL', .3); }
      if (pose === 'carry') { fwd('UpperArmL', 1.1); fwd('UpperArmR', 1.1); elbow('ForearmL', .8); elbow('ForearmR', .8); fwd('ThighL', s * .55); fwd('ThighR', -s * .55); knee('ShinL', Math.max(0, -s) * .8 + .1); knee('ShinR', Math.max(0, s) * .8 + .1); }
      if (pose === 'fall') { up(2.0); fwd('ThighL', .7); fwd('ThighR', 1.0); knee('ShinL', .4); knee('ShinR', .9); }
      if (pose === 'cheer') { up(2.7 + .2 * s); elbow('ForearmL', .2); elbow('ForearmR', .2); }
      rig.rotation.y = face * yaw; rig.position.y = lift; renderer.render(scene, cam); return canvas; },
    dispose() { renderer.dispose(); } };
}

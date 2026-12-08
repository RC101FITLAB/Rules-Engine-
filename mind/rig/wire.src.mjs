/* Rules Engine v3.88, her wireframe wake-up. Astra's rigged Elena (mind/rig/WICk_Elena.glb) drawn as her real mesh in lines of
   light: skinned, so it moves with her Listen clip and turns slowly toward you; clipped from the emitter up to the height the
   projection has reached. The page composites it in strips with the same dropouts and flicker as the rest of her light. */
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
export async function makeWire(url) {
  const canvas = document.createElement('canvas'), renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, premultipliedAlpha: false });
  renderer.setClearColor(0x000000, 0); renderer.localClippingEnabled = true;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(20, 720 / 1280, .05, 20), gltf = await new GLTFLoader().loadAsync(url), root = gltf.scene;
  const clip = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0), M = (c, o) => new THREE.MeshBasicMaterial({ color: c, wireframe: true, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, clippingPlanes: [clip] });
  const body = M(0x9fe6ff, .28), face = M(0xc8f4ff, .7), hair = M(0x6f8cff, .06), small = M(0xc8f4ff, .14);   // her face mesh brightest (468 points, the same kind phones track faces with); her hair, 25,000 points, only a haze
  let skinned = 0; root.traverse(o => { if (o.isMesh) { o.material = /bob|locks/i.test(o.name) ? hair : /^(eye|ear)\./i.test(o.name) || o.name === 'Neck' ? small : /face|forehead/i.test(o.name) ? face : body;   /* her eyes and ears are tiny dense meshes: kept faint so they do not glare */ o.frustumCulled = false; if (o.isSkinnedMesh) skinned++; } }); scene.add(root);
  const mixer = new THREE.AnimationMixer(root), listen = THREE.AnimationClip.findByName(gltf.animations, 'Listen'); if (listen) mixer.clipAction(listen).play();
  const top = 1.68, bot = 1.238, mid = (top + bot) / 2 + .011;   // framed like Astra's portrait: measured on Elena_Idle_Breath, eyes at 36 % of its height (1.52 m on the rig), mouth at 53 % (1.445 m)
  cam.position.set(0, mid, .08 + (top - bot) / 2 / Math.tan(10 * Math.PI / 180)); cam.lookAt(0, mid, 0);
  let last = performance.now();
  return { canvas, skinned, render({ w, h, dpr = 1, reveal = 1, t = 0, mirror = false }) {
      const W = Math.max(2, Math.round(w * dpr)), H = Math.max(2, Math.round(h * dpr)); if (canvas.width !== W || canvas.height !== H) renderer.setSize(W, H, false);
      const now = performance.now(); mixer.update(Math.min(.1, (now - last) / 1000)); last = now;
      root.rotation.y = Math.sin(t * .35) * .22; root.scale.x = mirror ? -1 : 1;   // turning slowly, as if toward you
      clip.constant = bot - .05 + (top + .06 - bot) * Math.max(0, Math.min(1, reveal));   // drawn from the emitter up
      const fl = 1 + .12 * Math.sin(t * 13) * Math.sin(t * 3.1); body.opacity = .26 * fl; face.opacity = .7 * fl; renderer.render(scene, cam); return canvas; },
    dispose() { renderer.dispose(); } };
}

/**
 * Accepts the object returned by Three.js GLTFLoader, before cloning the scene.
 * Names follow the GLB, including the dots in bone and expression names.
 */
export function bindWICk(gltf) {
  const bones = new Map();
  const channels = new Map();
  gltf.scene.traverse(object => {
    if (object.isBone) {
      const index = gltf.parser.associations.get(object)?.nodes;
      const name = gltf.parser.json.nodes[index]?.name ?? object.userData.name ?? object.name;
      bones.set(name, object);
    }
    for (const [name, index] of Object.entries(object.morphTargetDictionary ?? {})) {
      if (!channels.has(name)) channels.set(name, []);
      channels.get(name).push([object, index]);
    }
  });
  function setFace(name, weight) {
    const entries = channels.get(name);
    if (!entries) throw new RangeError('Unknown WICk face channel ' + name);
    if (!Number.isFinite(weight)) throw new TypeError('Expected a finite face weight');
    const clamped = Math.max(0, Math.min(1, weight));
    for (const [mesh, index] of entries) mesh.morphTargetInfluences[index] = clamped;
  }
  function bone(name) {
    const result = bones.get(name);
    if (!result) throw new RangeError('Unknown WICk bone ' + name);
    return result;
  }
  function clearFace() {
    for (const name of channels.keys()) setFace(name, 0);
  }
  return { bone, setFace, clearFace, faceChannels: [...channels.keys()], boneNames: [...bones.keys()] };
}

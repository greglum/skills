import { createRng } from './stage.mjs';

export function buildProceduralRoomEnv(THREE, renderer) {
  const pmremGenerator = new THREE.PMREMGenerator(renderer);
  pmremGenerator.compileEquirectangularShader();
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0x0b1020);

  const disposableGeoms = [];
  const disposableMats = [];
  const panels = [
    { pos: [6, 5, 4], scale: [6, 4, 0.2], color: 0xfff3e0 },
    { pos: [-6, 2, -3], scale: [5, 3.5, 0.2], color: 0x7dd3fc },
    { pos: [0, 7, -2], scale: [8, 0.2, 6], color: 0xc4b5fd },
  ];

  for (const cfg of panels) {
    const geom = new THREE.BoxGeometry(cfg.scale[0], cfg.scale[1], cfg.scale[2]);
    const mat = new THREE.MeshBasicMaterial({ color: cfg.color });
    const mesh = new THREE.Mesh(geom, mat);
    mesh.position.set(cfg.pos[0], cfg.pos[1], cfg.pos[2]);
    mesh.lookAt(0, 0, 0);
    envScene.add(mesh);
    disposableGeoms.push(geom);
    disposableMats.push(mat);
  }

  const envRT = pmremGenerator.fromScene(envScene, 0.04);
  for (const geom of disposableGeoms) geom.dispose();
  for (const mat of disposableMats) mat.dispose();
  pmremGenerator.dispose();
  return envRT;
}

export function createLinearNoiseTexture(THREE, seed = 42, size = 64) {
  const rng = createRng(seed);
  const data = new Uint8Array(size * size * 4);
  for (let i = 0; i < size * size; i++) {
    const n = Math.floor(96 + rng() * 144);
    const offset = i * 4;
    data[offset] = n;
    data[offset + 1] = n;
    data[offset + 2] = n;
    data[offset + 3] = 255;
  }
  const tex = new THREE.DataTexture(data, size, size, THREE.RGBAFormat);
  tex.colorSpace = THREE.NoColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.needsUpdate = true;
  return tex;
}

export function createCaptureBackdropMaterial(THREE) {
  return new THREE.ShaderMaterial({
    depthWrite: false,
    uniforms: {
      uTopColor: { value: new THREE.Color(0x0b1224) },
      uBottomColor: { value: new THREE.Color(0x060913) },
      uPhase: { value: 0 },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = vec4(position.xy, 0.0, 1.0);
      }
    `,
    fragmentShader: `
      varying vec2 vUv;
      uniform vec3 uTopColor;
      uniform vec3 uBottomColor;
      uniform float uPhase;
      void main() {
        float band = smoothstep(0.0, 1.0, vUv.y + 0.08 * sin(uPhase + vUv.x * 3.14159));
        gl_FragColor = vec4(mix(uBottomColor, uTopColor, band), 1.0);
      }
    `,
  });
}

export function projectToScreen(THREE, worldPosition, camera, width, height) {
  const ndc = worldPosition.clone().project(camera);
  return {
    x: (ndc.x * 0.5 + 0.5) * width,
    y: (-ndc.y * 0.5 + 0.5) * height,
    visible: ndc.z >= -1 && ndc.z <= 1 && Math.abs(ndc.x) <= 1 && Math.abs(ndc.y) <= 1,
  };
}

export async function createPhysicalWorld({
  threeModuleUrl,
  canvas,
  width,
  height,
  seed = 42,
  captureMode = false,
}) {
  if (!threeModuleUrl) {
    return {
      available: false,
      reason: 'no-three-module',
      dispose() {},
    };
  }
  const THREE = await import(threeModuleUrl);
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: true,
    preserveDrawingBuffer: Boolean(captureMode),
  });
  renderer.setSize(width, height, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, width / Math.max(1, height), 0.1, 100);
  camera.position.set(0, 1.8, 7.5);

  const envRT = buildProceduralRoomEnv(THREE, renderer);
  scene.environment = envRT.texture;

  const roughnessMap = createLinearNoiseTexture(THREE, seed, 64);
  const trackedDisposables = [envRT, roughnessMap];

  function createInstancedGrid(cols, rows, spacing = 1.15) {
    const geom = new THREE.BoxGeometry(0.65, 0.24, 0.65);
    const mat = new THREE.MeshStandardMaterial({
      color: 0x38bdf8,
      metalness: 0.35,
      roughness: 0.45,
      roughnessMap,
    });
    const count = cols * rows;
    const mesh = new THREE.InstancedMesh(geom, mat, count);
    const dummy = new THREE.Object3D();
    let idx = 0;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        dummy.position.set((c - (cols - 1) / 2) * spacing, 0, (r - (rows - 1) / 2) * spacing);
        dummy.updateMatrix();
        mesh.setMatrixAt(idx++, dummy.matrix);
      }
    }
    mesh.instanceMatrix.needsUpdate = true;
    scene.add(mesh);
    trackedDisposables.push(geom, mat);
    return mesh;
  }

  function dispose() {
    for (const resource of trackedDisposables) {
      if (resource && typeof resource.dispose === 'function') {
        resource.dispose();
      }
    }
    renderer.dispose();
  }

  return {
    available: true,
    THREE,
    renderer,
    scene,
    camera,
    createInstancedGrid,
    projectToScreen: (vec3, cam = camera) => projectToScreen(THREE, vec3, cam, width, height),
    dispose,
  };
}

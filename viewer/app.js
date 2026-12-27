import * as THREE from "./vendor/three.module.min.js";

const REPO_BASE = "https://github.com/Colorado-Startups/photon-computer/blob/main/02_challenges/";

const PALETTE = {
  navy: 0x001970,
  navyMid: 0x243b8c,
  iceCrystal: 0xcbe0ff,
  ground: 0xf6f7fb,
  alpenglow: 0xff5a36,
  violet: 0x7b5cff,
  gold: 0xf2b233,
  gridLine: 0xd0d9ec,
};

const FORM_META = {
  personal: {
    label: "Personal Computer · 1 to 2 Cores · sub-15 W goal",
    clock: "Clock 3 Horizon Concept",
    camRadius: 5.4,
    camElev: 0.42,
    camAzim: 0.72,
  },
  workstation: {
    label: "Workstation · 8 to 16 Crystal Blades · 75 to 180 W goal",
    clock: "Clock 2/3 Trajectory",
    camRadius: 7.4,
    camElev: 0.36,
    camAzim: 0.78,
  },
  stack: {
    label: "Stack · Interlocking Vertical Optical Tower · Zero Patch Cables",
    clock: "Clock 3 Horizon Concept",
    camRadius: 8.2,
    camElev: 0.32,
    camAzim: 0.85,
  },
  rack: {
    label: "Rack · 2U Zero-Water Optical Sleds · 128+ Cores goal",
    clock: "Clock 2 CPO -> Clock 3 Rack",
    camRadius: 9.2,
    camElev: 0.34,
    camAzim: 0.68,
  },
};

const SUBSYSTEMS = [
  {
    id: "comb",
    name: "Comb Laser & Clock",
    tag: "CH-03",
    colorHex: "#FF5A36",
    clock: "Clock 1 (lab) -> Clock 3 (cartridge)",
    body: "Chip-scale Si3N4 and Ta2O5 frequency combs inspired by NIST Boulder and JILA generate dozens of parallel coherent wavelengths on one waveguide.",
    goal: "64+ stable WDM lines",
    file: "CH-03_chip_scale_comb_source.md",
  },
  {
    id: "die",
    name: "Photonic Compute Die",
    tag: "CH-02 / CH-08",
    colorHex: "#7B5CFF",
    clock: "Clock 2 (pilots) -> Clock 3 (3D lattices)",
    body: "Crystal-framed TFLN and SiN interferometer blades perform massively parallel matrix math in light with minimal resistive heat.",
    goal: "3D diffractive slabs",
    file: "CH-08_volumetric_3d_optics.md",
  },
  {
    id: "memory",
    name: "Optical Memory & Bridge",
    tag: "CH-01",
    colorHex: "#F2B233",
    clock: "Clock 2 (HBM) -> Clock 3 (optical RAM)",
    body: "Electronic HBM handles memory today while 2026 TFLN all-optical memristor research points toward non-volatile light-written storage.",
    goal: ">= 4 bits/cell, 0 static W",
    file: "CH-01_optical_ram.md",
  },
  {
    id: "bus",
    name: "Blind-Mate Optical Bus",
    tag: "CH-04",
    colorHex: "#001970",
    clock: "Clock 2 (CPO chassis) -> Clock 3 (Stack)",
    body: "Dust-tolerant expanded-beam connectors click blades into chassis and pass vertical optical light lanes straight between interlocking Stack blocks.",
    goal: ">= 16 lanes, 1,000+ mates",
    file: "CH-04_blind_mate_optical_bus.md",
  },
  {
    id: "reliability",
    name: "Reliability & Error Control",
    tag: "CH-05 / CH-06",
    colorHex: "#5636D6",
    clock: "Clock 2/3 Reliability Layer",
    body: "Bit-sliced digital-analog hybrid precision, spatial-wavelength error correction, and passive anodized fins keep results repeatable without cooling water.",
    goal: "FP16-eq repeatable accuracy",
    file: "CH-05_reliability_and_precision.md",
  },
];

const canvas = document.getElementById("scene-canvas");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(PALETTE.ground);

const camera = new THREE.PerspectiveCamera(38, 16 / 9, 0.1, 100);

// Bright sunlit Colorado lighting (zero pure black shadows).
scene.add(new THREE.HemisphereLight(0xffffff, 0xcad6f0, 1.35));
const keyLight = new THREE.DirectionalLight(0xffffff, 1.45);
keyLight.position.set(8, 12, 9);
scene.add(keyLight);
const rimLight = new THREE.DirectionalLight(0xc2d5ff, 0.85);
rimLight.position.set(-7, 6, -8);
scene.add(rimLight);

const grid = new THREE.GridHelper(16, 16, 0xb8c6e2, PALETTE.gridLine);
grid.position.y = -1.65;
scene.add(grid);

const rootGroup = new THREE.Group();
scene.add(rootGroup);

const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();

let currentForm = "personal";
let selectedSubsystem = "die";
let explodeFactor = 0.18;
let pulsesOn = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let animatedPulses = [];
let explodableParts = [];
let interactiveMeshes = [];

// Zero-dependency orbit state.
const orbit = {
  radius: FORM_META.personal.camRadius,
  azim: FORM_META.personal.camAzim,
  elev: FORM_META.personal.camElev,
  dragging: false,
  lastX: 0,
  lastY: 0,
  moved: false,
};

function updateCamera() {
  const x = orbit.radius * Math.cos(orbit.elev) * Math.sin(orbit.azim);
  const y = orbit.radius * Math.sin(orbit.elev);
  const z = orbit.radius * Math.cos(orbit.elev) * Math.cos(orbit.azim);
  camera.position.set(x, y, z);
  camera.lookAt(0, 0.05, 0);
}

function resizeRenderer() {
  const rect = canvas.parentElement.getBoundingClientRect();
  const w = Math.max(300, Math.floor(rect.width));
  const h = Math.max(380, Math.floor(rect.height));
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}

function clearGroup(group) {
  while (group.children.length > 0) {
    const child = group.children[group.children.length - 1];
    group.remove(child);
    if (child.geometry) child.geometry.dispose();
    if (child.material) {
      if (Array.isArray(child.material)) child.material.forEach((m) => m.dispose());
      else child.material.dispose();
    }
  }
  animatedPulses = [];
  explodableParts = [];
  interactiveMeshes = [];
}

function tagPart(mesh, subsystemId, explodeVec, highlightEmissive = null) {
  mesh.userData.subsystemId = subsystemId;
  mesh.userData.basePos = mesh.position.clone();
  mesh.userData.explodeVec = explodeVec.clone();
  if (mesh.material && "emissive" in mesh.material) {
    mesh.userData.baseEmissiveHex = mesh.material.emissive.getHex();
    mesh.userData.baseEmissiveIntensity = mesh.material.emissiveIntensity;
    mesh.userData.highlightEmissiveHex =
      highlightEmissive !== null ? highlightEmissive : mesh.material.emissive.getHex() || 0x3b52b5;
  }
  explodableParts.push(mesh);
  interactiveMeshes.push(mesh);
  return mesh;
}

function makeNavyMat() {
  return new THREE.MeshStandardMaterial({
    color: PALETTE.navy,
    metalness: 0.65,
    roughness: 0.3,
  });
}

function makeFinMat() {
  return new THREE.MeshStandardMaterial({
    color: PALETTE.navyMid,
    metalness: 0.55,
    roughness: 0.36,
  });
}

function makeCrystalMat(emissiveHex, strength = 0.45) {
  return new THREE.MeshPhysicalMaterial({
    color: PALETTE.iceCrystal,
    emissive: emissiveHex,
    emissiveIntensity: strength,
    roughness: 0.14,
    metalness: 0.05,
    transparent: true,
    opacity: 0.86,
    clearcoat: 1.0,
  });
}

function addPulse(start, end, colorHex, speed, phase) {
  const geo = new THREE.SphereGeometry(0.058, 12, 12);
  const mat = new THREE.MeshBasicMaterial({ color: colorHex });
  const sphere = new THREE.Mesh(geo, mat);
  rootGroup.add(sphere);
  animatedPulses.push({ mesh: sphere, start, end, speed, phase });
}

function addPhotonBlade(x, y, z, w, d, h, explodeVec, accentHex) {
  const blade = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), makeCrystalMat(accentHex, 0.38));
  blade.position.set(x, y, z);
  rootGroup.add(tagPart(blade, "die", explodeVec));

  const mem = new THREE.Mesh(
    new THREE.BoxGeometry(w * 0.24, h * 1.12, d * 0.42),
    new THREE.MeshStandardMaterial({
      color: PALETTE.gold,
      emissive: PALETTE.gold,
      emissiveIntensity: 0.28,
      metalness: 0.4,
      roughness: 0.26,
    })
  );
  mem.position.set(x + w * 0.26, y, z - d * 0.14);
  rootGroup.add(tagPart(mem, "memory", explodeVec.clone().add(new THREE.Vector3(0.25, 0.18, 0))));
}

function buildPersonal() {
  const base = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.16, 2.1), makeNavyMat());
  base.position.set(0, -0.95, 0);
  rootGroup.add(tagPart(base, "reliability", new THREE.Vector3(0, -0.8, 0)));

  const top = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.14, 2.1), makeNavyMat());
  top.position.set(0, 0.95, 0);
  rootGroup.add(tagPart(top, "reliability", new THREE.Vector3(0, 1.05, 0)));

  const back = new THREE.Mesh(new THREE.BoxGeometry(2.1, 1.9, 0.16), makeNavyMat());
  back.position.set(0, 0, -0.98);
  rootGroup.add(tagPart(back, "bus", new THREE.Vector3(0, 0, -1.1)));

  // Passive anodized side cooling fins (zero-water silent cooling).
  for (let i = -3; i <= 3; i++) {
    const finL = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.55, 0.22), makeFinMat());
    finL.position.set(-1.05, 0, i * 0.26);
    rootGroup.add(tagPart(finL, "reliability", new THREE.Vector3(-1.0, 0, 0)));

    const finR = new THREE.Mesh(new THREE.BoxGeometry(0.08, 1.55, 0.22), makeFinMat());
    finR.position.set(1.05, 0, i * 0.26);
    rootGroup.add(tagPart(finR, "reliability", new THREE.Vector3(1.0, 0, 0)));
  }

  // Two modular Photon Core blades + NIST/JILA-inspired comb ring.
  addPhotonBlade(0, -0.25, 0.08, 1.55, 1.2, 0.14, new THREE.Vector3(0, 0.12, 0.65), PALETTE.violet);
  addPhotonBlade(0, 0.25, 0.08, 1.55, 1.2, 0.14, new THREE.Vector3(0, 0.45, 0.85), PALETTE.alpenglow);

  const combRing = new THREE.Mesh(
    new THREE.TorusGeometry(0.36, 0.06, 16, 48),
    new THREE.MeshStandardMaterial({ color: PALETTE.alpenglow, emissive: PALETTE.alpenglow, emissiveIntensity: 0.65 })
  );
  combRing.rotation.x = Math.PI / 2;
  combRing.position.set(-0.42, 0.62, 0.15);
  rootGroup.add(tagPart(combRing, "comb", new THREE.Vector3(-0.75, 0.8, 0.5)));

  addPulse(new THREE.Vector3(-0.75, 0.25, 0.1), new THREE.Vector3(0.75, 0.25, -0.9), PALETTE.alpenglow, 0.55, 0.0);
  addPulse(new THREE.Vector3(-0.75, -0.25, 0.1), new THREE.Vector3(0.75, -0.25, -0.9), PALETTE.violet, 0.68, 0.4);
}

function buildWorkstation() {
  const base = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.18, 3.3), makeNavyMat());
  base.position.set(0, -1.42, 0);
  rootGroup.add(tagPart(base, "reliability", new THREE.Vector3(0, -0.9, 0)));

  const top = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.16, 3.3), makeNavyMat());
  top.position.set(0, 1.48, 0);
  rootGroup.add(tagPart(top, "reliability", new THREE.Vector3(0, 1.1, 0)));

  const backplane = new THREE.Mesh(new THREE.BoxGeometry(2.3, 2.9, 0.2), makeNavyMat());
  backplane.position.set(0, 0.03, -1.55);
  rootGroup.add(tagPart(backplane, "bus", new THREE.Vector3(0, 0, -1.2)));

  for (let i = 0; i < 8; i++) {
    const x = -0.82 + i * 0.235;
    const accent = i % 2 === 0 ? PALETTE.violet : PALETTE.alpenglow;
    const blade = new THREE.Mesh(new THREE.BoxGeometry(0.11, 2.2, 2.25), makeCrystalMat(accent, 0.4));
    blade.position.set(x, 0.02, 0.05);
    rootGroup.add(tagPart(blade, "die", new THREE.Vector3((i - 3.5) * 0.18, 0.2, 0.75)));

    addPulse(
      new THREE.Vector3(x, -0.85, 1.0),
      new THREE.Vector3(x, 0.85, -1.45),
      accent,
      0.5 + (i % 3) * 0.12,
      i * 0.11
    );
  }

  const combBar = new THREE.Mesh(
    new THREE.BoxGeometry(2.0, 0.22, 0.35),
    new THREE.MeshStandardMaterial({ color: PALETTE.alpenglow, emissive: PALETTE.alpenglow, emissiveIntensity: 0.55 })
  );
  combBar.position.set(0, -1.12, -1.25);
  rootGroup.add(tagPart(combBar, "comb", new THREE.Vector3(0, -0.65, -0.95)));

  const memRail = new THREE.Mesh(
    new THREE.BoxGeometry(1.9, 0.28, 0.38),
    new THREE.MeshStandardMaterial({ color: PALETTE.gold, emissive: PALETTE.gold, emissiveIntensity: 0.32 })
  );
  memRail.position.set(0, 1.15, 0.95);
  rootGroup.add(tagPart(memRail, "memory", new THREE.Vector3(0, 0.7, 1.0)));
}

function buildStack() {
  const tiers = 3;
  for (let t = 0; t < tiers; t++) {
    const yBase = -1.05 + t * 1.08;
    const tierShift = new THREE.Vector3(0, (t - 1) * 0.85, 0);

    const frame = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.18, 2.6), makeNavyMat());
    frame.position.set(0, yBase, 0);
    rootGroup.add(tagPart(frame, "reliability", tierShift));

    addPhotonBlade(0, yBase + 0.35, 0, 2.05, 1.85, 0.16, tierShift.clone().add(new THREE.Vector3(0, 0.18, 0.35)), t % 2 === 0 ? PALETTE.violet : PALETTE.alpenglow);

    // Corner blind-mate vertical optical alignment pins & glowing vertical light risers.
    for (const sx of [-1.05, 1.05]) {
      for (const sz of [-1.05, 1.05]) {
        const riser = new THREE.Mesh(
          new THREE.CylinderGeometry(0.08, 0.08, 0.98, 20),
          new THREE.MeshStandardMaterial({
            color: PALETTE.alpenglow,
            emissive: PALETTE.violet,
            emissiveIntensity: 0.45,
          })
        );
        riser.position.set(sx, yBase + 0.5, sz);
        rootGroup.add(tagPart(riser, "bus", tierShift.clone().add(new THREE.Vector3(sx * 0.25, 0.1, sz * 0.25))));
      }
    }
  }

  const combCap = new THREE.Mesh(
    new THREE.CylinderGeometry(0.45, 0.45, 0.18, 32),
    new THREE.MeshStandardMaterial({ color: PALETTE.alpenglow, emissive: PALETTE.alpenglow, emissiveIntensity: 0.65 })
  );
  combCap.position.set(0, 2.0, 0);
  rootGroup.add(tagPart(combCap, "comb", new THREE.Vector3(0, 1.25, 0)));

  addPulse(new THREE.Vector3(-1.05, -1.0, -1.05), new THREE.Vector3(-1.05, 2.0, -1.05), PALETTE.gold, 0.45, 0.0);
  addPulse(new THREE.Vector3(1.05, -1.0, 1.05), new THREE.Vector3(1.05, 2.0, 1.05), PALETTE.violet, 0.52, 0.3);
  addPulse(new THREE.Vector3(-1.05, 2.0, 1.05), new THREE.Vector3(-1.05, -1.0, 1.05), PALETTE.alpenglow, 0.48, 0.6);
}

function buildRack() {
  // 19-inch optical rack rails.
  for (const sx of [-2.25, 2.25]) {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.18, 3.6, 2.6), makeNavyMat());
    rail.position.set(sx, 0.15, 0);
    rootGroup.add(tagPart(rail, "reliability", new THREE.Vector3(sx * 0.28, 0, 0)));
  }

  const manifold = new THREE.Mesh(new THREE.BoxGeometry(4.4, 3.5, 0.2), makeNavyMat());
  manifold.position.set(0, 0.15, -1.35);
  rootGroup.add(tagPart(manifold, "bus", new THREE.Vector3(0, 0, -1.25)));

  // Four 2U zero-water optical sleds.
  for (let s = 0; s < 4; s++) {
    const y = -1.1 + s * 0.85;
    const sledShift = new THREE.Vector3(0, (s - 1.5) * 0.35, s * 0.22);

    const tray = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.12, 2.25), makeFinMat());
    tray.position.set(0, y, 0.05);
    rootGroup.add(tagPart(tray, "reliability", sledShift));

    for (let c = 0; c < 4; c++) {
      const x = -1.45 + c * 0.96;
      addPhotonBlade(x, y + 0.26, 0.15, 0.78, 1.75, 0.18, sledShift.clone().add(new THREE.Vector3(0, 0.18, 0.45)), (s + c) % 2 === 0 ? PALETTE.violet : PALETTE.alpenglow);
    }

    const comb = new THREE.Mesh(
      new THREE.BoxGeometry(0.16, 0.28, 1.8),
      new THREE.MeshStandardMaterial({ color: PALETTE.alpenglow, emissive: PALETTE.alpenglow, emissiveIntensity: 0.6 })
    );
    comb.position.set(-1.96, y + 0.24, 0.05);
    rootGroup.add(tagPart(comb, "comb", sledShift.clone().add(new THREE.Vector3(-0.6, 0.1, 0.2))));

    addPulse(new THREE.Vector3(-1.9, y + 0.26, 0.95), new THREE.Vector3(1.9, y + 0.26, -1.25), PALETTE.gold, 0.6 + s * 0.08, s * 0.22);
  }
}

function applyExplode() {
  for (const part of explodableParts) {
    part.position.copy(part.userData.basePos).addScaledVector(part.userData.explodeVec, explodeFactor);
  }
}

function applyHighlight() {
  for (const mesh of interactiveMeshes) {
    const isHit = mesh.userData.subsystemId === selectedSubsystem;
    if (mesh.material && "emissive" in mesh.material && "baseEmissiveHex" in mesh.userData) {
      if (isHit) {
        mesh.material.emissive.setHex(mesh.userData.highlightEmissiveHex);
        mesh.material.emissiveIntensity = Math.max(mesh.userData.baseEmissiveIntensity + 0.38, 0.58);
      } else {
        mesh.material.emissive.setHex(mesh.userData.baseEmissiveHex);
        mesh.material.emissiveIntensity = mesh.userData.baseEmissiveIntensity;
      }
    }
  }
  document.querySelectorAll(".sub-btn").forEach((btn) => {
    const selected = btn.dataset.id === selectedSubsystem;
    btn.classList.toggle("selected", selected);
    btn.setAttribute("aria-pressed", String(selected));
  });
}

function showSubsystemDetail(id) {
  selectedSubsystem = id;
  const sub = SUBSYSTEMS.find((s) => s.id === id) || SUBSYSTEMS[0];
  document.getElementById("detail-clock").textContent = sub.clock;
  document.getElementById("detail-title").textContent = sub.name;
  document.getElementById("detail-body").textContent = sub.body;
  document.getElementById("detail-goal").textContent = sub.goal;
  document.getElementById("detail-challenge").textContent = sub.tag;
  document.getElementById("detail-link").href = `${REPO_BASE}${sub.file}`;
  applyHighlight();
}

function buildForm(formKey) {
  currentForm = formKey;
  clearGroup(rootGroup);
  if (formKey === "personal") buildPersonal();
  else if (formKey === "workstation") buildWorkstation();
  else if (formKey === "stack") buildStack();
  else buildRack();

  const meta = FORM_META[formKey];
  document.getElementById("form-badge").textContent = meta.label;
  document.getElementById("clock-badge").textContent = meta.clock;
  rootGroup.rotation.y = 0;
  orbit.radius = meta.camRadius;
  orbit.elev = meta.camElev;
  orbit.azim = meta.camAzim;
  updateCamera();
  applyExplode();
  applyHighlight();

  document.querySelectorAll(".tab").forEach((tab) => {
    const active = tab.dataset.form === formKey;
    tab.classList.toggle("active", active);
    tab.setAttribute("aria-selected", String(active));
  });
}

function populateSidebar() {
  const list = document.getElementById("subsystem-list");
  list.replaceChildren();
  for (const sub of SUBSYSTEMS) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "sub-btn";
    btn.dataset.id = sub.id;
    btn.setAttribute("aria-pressed", String(sub.id === selectedSubsystem));

    const left = document.createElement("span");
    left.className = "sub-label";

    const dot = document.createElement("span");
    dot.className = "dot";
    dot.style.backgroundColor = sub.colorHex;
    left.appendChild(dot);
    left.appendChild(document.createTextNode(sub.name));

    const tag = document.createElement("span");
    tag.className = "tag";
    tag.textContent = sub.tag;

    btn.appendChild(left);
    btn.appendChild(tag);
    btn.addEventListener("click", () => showSubsystemDetail(sub.id));
    list.appendChild(btn);
  }
}

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => buildForm(tab.dataset.form));
});

const explodeRange = document.getElementById("explode-range");
const explodeValue = document.getElementById("explode-value");
explodeRange.addEventListener("input", () => {
  explodeFactor = Number(explodeRange.value) / 100;
  explodeValue.textContent = `${explodeRange.value}%`;
  applyExplode();
});

const togglePulsesBtn = document.getElementById("toggle-pulses");
function syncPulseBtn() {
  togglePulsesBtn.setAttribute("aria-pressed", String(pulsesOn));
  togglePulsesBtn.textContent = pulsesOn ? "Pulses: On" : "Pulses: Off";
}
togglePulsesBtn.addEventListener("click", () => {
  pulsesOn = !pulsesOn;
  syncPulseBtn();
});
syncPulseBtn();

const reducedMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
reducedMotionQuery.addEventListener("change", (ev) => {
  if (ev.matches) {
    pulsesOn = false;
    syncPulseBtn();
  }
});

document.getElementById("reset-camera").addEventListener("click", () => {
  const meta = FORM_META[currentForm];
  rootGroup.rotation.y = 0;
  orbit.radius = meta.camRadius;
  orbit.elev = meta.camElev;
  orbit.azim = meta.camAzim;
  updateCamera();
});

canvas.addEventListener("pointerdown", (e) => {
  orbit.dragging = true;
  orbit.moved = false;
  orbit.lastX = e.clientX;
  orbit.lastY = e.clientY;
  canvas.setPointerCapture(e.pointerId);
});

canvas.addEventListener("pointermove", (e) => {
  if (!orbit.dragging) return;
  const dx = e.clientX - orbit.lastX;
  const dy = e.clientY - orbit.lastY;
  if (Math.abs(dx) + Math.abs(dy) > 2) orbit.moved = true;
  orbit.azim -= dx * 0.008;
  orbit.elev = Math.max(-0.25, Math.min(1.25, orbit.elev + dy * 0.007));
  orbit.lastX = e.clientX;
  orbit.lastY = e.clientY;
  updateCamera();
});

canvas.addEventListener("pointercancel", () => {
  orbit.dragging = false;
});

canvas.addEventListener("pointerup", (e) => {
  orbit.dragging = false;
  if (!orbit.moved) {
    const rect = canvas.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return;
    pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    const hits = raycaster.intersectObjects(interactiveMeshes, false);
    if (hits.length > 0 && hits[0].object.userData.subsystemId) {
      showSubsystemDetail(hits[0].object.userData.subsystemId);
    }
  }
});

canvas.addEventListener(
  "wheel",
  (e) => {
    e.preventDefault();
    orbit.radius = Math.max(3.2, Math.min(14.5, orbit.radius + e.deltaY * 0.004));
    updateCamera();
  },
  { passive: false }
);

window.addEventListener("resize", resizeRenderer);

populateSidebar();
resizeRenderer();
buildForm("personal");
showSubsystemDetail("die");

let lastTime = performance.now();
function animate(now) {
  requestAnimationFrame(animate);
  const dt = Math.max(0, Math.min(0.05, (now - lastTime) / 1000));
  lastTime = now;

  if (pulsesOn) {
    const tSec = now * 0.001;
    for (const p of animatedPulses) {
      p.mesh.visible = true;
      const u = (tSec * p.speed + p.phase) % 1.0;
      p.mesh.position.lerpVectors(p.start, p.end, u);
    }
    rootGroup.rotation.y += dt * 0.08;
  } else {
    for (const p of animatedPulses) {
      p.mesh.visible = false;
    }
  }
  renderer.render(scene, camera);
}
requestAnimationFrame(animate);

// AlgoLang home page: one Three.js world that the scroll story flies through.
// Six stations, one per chapter: the agent flow (overview + governance), the compiler, the hash-chained audit log,
// the AlgoPulse™ event stream, the verified quantum optimiser, and the connected systems.
// All geometry is procedural; all words live in the DOM. Built into site/ by tools/build_site.py.
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const canvas = document.getElementById("webgl");
const labelLayer = document.getElementById("labels");
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const small = innerWidth < 768 || (navigator.hardwareConcurrency || 8) <= 4;

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: !small, alpha: true, powerPreference: "high-performance" });
  if (!renderer.getContext()) throw new Error("no context");
} catch (e) {
  document.documentElement.classList.add("no-webgl");
  throw e;
}
document.documentElement.classList.add("webgl");
renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 2));
renderer.setSize(innerWidth, innerHeight, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const NAVY = 0x0e2140, DEEP = 0x08152b, GOLD = 0xc9a227, GOLD2 = 0xe2c25a, ICE = 0x8ec3ff, PAPER = 0xf4f1e8;
const AMBER = 0xf0a040, RED = 0xe0453a, GREEN = 0x7fd49b;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(DEEP, 0.022);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(renderer), 0.04).texture;

const camera = new THREE.PerspectiveCamera(42, innerWidth / innerHeight, 0.1, 200);
camera.position.set(0, 1.5, 16);

scene.add(new THREE.AmbientLight(0x9fb4d8, 0.35));
const key = new THREE.DirectionalLight(0xffe2a0, 2.0); key.position.set(4, 6, 8); scene.add(key);
const rim = new THREE.PointLight(0x4f7cff, 40, 40); rim.position.set(-6, -3, -4); scene.add(rim);

// ───────────────────────────── shared materials and helpers ─────────────────────────────
const glowTex = (() => {
  const c = document.createElement("canvas"); c.width = c.height = 64;
  const g = c.getContext("2d"), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.25, "rgba(255,255,255,.55)"); r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
})();
function glow(color, size) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.setScalar(size); return s;
}
const matNavy = new THREE.MeshPhysicalMaterial({ color: 0x1c3a6e, metalness: 0.55, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.15 });
const matGold = new THREE.MeshPhysicalMaterial({ color: GOLD, metalness: 1, roughness: 0.22, clearcoat: 0.6 });
const matEdge = new THREE.LineBasicMaterial({ color: GOLD2, transparent: true, opacity: 0.75 });

const labels = [];   // { el, pos (Vector3, world), steps:Set }
function label(text, sub, pos, steps, cls = "") {
  const el = document.createElement("div");
  el.className = "lbl " + cls;
  el.innerHTML = `<b>${text}</b>${sub ? `<span>${sub}</span>` : ""}`;
  labelLayer.appendChild(el);
  labels.push({ el, pos, steps: new Set(steps) });
  return el;
}
const STATIONS = {};   // name → group

// ───────────────────────────── backdrop: star dust ─────────────────────────────
{
  const N = small ? 900 : 2200, pos = new Float32Array(N * 3), col = new Float32Array(N * 3);
  const a = new THREE.Color(PAPER), b = new THREE.Color(GOLD2);
  for (let i = 0; i < N; i++) {
    const r = 18 + Math.random() * 40, th = Math.random() * Math.PI * 2, ph = Math.acos(2 * Math.random() - 1);
    pos.set([r * Math.sin(ph) * Math.cos(th), r * Math.cos(ph) * 0.6, r * Math.sin(ph) * Math.sin(th)], i * 3);
    (Math.random() < 0.18 ? b : a).toArray(col, i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.BufferAttribute(col, 3));
  const dust = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.09, vertexColors: true, transparent: true, opacity: 0.7, depthWrite: false, map: glowTex, blending: THREE.AdditiveBlending }));
  dust.name = "dust"; scene.add(dust);
}

// ───────────────────────────── station 1: the agent flow (claims desk) ─────────────────────────────
// Mirrors the program on the page: Intake → par{PatternAnalyst, DocumentExaminer} → FraudPanel → confidence gate → emit | human.
const flowG = new THREE.Group(); scene.add(flowG); STATIONS.flow = flowG;
const AG = {
  event:   { p: [-5.4, 0, 0],      kind: "src",   name: "claim event" },
  intake:  { p: [-3.3, 0, 0.3],    kind: "agent", name: "Intake", sub: "role · claims intake clerk" },
  pattern: { p: [-0.9, 1.5, 0.8],  kind: "agent", name: "fraud.PatternAnalyst", sub: "domain pack · par" },
  docs:    { p: [-0.9, -1.5, -0.6],kind: "agent", name: "fraud.DocumentExaminer", sub: "domain pack · par" },
  panel:   { p: [1.6, 0, 0],       kind: "agent", name: "fraud.FraudPanel", sub: "committee" },
  gate:    { p: [3.5, 0, 0],       kind: "gate",  name: "confidence ≥ 0.80 ?", sub: "require human when …" },
  emit:    { p: [5.4, 1.2, 0.2],   kind: "out",   name: "emit", sub: "signed · audited" },
  human:   { p: [5.0, -1.7, 0.6],  kind: "human", name: "👤 review queue", sub: "a named person decides" },
};
for (const [id, a] of Object.entries(AG)) {
  a.v = new THREE.Vector3(...a.p);
  let mesh;
  if (a.kind === "agent") {
    const geo = new THREE.IcosahedronGeometry(0.55, 1);
    mesh = new THREE.Mesh(geo, matNavy.clone());
    mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(0.58, 1)), matEdge));
    mesh.add(glow(ICE, 2.2));
  } else if (a.kind === "gate") {
    mesh = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.09, 24, 96), matGold);
    const core = new THREE.Mesh(new THREE.OctahedronGeometry(0.28), matGold); mesh.add(core); a.core = core;
    mesh.add(glow(GOLD2, 2.6));
  } else if (a.kind === "human") {
    mesh = new THREE.Mesh(new THREE.SphereGeometry(0.42, 32, 16), new THREE.MeshPhysicalMaterial({ color: AMBER, metalness: 0.3, roughness: 0.35, clearcoat: 1 }));
    mesh.add(glow(AMBER, 2.2));
  } else if (a.kind === "out") {
    mesh = new THREE.Mesh(new THREE.OctahedronGeometry(0.45), matGold);
    mesh.add(glow(GOLD2, 2.4));
  } else {
    mesh = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.5), new THREE.MeshStandardMaterial({ color: PAPER, emissive: 0x334a70, roughness: 0.4 }));
    mesh.add(glow(PAPER, 1.6));
  }
  mesh.position.copy(a.v); mesh.userData.id = id; a.mesh = mesh; flowG.add(mesh);
  label(a.name, a.sub, a.v.clone().add(new THREE.Vector3(0, a.kind === "agent" ? 0.95 : a.kind === "gate" ? 2.0 : 0.85, 0)), [0, 2], a.kind === "human" ? "warn" : a.kind === "gate" || a.kind === "out" ? "gold" : "");
}
const EDGES = [["event", "intake"], ["intake", "pattern"], ["intake", "docs"], ["pattern", "panel"], ["docs", "panel"],
  ["panel", "gate"], ["gate", "emit"], ["gate", "human"]];
const curves = {};
for (const [a, b] of EDGES) {
  const A = AG[a].v, B = AG[b].v, mid = A.clone().lerp(B, 0.5); mid.z += 0.6; mid.y += (B.y - A.y) * 0.15;
  const c = new THREE.QuadraticBezierCurve3(A, mid, B); curves[a + ">" + b] = c;
  const tube = new THREE.Mesh(new THREE.TubeGeometry(c, 40, 0.025, 8, false),
    new THREE.MeshBasicMaterial({ color: b === "human" ? AMBER : GOLD, transparent: true, opacity: 0.45 }));
  flowG.add(tube);
}
// pulses: a claim travels the flow; every third run is low-confidence and goes to the human queue
const pulses = [];
function makePulse(color) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), new THREE.MeshBasicMaterial({ color }));
  m.add(glow(color, 0.9)); m.visible = false; flowG.add(m); return m;
}
let runNo = 0;
function launchRun(t0) {
  const low = runNo++ % 3 === 2;
  const legs = [["event>intake"], ["intake>pattern", "intake>docs"], ["pattern>panel", "docs>panel"], ["panel>gate"], [low ? "gate>human" : "gate>emit"]];
  legs.forEach((leg, i) => leg.forEach(k => {
    const color = i === 4 ? (low ? AMBER : GREEN) : i === 0 ? PAPER : ICE;
    let p = pulses.find(x => !x.alive && x.color === color);
    if (!p) { p = { mesh: makePulse(color), color }; pulses.push(p); }
    Object.assign(p, { alive: true, curve: curves[k], start: t0 + i * 0.75, dur: 0.75 });
  }));
  return low;
}

// ───────────────────────────── station 2: the compiler ─────────────────────────────
const compG = new THREE.Group(); compG.position.set(-24, 1, -4); scene.add(compG); STATIONS.compiler = compG;
const STAGES = [[".algo source", ""], ["Lark grammar", ""], ["AST", ""], ["Checker", "E100–E137"], ["Python", "governed runtime"]];
const rings = STAGES.map(([n, s], i) => {
  const checker = i === 3;
  const r = new THREE.Mesh(new THREE.TorusGeometry(checker ? 1.0 : 0.8, checker ? 0.08 : 0.05, 16, 80), checker ? matGold : matNavy.clone());
  r.position.set(-4.4 + i * 2.2, 0, 0); r.rotation.y = Math.PI / 2; compG.add(r);
  if (checker) r.add(glow(GOLD2, 3));
  label(n, s, new THREE.Vector3(-4.4 + i * 2.2, checker ? 1.45 : 1.25, 0).add(compG.position), [1], checker ? "gold" : "");
  return r;
});
const tokens = [];
for (let i = 0; i < (small ? 10 : 18); i++) {
  const bad = i % 5 === 3;
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.18, 0.18), new THREE.MeshBasicMaterial({ color: bad ? RED : ICE, transparent: true }));
  m.add(glow(bad ? RED : ICE, 0.8)); compG.add(m);
  tokens.push({ m, bad, off: i / (small ? 10 : 18), y: (Math.random() - 0.5) * 0.7, z: (Math.random() - 0.5) * 0.7 });
}
const rejectEl = label("E108", "forbidden attribute · never runs", new THREE.Vector3(1.0, -1.3, 0).add(compG.position), [1], "bad");

// ───────────────────────────── station 3: hash-chained audit log ─────────────────────────────
const chainG = new THREE.Group(); chainG.position.set(24, 0, -4); scene.add(chainG); STATIONS.chain = chainG;
const NB = 34, blockGeo = new THREE.BoxGeometry(0.55, 0.36, 0.36);
const blocks = new THREE.InstancedMesh(blockGeo, new THREE.MeshStandardMaterial({ metalness: 0.25, roughness: 0.35, emissive: 0x0a1830 }), NB);
const bPos = [], dummy = new THREE.Object3D(), tmpC = new THREE.Color(), goldC = new THREE.Color(GOLD2);
for (let i = 0; i < NB; i++) {
  const t = i / NB, a = t * Math.PI * 6, y = -3.4 + t * 6.8, r = 1.9;
  const p = new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r); bPos.push(p);
  dummy.position.copy(p); dummy.lookAt(0, y, 0); dummy.updateMatrix(); blocks.setMatrixAt(i, dummy.matrix);
  blocks.setColorAt(i, tmpC.set(0x2a4f8f));
}
chainG.add(blocks);
{
  const pts = []; for (let i = 0; i < NB - 1; i++) pts.push(bPos[i], bPos[i + 1]);
  chainG.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: GOLD2, transparent: true, opacity: 0.6 })));
  const spine = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 7.4, 8), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: 0.35 }));
  chainG.add(spine);
}
const scanner = glow(GOLD2, 1.6); chainG.add(scanner);
label("hash(prev) → record", "each line seals the one before", new THREE.Vector3(0, 4.1, 0).add(chainG.position), [3], "gold");
label("algo audit verify", "✓ chain intact", new THREE.Vector3(0, -4.2, 0).add(chainG.position), [3], "ok");

// ───────────────────────────── station 4: AlgoPulse™ stream ─────────────────────────────
const pulseG = new THREE.Group(); pulseG.position.set(-24, -1, 16); pulseG.rotation.x = 0.35; scene.add(pulseG); STATIONS.stream = pulseG;
const NE = small ? 260 : 600, ePos = new Float32Array(NE * 3), eSeed = new Float32Array(NE * 3);
for (let i = 0; i < NE; i++) eSeed.set([Math.random(), Math.random(), Math.random()], i * 3);
const evGeo = new THREE.BufferGeometry(); evGeo.setAttribute("position", new THREE.BufferAttribute(ePos, 3));
const events = new THREE.Points(evGeo, new THREE.PointsMaterial({ size: 0.16, color: ICE, map: glowTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
pulseG.add(events);
const busRing = new THREE.Mesh(new THREE.TorusGeometry(3, 0.03, 8, 160), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: 0.5 }));
busRing.rotation.x = Math.PI / 2; pulseG.add(busRing);
const streamCore = new THREE.Mesh(new THREE.IcosahedronGeometry(0.7, 0), matGold); streamCore.add(glow(GOLD2, 3.2)); pulseG.add(streamCore);
const outTopics = [[0, 2.4, 0, "orders.decisions", "ok"], [2.2, -1.6, 0, "orders.review", "warn"], [-2.2, -1.6, 0, "orders.dlq", "bad"]];
for (const [x, y, z, n, cls] of outTopics) {
  const m = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.05, 8, 40), cls === "ok" ? matGold : new THREE.MeshBasicMaterial({ color: cls === "warn" ? AMBER : RED }));
  m.position.set(x, y, z); pulseG.add(m);
  label(n, "", new THREE.Vector3(x, y + 0.6, z).add(pulseG.position), [4], cls);
}
label("stream order_flow", "orders.intent · max in flight 8", new THREE.Vector3(0, 1.1, 0).add(pulseG.position), [4], "gold");

// ───────────────────────────── station 5: quantum, verified ─────────────────────────────
const qG = new THREE.Group(); qG.position.set(24, 1.5, 16); scene.add(qG); STATIONS.quantum = qG;
qG.add(new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.SphereGeometry(2, 18, 12)), new THREE.LineBasicMaterial({ color: ICE, transparent: true, opacity: 0.18 })));
const orbits = [];
for (let i = 0; i < 3; i++) {
  const o = new THREE.Group(); o.rotation.set(i * 1.05, i * 0.6, i * 0.4);
  o.add(new THREE.Mesh(new THREE.TorusGeometry(2.0 + i * 0.12, 0.015, 6, 140), new THREE.MeshBasicMaterial({ color: GOLD, transparent: true, opacity: 0.55 })));
  const e = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 8), new THREE.MeshBasicMaterial({ color: GOLD2 })); e.add(glow(GOLD2, 0.9));
  o.add(e); o.userData.e = e; o.userData.r = 2.0 + i * 0.12; qG.add(o); orbits.push(o);
}
const bloch = new THREE.Group(); qG.add(bloch);
{
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.8, 10), matGold); shaft.position.y = 0.9;
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.32, 16), matGold); tip.position.y = 1.9;
  const tipGlow = glow(GOLD2, 0.9); tipGlow.position.y = 2;
  bloch.add(shaft, tip, tipGlow);
}
const verified = new THREE.Mesh(new THREE.TorusGeometry(2.55, 0.05, 10, 120), new THREE.MeshBasicMaterial({ color: GREEN, transparent: true, opacity: 0 }));
qG.add(verified);
label("QAOA · 2,048 shots", "max qubits 12 · QPU budget", new THREE.Vector3(0, 2.9, 0).add(qG.position), [5], "gold");
label("VERIFIED", "matches the exact optimum", new THREE.Vector3(0, -2.9, 0).add(qG.position), [5], "ok");

// ───────────────────────────── station 6: connected systems ─────────────────────────────
const SAT = [["Claude", "live · mock · replay"], ["MCP servers", "tools in and out"], ["AlgoPulse™", "real-time events"],
  ["Qiskit · OpenQASM", "IBM · Braket · Azure"], ["Jupyter · Colab", "notebook"], ["VS Code · LSP", "editor"],
  ["Studio", "browser IDE"], ["Python SDK", "import algolang"]];
const satG = new THREE.Group(); scene.add(satG); STATIONS.connect = satG;
const satLines = [], satMeshes = []; let satScale = 0;
SAT.forEach(([n, s], i) => {
  const a = (i / SAT.length) * Math.PI * 2, p = new THREE.Vector3(Math.cos(a) * 14, Math.sin(a * 2) * 2.5 + 1, 6 + Math.sin(a) * 14);
  const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.8), matGold); m.position.copy(p); m.add(glow(GOLD2, 3)); satG.add(m); satMeshes.push(m);
  const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0, 6), p]),
    new THREE.LineDashedMaterial({ color: GOLD2, dashSize: 0.25, gapSize: 0.18, transparent: true, opacity: 0.0 }));
  line.computeLineDistances(); satG.add(line); satLines.push(line);
  label(n, s, p.clone().add(new THREE.Vector3(0, 1.3, 0)), [6], "gold");
});

// ───────────────────────────── camera stations, one per chapter ─────────────────────────────
// step 0 = hero overview, 1 compiler, 2 governance (flow close-up), 3 audit chain, 4 stream, 5 quantum, 6 connect (wide)
const wide = innerWidth / innerHeight < 0.9;   // portrait phones: pull the camera back, centre the subject
function station(group, dist, h, side) {
  const t = group.getWorldPosition(new THREE.Vector3());
  // camera sits in front of the station; on desktop it shifts left so the subject sits right of the text card,
  // on portrait phones it pulls back and looks a little lower so the subject sits above the card
  const pos = t.clone().add(new THREE.Vector3(wide ? 0 : -side, h, dist * (wide ? 1.6 : 1)));
  return { pos, look: t.clone().add(new THREE.Vector3(wide ? 0 : -side, wide ? -2.2 : 0, 0)) };
}
const VIEWS = [
  { pos: new THREE.Vector3(wide ? 0 : -7.4, 0.8, wide ? 24 : 22.5), look: new THREE.Vector3(wide ? 0 : -7.4, wide ? -3 : 0.4, 0) },
  station(compG, 18, 1.0, 4.4),
  { pos: new THREE.Vector3(wide ? 0.5 : -3.6, 2.2, wide ? 18 : 17), look: new THREE.Vector3(wide ? 0.5 : -3.6, wide ? -2.4 : 0, 0) },
  station(chainG, 13.5, 0.4, 3.1),
  station(pulseG, 12, 2.5, 2.9),
  station(qG, 12, 0.6, 3.0),
  { pos: new THREE.Vector3(wide ? 0 : -8, 16, wide ? 64 : 40), look: new THREE.Vector3(wide ? 0 : -8, wide ? -6 : 2, 6) },
];

// ───────────────────────────── state, input, scroll ─────────────────────────────
const state = { step: 0, mx: 0, my: 0, tx: 0, ty: 0, hovered: null };
const camPos = VIEWS[0].pos.clone(), camLook = VIEWS[0].look.clone();
addEventListener("pointermove", e => {
  state.tx = (e.clientX / innerWidth - 0.5) * 2; state.ty = (e.clientY / innerHeight - 0.5) * 2;
  ptr.set(state.tx, -state.ty); hoverPending = true;
}, { passive: true });

const steps = [...document.querySelectorAll("[data-step]")];
const stepIO = new IntersectionObserver(es => {
  for (const e of es) if (e.isIntersecting) setStep(+e.target.dataset.step);
}, { rootMargin: "-45% 0px -45% 0px" });
steps.forEach(s => stepIO.observe(s));
function setStep(n) {
  if (n === state.step) return;
  state.step = n;
  document.querySelectorAll(".story-dots button").forEach((b, i) => b.setAttribute("aria-current", i + 1 === n ? "step" : "false"));
  steps.forEach(s => s.classList.toggle("on", +s.dataset.step === n));
}
document.querySelectorAll(".story-dots button").forEach((b, i) =>
  b.addEventListener("click", () => document.querySelector(`.chapter[data-step="${i + 1}"]`).scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "center" })));

// hover an agent: it grows and its label lights up
const ray = new THREE.Raycaster(), ptr = new THREE.Vector2(9, 9); let hoverPending = false;
const pickables = Object.values(AG).map(a => a.mesh);

// pause when the 3D part of the page is off-screen or the tab is hidden
let onScreen = true, running = true;
const zone = document.querySelector(".h3d-zone");
if (zone) new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; canvas.style.visibility = onScreen ? "" : "hidden"; wake(); }, { threshold: 0 }).observe(zone);
document.addEventListener("visibilitychange", () => { running = !document.hidden; wake(); });

// ───────────────────────────── loop ─────────────────────────────
const clock = new THREE.Clock();
let nextRun = 0.6, lastLow = false, loopOn = false;
const v3 = new THREE.Vector3();
function frame() {
  if (!running || !onScreen) { loopOn = false; return; }
  loopOn = true;
  const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime, k = 1 - Math.pow(0.0015, dt);   // frame-rate independent lerp
  state.mx += (state.tx - state.mx) * k * 0.6; state.my += (state.ty - state.my) * k * 0.6;

  // camera glides to the chapter's station, with a little mouse parallax
  const V = VIEWS[state.step] || VIEWS[0];
  camPos.lerp(V.pos, k * 0.55); camLook.lerp(V.look, k * 0.55);
  const drift = reduce ? 0 : 1;
  camera.position.set(camPos.x + state.mx * 0.7 * drift, camPos.y - state.my * 0.5 * drift, camPos.z);
  camera.lookAt(camLook);

  if (!reduce) {
    flowG.rotation.y = Math.sin(t * 0.15) * 0.12;
    for (const a of Object.values(AG)) {
      if (a.kind === "agent") { a.mesh.rotation.y += dt * 0.35; a.mesh.rotation.x += dt * 0.15; }
      if (a.kind === "gate") { a.mesh.rotation.y = t * 0.8; a.core.rotation.x = t * 1.6; }
      if (a.kind === "out") a.mesh.rotation.y = t;
    }
    // claim runs through the flow
    if (t > nextRun) { lastLow = launchRun(t); nextRun = t + 4.4; }
    for (const p of pulses) {
      if (!p.alive) continue;
      const u = (t - p.start) / p.dur;
      if (u < 0) { p.mesh.visible = false; continue; }
      if (u > 1) { p.alive = false; p.mesh.visible = false; continue; }
      p.mesh.visible = true; p.curve.getPointAt(u, p.mesh.position);
    }
    AG.human.mesh.scale.setScalar(1 + (lastLow ? Math.max(0, Math.sin((t - nextRun + 4.4 - 3.75) * 3)) * 0.35 : 0));

    // compiler: tokens stream through the stages; bad ones die at the checker
    rings.forEach((r, i) => { r.rotation.x = t * (0.4 + i * 0.1); });
    for (const tk of tokens) {
      const u = (t * 0.09 + tk.off) % 1, x = -5.4 + u * 11;
      const stop = 0.2 + 1.1;   // checker sits at x = 2.2
      if (tk.bad && x > stop) {
        const fade = Math.min(1, (x - stop) / 1.2);
        tk.m.position.set(stop + fade * 0.2, tk.y - fade * 1.6, tk.z); tk.m.material.opacity = 1 - fade; tk.m.scale.setScalar(1 + fade);
      } else {
        tk.m.position.set(x, tk.y * Math.sin(u * Math.PI), tk.z * Math.sin(u * Math.PI)); tk.m.material.opacity = 1; tk.m.scale.setScalar(1);
        tk.m.rotation.set(t * 2 + tk.off * 9, t * 1.3, 0);
      }
    }
    rejectEl.style.setProperty("--pulse", (0.55 + 0.45 * Math.sin(t * 3)).toFixed(2));

    // audit chain: a verifier sweeps up the helix, lighting each sealed record
    chainG.rotation.y = t * 0.18;
    const head = (t * 6) % (NB + 10);
    for (let i = 0; i < NB; i++) {
      const d = head - i, lit = d >= 0 && d < 10 ? 1 - d / 10 : 0;
      blocks.setColorAt(i, tmpC.set(0x2a4f8f).lerp(goldC, d >= 10 ? 0.3 : 0.3 + lit * 0.7));
    }
    blocks.instanceColor.needsUpdate = true;
    const hi = Math.min(NB - 1, Math.max(0, Math.floor(head))); scanner.position.copy(bPos[hi]); scanner.material.opacity = head < NB ? 1 : 0;

    // stream: events orbit the bus, get pulled into the stream block, and leave on a result topic
    for (let i = 0; i < NE; i++) {
      const s0 = eSeed[i * 3], s1 = eSeed[i * 3 + 1], s2 = eSeed[i * 3 + 2];
      const u = (t * (0.05 + s1 * 0.05) + s0) % 1;
      let x, y, z;
      if (u < 0.7) { const a = s0 * 6.283 + u * 9; const r = 3 + (s2 - 0.5) * 0.5; x = Math.cos(a) * r; z = Math.sin(a) * r; y = (s1 - 0.5) * 0.4; }
      else {
        const w = (u - 0.7) / 0.3, o = outTopics[s2 < 0.8 ? 0 : s2 < 0.95 ? 1 : 2];
        const a = s0 * 6.283 + 0.7 * 9, r0 = 3, sx = Math.cos(a) * r0, sz = Math.sin(a) * r0;
        const mid = w < 0.5 ? w * 2 : 1, out = w < 0.5 ? 0 : (w - 0.5) * 2;
        x = sx * (1 - mid) + o[0] * out; y = o[1] * out; z = sz * (1 - mid);
      }
      ePos[i * 3] = x; ePos[i * 3 + 1] = y; ePos[i * 3 + 2] = z;
    }
    evGeo.attributes.position.needsUpdate = true;
    streamCore.rotation.set(t * 0.6, t * 0.9, 0); busRing.rotation.z = t * 0.2;

    // quantum: precessing state vector; the ring turns green when the answer is verified
    orbits.forEach((o, i) => { const a = t * (0.9 + i * 0.35) + i; o.userData.e.position.set(Math.cos(a) * o.userData.r, Math.sin(a) * o.userData.r, 0); });
    bloch.rotation.set(Math.sin(t * 0.7) * 0.9, t * 1.2, Math.cos(t * 0.5) * 0.5);
    qG.rotation.y = t * 0.12;
    const cyc = (t % 6) / 6; verified.material.opacity = cyc > 0.6 ? Math.min(1, (cyc - 0.6) * 5) * 0.9 : 0;
    verified.rotation.set(Math.PI / 2, 0, t * 0.3);

    scene.getObjectByName("dust").rotation.y = t * 0.008;
  }
  // the other stations stay out of the hero, so nothing moves behind the headline
  const away = state.step !== 0 || camPos.distanceTo(VIEWS[0].pos) > 3;
  compG.visible = chainG.visible = pulseG.visible = qG.visible = away;
  // connections appear in the last chapter
  const showSat = state.step === 6 ? 1 : 0;
  for (const l of satLines) { l.material.opacity += (showSat * 0.8 - l.material.opacity) * k; }
  satScale += (showSat - satScale) * k * 0.7;
  satG.visible = satScale > 0.01;
  for (const m of satMeshes) m.scale.setScalar(satScale);
  

  // hover
  if (hoverPending) {
    hoverPending = false; ray.setFromCamera(ptr, camera);
    const hit = ray.intersectObjects(pickables, false)[0];
    state.hovered = hit ? hit.object.userData.id : null;
  }
  for (const [id, a] of Object.entries(AG)) {
    const s = state.hovered === id ? 1.25 : 1; if (a.kind !== "human") a.mesh.scale.lerp(v3.setScalar(s), k);
  }

  renderer.render(scene, camera);
  placeLabels();
  requestAnimationFrame(frame);
}

// DOM labels follow their 3D anchors; text stays real, selectable text
const halfW = () => innerWidth / 2, halfH = () => innerHeight / 2;
function placeLabels() {
  const hw = halfW(), hh = halfH();
  for (const L of labels) {
    let show = L.steps.has(state.step);
    v3.copy(L.pos);
    if (L.steps.has(0)) v3.applyAxisAngle(new THREE.Vector3(0, 1, 0), flowG.rotation.y);
    else if (L.steps.has(3)) { /* chain labels sit on the axis; rotation does not move them */ }
    v3.project(camera);
    if (v3.z > 1) show = false;
    L.el.style.transform = `translate(-50%,-100%) translate(${(v3.x * hw + hw).toFixed(1)}px,${(-v3.y * hh + hh).toFixed(1)}px)`;
    const hov = state.hovered && AG[state.hovered] && L.el.textContent.startsWith(AG[state.hovered].name);
    L.el.classList.toggle("show", show);
    L.el.classList.toggle("hot", !!hov);
  }
}

function wake() { if (running && onScreen && !loopOn) { clock.getDelta(); requestAnimationFrame(frame); } }
wake();

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight, false);
  renderer.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 2));
});

// counters in the hero count up once
for (const el of document.querySelectorAll("[data-count]")) {
  const end = +el.dataset.count;
  if (reduce) { el.textContent = end.toLocaleString("en-IN"); continue; }
  const t0 = performance.now(), d = 1400;
  (function tick(now) { const u = Math.min(1, (now - t0) / d), e = 1 - Math.pow(1 - u, 3); el.textContent = Math.round(end * e).toLocaleString("en-IN"); if (u < 1) requestAnimationFrame(tick); })(t0);
}
window.__algo3d = { renderer, scene, camera, setStep, state };   // handy in devtools

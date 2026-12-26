// PHYS 104 Photorealistic Interactive 3D Web Lab — Chapters 22 to 32
// Loads sculpted Blender 4.2 PBR hardware (.glb) via GLTFLoader + studio RoomEnvironment IBL,
// drives real-time analytical/MNA/Lorentz/Faraday/RL/RLC physics animations on named rig nodes,
// and renders every physical law using genuine KaTeX LaTeX typography.
import * as THREE from './vendor/three.module.min.js';
import { OrbitControls } from './vendor/OrbitControls.js';
import { GLTFLoader } from './vendor/GLTFLoader.js';
import { RoomEnvironment } from './vendor/RoomEnvironment.js';

const K_E = 8.98755e9;
const EPS_0 = 8.85419e-12;
const MU_0 = 4 * Math.PI * 1e-7;
const E_CHG = 1.60218e-19;
const M_E = 9.10938e-31;

const CHAPTERS = [
  {
    ch: 22, ar: 'المجال الكهربائي', en: 'Electric Field',
    tex: String.raw`\vec{E} = k_e \sum \frac{q_i}{r_i^2}\,\hat{r}_i`,
    desc: 'شحنتان نقطيتان على سكة مخبرية معزولة بزجاج البوروسيليكات، تحيط بهما خطوط مجال ديناميكية و24 مستشعر متجه يتغير طولها ولونها مع شدة المجال.',
    cam: [0.22, 0.72, 1.38], target: [0.0, 0.22, 0.0],
    controls: [
      { id: 'q1', label: 'الشحنة الموجبة q₁', unit: 'nC', min: 1, max: 10, step: 0.5, val: 5 },
      { id: 'q2', label: 'الشحنة السالبة q₂', unit: 'nC', min: -10, max: -1, step: 0.5, val: -5 },
      { id: 'sep', label: 'المسافة بين الشحنتين', unit: 'cm', min: 22, max: 56, step: 2, val: 40 }
    ]
  },
  {
    ch: 23, ar: 'قانون غاوس', en: "Gauss's Law",
    tex: String.raw`\Phi_E = \oint \vec{E}\cdot d\vec{A} = \frac{Q_{\text{in}}}{\varepsilon_0}`,
    desc: 'كرة غاوس زجاجية شفافة بحلقة قياس نحاسية تحيط بشحنة داخلية؛ يعتمد صافي التدفق وأسهمه على الشحنة المحصورة فقط مهما دارت الشحنة الخارجية.',
    cam: [0.26, 0.76, 1.44], target: [0.0, 0.30, 0.0],
    controls: [
      { id: 'qin', label: 'الشحنة المحصورة', unit: 'nC', min: -8, max: 8, step: 0.5, val: 5 },
      { id: 'rad', label: 'نصف قطر سطح غاوس', unit: 'cm', min: 18, max: 34, step: 1, val: 25 }
    ]
  },
  {
    ch: 24, ar: 'الجهد الكهربائي', en: 'Electric Potential',
    tex: String.raw`V = k_e \sum \frac{q_i}{r_i}, \qquad \vec{E} = -\nabla V`,
    desc: 'سطح طبوغرافي ثلاثي الأبعاد للجهد الكهربائي داخل إطار قياس معدني مخبري، مع شحنة اختبار موجبة تتدحرج تلقائياً من الجهد المرتفع إلى المنخفض.',
    cam: [0.42, 1.12, 1.66], target: [0.0, 0.02, 0.0],
    controls: [
      { id: 'qpos', label: 'الشحنة الموجبة', unit: 'nC', min: 2, max: 10, step: 0.5, val: 6 },
      { id: 'qneg', label: 'الشحنة السالبة', unit: 'nC', min: -10, max: -2, step: 0.5, val: -6 }
    ]
  },
  {
    ch: 25, ar: 'المكثفات والعوازل', en: 'Capacitors & Dielectrics',
    tex: String.raw`C = \kappa\,\frac{\varepsilon_0 A}{d}, \qquad U = \tfrac{1}{2}CV^2`,
    desc: 'مكثّف مخبري بلوحين متوازيين من الألمنيوم المصقول وميكرومتر نحاسي مع لوح عازل بلوري منزلق، وتنطلق شرارة انهيار عازل عند تجاوز العتبة 3 MV/m.',
    cam: [0.30, 0.68, 1.38], target: [0.04, 0.24, 0.0],
    controls: [
      { id: 'ins', label: 'نسبة إدخال العازل', unit: '%', min: 0, max: 100, step: 2, val: 55 },
      { id: 'kv', label: 'فرق الجهد', unit: 'kV', min: 2, max: 18, step: 0.5, val: 9 },
      { id: 'kappa', label: 'ثابت العزل κ', unit: '', min: 1, max: 8, step: 0.2, val: 4.7 }
    ]
  },
  {
    ch: 26, ar: 'التيار والمقاومة', en: 'Current & Resistance',
    tex: String.raw`I = n|q|A v_d, \qquad P = I^2 R`,
    desc: 'مقطع مخبري شفاف لموصّل نحاسي محمول على عوازل خزفية يُظهر انجراف الإلكترونات وتصادمها بذرات الشبكة البلورية مع توهّج تسخين جول الحراري.',
    cam: [0.16, 0.62, 1.34], target: [0.0, 0.22, 0.0],
    controls: [
      { id: 'volt', label: 'فرق الجهد', unit: 'V', min: 0.2, max: 4.0, step: 0.1, val: 2.2 },
      { id: 'res', label: 'المقاومة النسبية', unit: '×', min: 0.5, max: 2.5, step: 0.1, val: 1.0 }
    ]
  },
  {
    ch: 27, ar: 'دوائر التيار المستمر', en: 'DC Circuits · MNA',
    tex: String.raw`\sum I_{\text{in}} = \sum I_{\text{out}}, \qquad \sum \Delta V = 0`,
    desc: 'لوحة تجارب حقيقية ببطارية 9V وثلاث مقاومات خزفية ملونة ومصباحَي LED ومجسّي ملتيميتر قابلين للنقل بين العقد مع حلّ فوري بمصفوفة MNA.',
    cam: [0.28, 0.92, 1.24], target: [0.0, 0.04, 0.02],
    controls: [
      { id: 'vbat', label: 'جهد البطارية', unit: 'V', min: 1.5, max: 12, step: 0.5, val: 9 },
      { id: 'r1', label: 'المقاومة R₁', unit: 'Ω', min: 100, max: 1000, step: 20, val: 220 },
      { id: 'r2', label: 'المقاومة R₂', unit: 'Ω', min: 100, max: 1000, step: 20, val: 330 }
    ],
    probes: true
  },
  {
    ch: 28, ar: 'المجالات المغناطيسية', en: 'Lorentz Force',
    tex: String.raw`\vec{F}_B = q(\vec{v} \times \vec{B}), \qquad r = \frac{mv_\perp}{|q|B}`,
    desc: 'ملفا هيلمهولتز نحاسيان يحيطان بأنبوبة أشعة مهبطية زجاجية مفرّغة؛ تحرف قوة لورنتز حزمة الإلكترونات إلى مسار حلزوني متوهّج.',
    cam: [0.24, 0.68, 1.46], target: [0.0, 0.34, 0.0],
    controls: [
      { id: 'bmag', label: 'شدة المجال المغناطيسي B', unit: 'mT', min: 0.6, max: 3.5, step: 0.1, val: 1.5 },
      { id: 'vperp', label: 'السرعة العمودية v⊥', unit: 'Mm/s', min: 1.2, max: 4.5, step: 0.1, val: 2.6 },
      { id: 'vpar', label: 'السرعة الموازية v∥', unit: 'Mm/s', min: 0.0, max: 1.2, step: 0.05, val: 0.38 }
    ]
  },
  {
    ch: 29, ar: 'مصادر المجال المغناطيسي', en: 'Ampère & Solenoid',
    tex: String.raw`B_{\text{wire}} = \frac{\mu_0 I}{2\pi r}, \qquad B_{\text{sol}} = \mu_0 n I`,
    desc: 'قضيب نحاسي رأسي تحيط به 8 بوصلات نحاسية دقيقة تدور وفق قاعدة اليد اليمنى، وإلى جواره ملف لولبي نحاسي على حوامل خزفية.',
    cam: [0.16, 0.80, 1.42], target: [0.0, 0.20, 0.0],
    controls: [
      { id: 'curr', label: 'شدة التيار الكهربائي I', unit: 'A', min: -10, max: 10, step: 0.5, val: 6 },
      { id: 'turns', label: 'كثافة لفات الملف n', unit: '/m', min: 100, max: 800, step: 50, val: 400 }
    ]
  },
  {
    ch: 30, ar: 'قانون فاراداي', en: "Faraday's Induction",
    tex: String.raw`\mathcal{E} = -N\,\frac{d\Phi_B}{dt}`,
    desc: 'مغناطيس قضيبي من الألنيكو يتذبذب داخل بكرة ملف نحاسي متصل بمصباح LED؛ يزداد السطوع طردياً مع معدل تغيّر التدفق المغناطيسي.',
    cam: [0.48, 0.72, 1.32], target: [0.0, 0.22, 0.0],
    controls: [
      { id: 'freq', label: 'تردد التذبذب f', unit: 'Hz', min: 0.2, max: 2.0, step: 0.1, val: 0.8 },
      { id: 'nturns', label: 'عدد لفات الملف N', unit: '', min: 50, max: 500, step: 25, val: 250 }
    ]
  },
  {
    ch: 31, ar: 'الحث الذاتي', en: 'Inductance & Back-EMF',
    tex: String.raw`\mathcal{E}_L = -L\,\frac{dI}{dt}, \qquad U_B = \tfrac{1}{2}LI^2`,
    desc: 'ملف حثّ بقلب حديدي متصل بمفتاح سكّيني خزفي بنصل نحاسي؛ يؤدي فتح المفتاح فجأة إلى نشوء قوس بلازما كهربائي بسبب القوة الدافعة العكسية.',
    cam: [0.20, 0.74, 1.38], target: [0.04, 0.18, 0.0],
    controls: [
      { id: 'vsrc', label: 'جهد المصدر', unit: 'V', min: 6, max: 48, step: 2, val: 24 },
      { id: 'ind', label: 'معامل الحث الذاتي L', unit: 'H', min: 0.2, max: 2.5, step: 0.1, val: 1.2 }
    ],
    switchAction: true
  },
  {
    ch: 32, ar: 'التيار المتردد والرنين', en: 'AC & RLC Resonance',
    tex: String.raw`Z = \sqrt{R^2 + (X_L - X_C)^2}, \qquad f_0 = \frac{1}{2\pi\sqrt{LC}}`,
    desc: 'دائرة RLC متوالية كاملة على لوحة التجارب (دايود، ملف بقلب فيريت، مكثّف إلكتروليتي، مقاومة 220 Ω، وLED)؛ حرّك التردد لتصل إلى ذروة الرنين.',
    cam: [0.28, 0.90, 1.24], target: [0.0, 0.05, 0.02],
    controls: [
      { id: 'freq', label: 'تردد المصدر f', unit: 'Hz', min: 15, max: 110, step: 1, val: 50 },
      { id: 'rval', label: 'المقاومة R', unit: 'Ω', min: 10, max: 100, step: 5, val: 25 },
      { id: 'lval', label: 'المحاثة L', unit: 'mH', min: 40, max: 200, step: 10, val: 100 }
    ]
  }
];

function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

function createArrowMesh(color = 0xb5a8ff) {
  const grp = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.95, roughness: 0.22, metalness: 0.15 });
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.72, 10), mat);
  shaft.position.y = 0.36;
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.28, 12), mat);
  head.position.y = 0.86;
  grp.add(shaft, head);
  grp.userData.mat = mat;
  return grp;
}

// Piecewise-linear Modified Nodal Analysis (MNA) solver for Ch. 27 DC Breadboard
function solveMNA(vBat, r1, r2, r3 = 470, vLed = 2.0) {
  const rd = 15, g1 = 1 / r1, g2 = 1 / r2, g3 = 1 / r3;
  let on1 = vBat > vLed, on2 = vBat > vLed, v2 = 0, v3 = 0;
  for (let k = 0; k < 4; k++) {
    const gd1 = on1 ? 1 / rd : 0;
    const gd2 = on2 ? 1 / rd : 0;
    v2 = (g1 * vBat + gd1 * vLed) / (g1 + gd1);
    v3 = (g2 * vBat + gd2 * vLed) / (g2 + g3 + gd2);
    const n1 = v2 > vLed, n2 = v3 > vLed;
    if (n1 === on1 && n2 === on2) break;
    on1 = n1; on2 = n2;
  }
  const i1 = (vBat - v2) / r1;
  const i2 = (vBat - v3) / r2;
  const iLed2 = on2 ? Math.max(0, (v3 - vLed) / rd) : 0;
  return {
    nodes: { GND: 0, VCC: vBat, N2_LED1: v2, N3_SPLIT: v3 },
    iTotal_mA: (i1 + i2) * 1e3,
    iLed1_mA: i1 * 1e3,
    iLed2_mA: iLed2 * 1e3,
    glow1: clamp(i1 / 0.030, 0, 1),
    glow2: clamp(iLed2 / 0.025, 0, 1),
    power_mW: vBat * (i1 + i2) * 1e3
  };
}

function renderFormulaKaTeX(el, tex) {
  if (window.katex && typeof window.katex.render === 'function') {
    window.katex.render(tex, el, { displayMode: true, throwOnError: false, strict: false });
  } else {
    el.textContent = tex;
  }
}

function cloneMaterials(root) {
  root.traverse(obj => {
    if (obj.isMesh) {
      obj.castShadow = true;
      obj.receiveShadow = true;
      if (obj.material) {
        obj.material = Array.isArray(obj.material)
          ? obj.material.map(m => m.clone())
          : obj.material.clone();
      }
    }
  });
}

function setGroupEmissive(node, colorHex, intensity) {
  if (!node) return;
  node.traverse(o => {
    if (o.isMesh && o.material && !Array.isArray(o.material)) {
      if (o.material.name && o.material.name.includes('LED')) {
        o.material.emissive.setHex(colorHex);
        o.material.emissiveIntensity = intensity;
      }
    }
  });
}

const gltfLoader = new GLTFLoader();
const glbCache = new Map();

function loadChapterGLB(ch) {
  if (glbCache.has(ch)) {
    return Promise.resolve(glbCache.get(ch).clone(true));
  }
  return new Promise((resolve, reject) => {
    gltfLoader.load(
      `lab3d/assets/ch${ch}.glb?v=4`,
      gltf => {
        glbCache.set(ch, gltf.scene);
        resolve(gltf.scene.clone(true));
      },
      undefined,
      err => reject(err)
    );
  });
}

let activeDispose = null;

export function mountLab3D(target, initialChapter = 22) {
  if (activeDispose) { activeDispose(); activeDispose = null; }
  let currentCh = CHAPTERS.some(c => c.ch === +initialChapter) ? +initialChapter : 22;
  let playing = true;
  let simTime = 0;
  let scopeHistory = [];
  let switchOpenedAt = -1;
  let rlCurrent = 0;
  let ch24Ball = { x: -0.18, z: 0.14, vx: 0.06, vz: 0.02 };
  let probeRed = 'VCC', probeBlack = 'GND';
  let loadSerial = 0;

  target.innerHTML = `
  <div class="lab3d-shell">
   <div class="lab3d-header">
    <div>
     <h1 class="page-title" style="margin:0">المختبر التفاعلي ثلاثي الأبعاد</h1>
    </div>
    <a href="#circuit" class="lab3d-rlc-link">مختبر دائرة التقويم التفصيلي (RLC) <span>←</span></a>
   </div>

   <div class="lab3d-tabs" role="tablist" aria-label="فصول فيز 104">
    ${CHAPTERS.map(c => `<button type="button" class="lab3d-tab" role="tab" data-ch="${c.ch}" aria-selected="${c.ch === currentCh}"><b>CH ${c.ch}</b> ${c.ar}</button>`).join('')}
   </div>

   <div class="lab3d-grid">
    <div class="lab3d-viewport-card" id="l3dCard">
     <div class="lab3d-hud-top">
      <div class="lab3d-badge"><span class="ch-num" id="l3dNum">CH 22</span><span id="l3dTag">المجال الكهربائي</span></div>
      <div class="lab3d-view-switch" role="group" aria-label="وضع العرض">
       <button type="button" id="mode3D" aria-pressed="true">تفاعلي 3D</button>
       <button type="button" id="modeCycles" aria-pressed="false">رندر Cycles</button>
      </div>
     </div>
     <div class="lab3d-canvas-host" id="l3dHost"></div>
     <div class="lab3d-loading" id="l3dLoading">جارٍ تحميل النموذج المخبري…</div>
     <img class="lab3d-render-img" id="l3dRenderImg" alt="رندر Cycles واقعي">
     <div class="lab3d-hud-bottom">
      <div class="lab3d-metrics" id="l3dMetrics"></div>
      <div class="lab3d-alert" id="l3dAlert"></div>
     </div>
    </div>

    <aside class="lab3d-panel">
     <div class="lab3d-panel-head">
      <h2 id="l3dTitle"></h2>
      <span class="lab3d-en-sub" id="l3dEnSub"></span>
     </div>
     <div class="lab3d-formula-card" id="l3dFormulaBox"></div>
     <p class="lab3d-desc" id="l3dDesc"></p>
     <div class="lab3d-controls" id="l3dControls"></div>
     <div class="lab3d-actions" id="l3dActions"></div>
     <div class="lab3d-scope-box">
      <div class="lab3d-scope-head"><span>راسم الإشارة اللحظي</span><span class="clock" id="l3dClock">t = 0.00 s</span></div>
      <canvas class="lab3d-scope-canvas" id="l3dScope" width="420" height="68"></canvas>
     </div>
    </aside>
   </div>
  </div>`;

  const host = target.querySelector('#l3dHost');
  const card = target.querySelector('#l3dCard');
  const loadingEl = target.querySelector('#l3dLoading');
  const renderImg = target.querySelector('#l3dRenderImg');
  const scopeCanvas = target.querySelector('#l3dScope');
  const sctx = scopeCanvas.getContext('2d');

  // Studio-grade WebGLRenderer with ACES Filmic tone mapping + RoomEnvironment PBR reflections
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  host.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTex;
  scene.environmentIntensity = 1.15;

  const camera = new THREE.PerspectiveCamera(40, 16 / 10, 0.04, 30);
  camera.position.set(0.24, 0.72, 1.38);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.minDistance = 0.50;
  controls.maxDistance = 3.8;

  // Soft 3-point photographic studio lighting (matches Blender softboxes)
  const keyLight = new THREE.DirectionalLight(0xfffcf8, 2.0);
  keyLight.position.set(-1.2, 2.6, 1.8);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(1024, 1024);
  keyLight.shadow.bias = -0.0005;
  const fillLight = new THREE.DirectionalLight(0xcbd8ff, 0.95);
  fillLight.position.set(1.8, 1.4, 0.8);
  const rimLight = new THREE.DirectionalLight(0xffe1c8, 1.35);
  rimLight.position.set(0.4, 1.6, -2.0);
  scene.add(keyLight, fillLight, rimLight);

  let stageGroup = new THREE.Group();
  scene.add(stageGroup);

  const state = {};
  let sceneHandle = null;

  function resize() {
    const w = Math.max(200, host.clientWidth);
    const h = Math.max(200, host.clientHeight);
    renderer.setSize(w, h, false);
    renderer.domElement.style.width = '100%';
    renderer.domElement.style.height = '100%';
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  const ro = new ResizeObserver(resize);
  ro.observe(host);
  resize();

  function clearStage() {
    scene.remove(stageGroup);
    stageGroup.traverse(o => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) {
        if (Array.isArray(o.material)) o.material.forEach(m => m.dispose());
        else o.material.dispose();
      }
    });
    stageGroup = new THREE.Group();
    scene.add(stageGroup);
  }

  // Attach interactive real-time physics animations & overlays onto the sculpted Blender GLB hardware
  function bindChapterRig(ch, modelRoot) {
    const g = stageGroup;
    cloneMaterials(modelRoot);
    g.add(modelRoot);

    const meta = CHAPTERS.find(c => c.ch === ch) || CHAPTERS[0];
    camera.position.set(...meta.cam);
    controls.target.set(...meta.target);
    controls.update();

    const matPos = new THREE.MeshStandardMaterial({ color: 0xe62038, emissive: 0xff1e38, emissiveIntensity: 0.7, roughness: 0.16 });
    const matNeg = new THREE.MeshStandardMaterial({ color: 0x1e74ff, emissive: 0x1c6eff, emissiveIntensity: 0.7, roughness: 0.16 });
    const matCopper = new THREE.MeshStandardMaterial({ color: 0xd9753b, metalness: 0.88, roughness: 0.22 });
    const matAcid = new THREE.MeshStandardMaterial({ color: 0xf2ff00, emissive: 0xf2ff00, emissiveIntensity: 1.5, roughness: 0.18 });

    // --------------------------------------------------------- CH 22: Electric Field
    if (ch === 22) {
      const chargePos = modelRoot.getObjectByName('ChargePos');
      const chargeNeg = modelRoot.getObjectByName('ChargeNeg');
      const posSphere = modelRoot.getObjectByName('ChargePos_Sphere');
      const negSphere = modelRoot.getObjectByName('ChargeNeg_Sphere');
      const yCenter = 0.329;

      const sensors = [];
      for (const ry of [-0.18, 0, 0.18]) {
        for (let k = 0; k < 8; k++) {
          const ang = (k / 8) * Math.PI * 2;
          const r = ry === 0 ? 0.39 : 0.31;
          const arrow = createArrowMesh(0xb5a8ff);
          arrow.position.set(Math.cos(ang) * r, yCenter + ry, Math.sin(ang) * r);
          g.add(arrow);
          sensors.push(arrow);
        }
      }
      const lineGroup = new THREE.Group();
      g.add(lineGroup);
      let lastKey = '';

      return () => {
        const q1 = state.q1 * 1e-9, q2 = state.q2 * 1e-9;
        const halfD = (state.sep / 200) * (1 + 0.06 * Math.sin(simTime * 1.4));
        if (chargePos) chargePos.position.x = -halfD;
        if (chargeNeg) chargeNeg.position.x = halfD;
        if (posSphere && posSphere.isMesh && posSphere.material) posSphere.material.emissiveIntensity = 0.2 + 0.14 * Math.abs(state.q1);
        if (negSphere && negSphere.isMesh && negSphere.material) negSphere.material.emissiveIntensity = 0.2 + 0.14 * Math.abs(state.q2);
        const p1 = new THREE.Vector3(-halfD, yCenter, 0);
        const p2 = new THREE.Vector3(halfD, yCenter, 0);
        const up = new THREE.Vector3(0, 1, 0);
        let peakE = 0;

        for (const a of sensors) {
          const r1 = a.position.clone().sub(p1);
          const r2 = a.position.clone().sub(p2);
          const d1 = Math.max(0.05, r1.length()), d2 = Math.max(0.05, r2.length());
          const E = r1.multiplyScalar(K_E * q1 / (d1 ** 3)).add(r2.multiplyScalar(K_E * q2 / (d2 ** 3)));
          const mag = E.length();
          peakE = Math.max(peakE, mag);
          const em = clamp(Math.log10(1 + mag / 48) / 2.6, 0.08, 1);
          a.quaternion.setFromUnitVectors(up, E.normalize());
          const sc = 0.075 + 0.135 * em;
          a.scale.set(sc * 0.72, sc, sc * 0.72);
          a.userData.mat.color.setHSL(0.74 - 0.56 * em, 0.95, 0.58 + 0.16 * em);
          a.userData.mat.emissive.copy(a.userData.mat.color);
          a.userData.mat.emissiveIntensity = 0.35 + 1.8 * em;
        }

        const key = `${state.q1}_${state.q2}_${halfD.toFixed(3)}`;
        if (key !== lastKey) {
          lastKey = key;
          while (lineGroup.children.length) {
            const c = lineGroup.children.pop();
            c.geometry.dispose(); c.material.dispose();
          }
          const lineMat = new THREE.LineBasicMaterial({ color: 0xa697ff, transparent: true, opacity: 0.68 });
          for (const el of [-0.65, 0, 0.65]) {
            for (let k = 0; k < 4; k++) {
              const az = (k / 4) * Math.PI * 2;
              const cur = p1.clone().add(new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)).multiplyScalar(0.078));
              const pts = [cur.clone()];
              for (let s = 0; s < 48; s++) {
                const v1 = cur.clone().sub(p1), v2 = cur.clone().sub(p2);
                const e = v1.multiplyScalar(q1 / (Math.max(0.04, v1.length()) ** 3)).add(v2.multiplyScalar(q2 / (Math.max(0.04, v2.length()) ** 3)));
                if (e.length() < 1e-12) break;
                cur.add(e.normalize().multiplyScalar(0.022));
                pts.push(cur.clone());
                if (cur.distanceTo(p2) < 0.078 || cur.distanceTo(new THREE.Vector3(0, yCenter, 0)) > 0.95) break;
              }
              lineGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), lineMat.clone()));
            }
          }
        }
        const eMid = K_E * (Math.abs(q1) + Math.abs(q2)) / (halfD * halfD);
        return {
          metrics: [
            { label: 'شدة المجال بالمنتصف', val: eMid.toFixed(0), unit: 'N/C', accent: true },
            { label: 'المسافة بين الشحنتين', val: (halfD * 200).toFixed(1), unit: 'cm' },
            { label: 'ذروة المستشعرات', val: peakE.toFixed(0), unit: 'N/C' }
          ],
          scopeVal: eMid / 1500
        };
      };
    }

    // --------------------------------------------------------- CH 23: Gauss's Law
    if (ch === 23) {
      const gaussSphere = modelRoot.getObjectByName('GaussSphere');
      const gaussGlass = modelRoot.getObjectByName('GaussGlass');
      const qInCore = modelRoot.getObjectByName('QInCore');
      const qInSphere = modelRoot.getObjectByName('QInSphere');
      const qOutOrbit = modelRoot.getObjectByName('QOutOrbit');
      const cy = 0.34;

      if (gaussGlass && gaussGlass.isMesh && gaussGlass.material) {
        gaussGlass.material.transparent = true;
        gaussGlass.material.opacity = 0.34;
        gaussGlass.material.roughness = 0.06;
        gaussGlass.material.metalness = 0.05;
        gaussGlass.material.depthWrite = false;
      }

      const arrows = [];
      const golden = Math.PI * (3 - Math.sqrt(5));
      for (let i = 0; i < 22; i++) {
        const y = 1 - (i / 21) * 2;
        const r = Math.sqrt(Math.max(0, 1 - y * y));
        const th = golden * i;
        const n = new THREE.Vector3(Math.cos(th) * r, y, Math.sin(th) * r).normalize();
        const ar = createArrowMesh(0xf2ff00);
        ar.userData.normal = n;
        g.add(ar);
        arrows.push(ar);
      }

      return () => {
        const q = state.qin;
        const rM = state.rad / 100;
        const scaleR = rM / 0.25;
        const visR = 0.25 * scaleR;
        if (gaussSphere) gaussSphere.scale.setScalar(scaleR);
        if (qOutOrbit) {
          qOutOrbit.position.set(
            Math.cos(simTime * 0.9) * (visR + 0.20),
            cy + 0.06 * Math.sin(simTime * 1.6),
            Math.sin(simTime * 0.9) * (visR + 0.20)
          );
        }
        const phi = (q * 1e-9) / EPS_0;
        const eSurf = Math.abs(phi) / (4 * Math.PI * rM * rM);
        const mag = clamp(Math.abs(q) / 8, 0, 1);
        const sign = q >= 0 ? 1 : -1;

        if (qInCore) qInCore.scale.setScalar(0.58 + 0.55 * mag);
        if (qInSphere && qInSphere.isMesh && qInSphere.material) {
          qInSphere.material.color.setHex(q > 0.1 ? 0xd91c34 : q < -0.1 ? 0x1c68ff : 0x666677);
          qInSphere.material.emissive.copy(qInSphere.material.color);
          qInSphere.material.emissiveIntensity = 0.35 + 1.1 * mag;
        }
        if (gaussGlass && gaussGlass.isMesh && gaussGlass.material) {
          gaussGlass.material.emissive.setHex(q >= 0 ? 0x8a79ff : 0x2480ff);
          gaussGlass.material.emissiveIntensity = 0.1 + 0.75 * mag;
        }

        const up = new THREE.Vector3(0, 1, 0);
        const center = new THREE.Vector3(0, cy, 0);
        for (const ar of arrows) {
          const n = ar.userData.normal;
          ar.visible = mag > 0.03;
          const len = 0.075 + 0.14 * mag;
          ar.position.copy(center).addScaledVector(n, visR + (sign > 0 ? 0.012 : len + 0.012));
          ar.quaternion.setFromUnitVectors(up, n.clone().multiplyScalar(sign));
          ar.scale.set(0.10, len, 0.10);
          ar.userData.mat.color.setHex(sign > 0 ? 0xf2ff00 : 0x45a0ff);
          ar.userData.mat.emissive.copy(ar.userData.mat.color);
        }
        return {
          metrics: [
            { label: 'التدفق الكهربائي Φ', val: phi.toFixed(1), unit: 'N·m²/C', accent: true },
            { label: 'الشحنة المحصورة', val: q.toFixed(1), unit: 'nC' },
            { label: 'المجال على السطح', val: eSurf.toFixed(0), unit: 'N/C' }
          ],
          scopeVal: phi / 1000
        };
      };
    }

    // --------------------------------------------------------- CH 24: Electric Potential Surface
    if (ch === 24) {
      const segs = 44;
      const planeGeo = new THREE.PlaneGeometry(1.22, 1.22, segs, segs);
      planeGeo.rotateX(-Math.PI / 2);
      const count = planeGeo.attributes.position.count;
      planeGeo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(count * 3), 3));
      const surfMat = new THREE.MeshStandardMaterial({
        vertexColors: true, roughness: 0.22, metalness: 0.20, side: THREE.DoubleSide
      });
      const surf = new THREE.Mesh(planeGeo, surfMat);
      const wire = new THREE.Mesh(planeGeo, new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true, transparent: true, opacity: 0.07 }));
      const ball = new THREE.Mesh(new THREE.SphereGeometry(0.044, 24, 18), matAcid);
      g.add(surf, wire, ball);

      const potAt = (x, z) => {
        const r1 = Math.hypot(x + 0.26, z, 0.11);
        const r2 = Math.hypot(x - 0.26, z, 0.11);
        return K_E * (state.qpos * 1e-9 / r1 + state.qneg * 1e-9 / r2);
      };

      return dt => {
        const pos = planeGeo.attributes.position;
        const col = planeGeo.attributes.color;
        const cObj = new THREE.Color();
        for (let i = 0; i < count; i++) {
          const x = pos.getX(i), z = pos.getZ(i);
          const V = potAt(x, z);
          const h = clamp(V / 1200, -0.30, 0.30);
          pos.setY(i, h);
          const norm = clamp(h / 0.30, -1, 1);
          if (norm >= 0) cObj.setRGB(0.24 + 0.72 * norm, 0.18 + 0.18 * norm, 0.50 - 0.20 * norm);
          else cObj.setRGB(0.10, 0.24 + 0.36 * (-norm), 0.56 + 0.42 * (-norm));
          col.setXYZ(i, cObj.r, cObj.g, cObj.b);
        }
        pos.needsUpdate = true; col.needsUpdate = true;
        planeGeo.computeVertexNormals();

        const eps = 0.005;
        const gx = (potAt(ch24Ball.x + eps, ch24Ball.z) - potAt(ch24Ball.x - eps, ch24Ball.z)) / (2 * eps);
        const gz = (potAt(ch24Ball.x, ch24Ball.z + eps) - potAt(ch24Ball.x, ch24Ball.z - eps)) / (2 * eps);
        ch24Ball.vx += (-2.5e-4 * gx - 0.75 * ch24Ball.vx) * dt;
        ch24Ball.vz += (-2.5e-4 * gz - 0.75 * ch24Ball.vz) * dt;
        ch24Ball.x = clamp(ch24Ball.x + ch24Ball.vx * dt, -0.54, 0.54);
        ch24Ball.z = clamp(ch24Ball.z + ch24Ball.vz * dt, -0.54, 0.54);
        if (Math.hypot(ch24Ball.x - 0.26, ch24Ball.z) < 0.08) {
          ch24Ball = { x: -0.18, z: (Math.random() - 0.5) * 0.26, vx: 0.05, vz: 0 };
        }
        const vNow = potAt(ch24Ball.x, ch24Ball.z);
        ball.position.set(ch24Ball.x, clamp(vNow / 1200, -0.30, 0.30) + 0.048, ch24Ball.z);

        return {
          metrics: [
            { label: 'الجهد عند الشحنة', val: vNow.toFixed(0), unit: 'V', accent: true },
            { label: 'طاقة الوضع (1 nC)', val: vNow.toFixed(0), unit: 'nJ' },
            { label: 'سرعة التدحرج', val: Math.hypot(ch24Ball.vx, ch24Ball.vz).toFixed(2), unit: 'm/s' }
          ],
          scopeVal: vNow / 600
        };
      };
    }

    // --------------------------------------------------------- CH 25: Capacitors & Dielectrics
    if (ch === 25) {
      const slab = modelRoot.getObjectByName('DielectricSlab');
      const crystal = modelRoot.getObjectByName('DielectricCrystal');
      if (crystal && crystal.isMesh && crystal.material) {
        crystal.material.transparent = true;
        crystal.material.opacity = 0.52;
        crystal.material.roughness = 0.08;
      }
      const polGroup = new THREE.Group();
      for (let i = 0; i < 6; i++) {
        const xp = -0.24 + i * 0.096;
        const pTop = new THREE.Mesh(new THREE.SphereGeometry(0.015, 12, 10), matNeg);
        pTop.position.set(xp, 0.075, 0.206);
        const pBot = new THREE.Mesh(new THREE.SphereGeometry(0.015, 12, 10), matPos);
        pBot.position.set(xp, -0.075, 0.206);
        polGroup.add(pTop, pBot);
      }
      if (slab) slab.add(polGroup);

      const sparkMat = new THREE.LineBasicMaterial({ color: 0x7ef2ff });
      const sparkGeo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]);
      const sparkLine = new THREE.Line(sparkGeo, sparkMat);
      const sparkLight = new THREE.PointLight(0x70e8ff, 0, 1.8);
      sparkLight.position.set(-0.22, 0.265, 0.0);
      g.add(sparkLine, sparkLight);

      return () => {
        const ins = state.ins / 100;
        if (slab) slab.position.x = (1 - ins) * 0.46;
        const C0 = EPS_0 * 0.02 / 0.004;
        const C = C0 * ((1 - ins) + state.kappa * ins);
        const V = state.kv * 1000;
        const E_MV = (V / 0.004) / 1e6;
        const breakdown = E_MV >= 3.0 && ins < 0.92;
        polGroup.visible = state.kappa > 1.05;
        const polScale = 0.65 + 0.55 * clamp((state.kappa - 1) / 7, 0, 1);
        polGroup.children.forEach(dot => dot.scale.setScalar(polScale));

        sparkLine.visible = breakdown;
        sparkLight.intensity = breakdown ? 5.0 : 0;
        if (breakdown) {
          const sx = -0.26 + Math.random() * 0.10;
          const pts = [];
          for (let k = 0; k <= 7; k++) {
            const u = k / 7;
            pts.push(new THREE.Vector3(
              sx + (k > 0 && k < 7 ? (Math.random() - 0.5) * 0.05 : 0),
              0.36 - u * 0.19,
              (Math.random() - 0.5) * 0.05
            ));
          }
          sparkGeo.setFromPoints(pts);
        }
        return {
          metrics: [
            { label: 'السعة الكهربائية C', val: (C * 1e12).toFixed(1), unit: 'pF', accent: true },
            { label: 'المجال بين اللوحين', val: E_MV.toFixed(2), unit: 'MV/m' },
            { label: 'الطاقة المخزّنة', val: (0.5 * C * V * V * 1e3).toFixed(2), unit: 'mJ' }
          ],
          alert: breakdown ? '⚡ انهيار العازل الكهربائي' : '',
          scopeVal: E_MV / 4.5
        };
      };
    }

    // --------------------------------------------------------- CH 26: Current & Resistance
    if (ch === 26) {
      const sleeve = modelRoot.getObjectByName('WireSleeve');
      if (sleeve && sleeve.isMesh && sleeve.material) {
        sleeve.material.transparent = true;
        sleeve.material.opacity = 0.36;
        sleeve.material.depthWrite = false;
        sleeve.material.emissive.setHex(0xff3c00);
        sleeve.material.emissiveIntensity = 0;
      }
      const cy = 0.24;
      const ions = [];
      for (let ix = -4; ix <= 4; ix++) {
        for (const [iy, iz] of [[-0.042, -0.036], [0.042, 0.036], [0, -0.050]]) {
          const ion = new THREE.Mesh(new THREE.SphereGeometry(0.017, 14, 10), matCopper);
          ion.position.set(ix * 0.076, cy + iy, iz);
          ion.userData.base = ion.position.clone();
          g.add(ion); ions.push(ion);
        }
      }
      const electrons = [];
      for (let k = 0; k < 32; k++) {
        const el = new THREE.Mesh(new THREE.SphereGeometry(0.011, 10, 8), matAcid);
        el.position.set((Math.random() - 0.5) * 0.68, cy + (Math.random() - 0.5) * 0.14, (Math.random() - 0.5) * 0.14);
        g.add(el); electrons.push(el);
      }

      return dt => {
        const R = 0.04 * state.res;
        const I = state.volt / R;
        const P = I * state.volt;
        const glow = clamp((P - 15) / 260, 0, 1);
        if (sleeve && sleeve.isMesh && sleeve.material) {
          sleeve.material.emissiveIntensity = glow * 2.4;
        }
        for (const ion of ions) {
          const vib = 0.0025 + 0.0085 * glow;
          ion.position.set(
            ion.userData.base.x + (Math.random() - 0.5) * vib,
            ion.userData.base.y + (Math.random() - 0.5) * vib,
            ion.userData.base.z + (Math.random() - 0.5) * vib
          );
        }
        const drift = (0.12 + 0.55 * clamp(I / 120, 0, 1.4)) * dt;
        for (const el of electrons) {
          el.position.x -= drift;
          if (el.position.x < -0.34) el.position.x += 0.68;
          el.position.y = clamp(el.position.y + (Math.random() - 0.5) * (0.008 + 0.018 * glow), cy - 0.08, cy + 0.08);
          el.position.z = clamp(el.position.z + (Math.random() - 0.5) * (0.008 + 0.018 * glow), -0.08, 0.08);
        }
        return {
          metrics: [
            { label: 'شدة التيار I', val: I.toFixed(1), unit: 'A', accent: true },
            { label: 'قدرة جول الحرارية', val: P.toFixed(1), unit: 'W' },
            { label: 'درجة حرارة السلك', val: (25 + glow * 340).toFixed(0), unit: '°C' }
          ],
          alert: glow > 0.65 ? '🔥 سخونة جول مرتفعة' : '',
          scopeVal: glow
        };
      };
    }

    // --------------------------------------------------------- CH 27: DC Circuits (Breadboard Crown Jewel!)
    if (ch === 27) {
      const s = 0.095;
      const led1 = modelRoot.getObjectByName('LED1');
      const led2 = modelRoot.getObjectByName('LED2');
      const pRed = modelRoot.getObjectByName('ProbeRed');
      const pBlk = modelRoot.getObjectByName('ProbeBlack');

      // Warm internal LED point lights illuminating the real ABS breadboard!
      const led1Light = new THREE.PointLight(0xffe938, 0.5, 0.65);
      led1Light.position.set(1.5 * s, 0.12, -1.2 * s);
      const led2Light = new THREE.PointLight(0x9b82ff, 0.5, 0.65);
      led2Light.position.set(2.1 * s, 0.12, 0.6 * s);
      g.add(led1Light, led2Light);

      // Exact Three.js Y-up coordinates for each breadboard test node (Blender (x,y,z) -> Three (x,z,-y))
      const nodePos = {
        VCC: new THREE.Vector3(-3.0 * s, 0.004, -2.05 * s),
        N2_LED1: new THREE.Vector3(1.2 * s, 0.004, -1.2 * s),
        N3_SPLIT: new THREE.Vector3(1.8 * s, 0.004, 0.6 * s),
        GND: new THREE.Vector3(4.2 * s, 0.004, 2.05 * s)
      };

      return dt => {
        const sol = solveMNA(state.vbat, state.r1, state.r2);
        setGroupEmissive(led1, 0xffe81a, 0.25 + 4.2 * sol.glow1);
        setGroupEmissive(led2, 0x8a6eff, 0.25 + 4.2 * sol.glow2);
        led1Light.intensity = sol.glow1 * 1.4;
        led2Light.intensity = sol.glow2 * 1.3;

        const rT = nodePos[probeRed] || nodePos.VCC;
        const bT = nodePos[probeBlack] || nodePos.GND;
        const lerpK = clamp(dt * 12, 0.15, 1);
        if (pRed) pRed.position.lerp(rT, lerpK);
        if (pBlk) pBlk.position.lerp(bT, lerpK);

        const dmm = sol.nodes[probeRed] - sol.nodes[probeBlack];
        return {
          metrics: [
            { label: 'جهد المجسّين', val: dmm.toFixed(2), unit: 'V', accent: true },
            { label: 'التيار الكلي', val: sol.iTotal_mA.toFixed(1), unit: 'mA' },
            { label: 'القدرة الكلية', val: sol.power_mW.toFixed(0), unit: 'mW' }
          ],
          scopeVal: dmm / 12
        };
      };
    }

    // --------------------------------------------------------- CH 28: Magnetic Fields (Helmholtz)
    if (ch === 28) {
      const bulb = modelRoot.getObjectByName('CathodeBulb');
      if (bulb && bulb.isMesh && bulb.material) {
        bulb.material.transparent = true;
        bulb.material.opacity = 0.26;
        bulb.material.roughness = 0.06;
        bulb.material.depthWrite = false;
      }
      const cy = 0.36;
      const eHead = new THREE.Mesh(new THREE.SphereGeometry(0.017, 18, 14), matAcid);
      const beamMat = new THREE.LineBasicMaterial({ color: 0xf2ff00 });
      const beamGeo = new THREE.BufferGeometry();
      const beamLine = new THREE.Line(beamGeo, beamMat);
      const beamLight = new THREE.PointLight(0xf2ff00, 1.2, 0.6);
      g.add(eHead, beamLine, beamLight);

      return () => {
        const B = state.bmag * 1e-3;
        const vp = state.vperp * 1e6;
        const vpar = state.vpar * 1e6;
        const rPhys = (M_E * vp) / (E_CHG * B);
        const visR = clamp(rPhys * 12.5, 0.042, 0.145);
        const pts = [];
        const steps = 140;
        const turns = 2.6;
        for (let k = 0; k <= steps; k++) {
          const u = k / steps;
          const ang = u * turns * Math.PI * 2;
          const yy = cy - 0.11 + u * (0.06 + 0.18 * (vpar / 1.2e6));
          pts.push(new THREE.Vector3(Math.cos(ang) * visR, yy, Math.sin(ang) * visR));
        }
        beamGeo.setFromPoints(pts);
        const idx = Math.floor(((simTime * 0.45) % 1) * steps);
        eHead.position.copy(pts[idx]);
        beamLight.position.copy(pts[idx]);
        const F_fN = E_CHG * vp * B * 1e15;
        return {
          metrics: [
            { label: 'نصف قطر المسار r', val: (rPhys * 100).toFixed(2), unit: 'cm', accent: true },
            { label: 'شدة المجال B', val: state.bmag.toFixed(1), unit: 'mT' },
            { label: 'قوة لورنتز F', val: F_fN.toFixed(2), unit: 'fN' }
          ],
          scopeVal: Math.sin(simTime * 3.5) * (visR / 0.145)
        };
      };
    }

    // --------------------------------------------------------- CH 29: Sources of Magnetic Field
    if (ch === 29) {
      const stageDisc = modelRoot.getObjectByName('CompassStage');
      if (stageDisc && stageDisc.isMesh && stageDisc.material) {
        stageDisc.material.transparent = true;
        stageDisc.material.opacity = 0.36;
      }
      const solTube = modelRoot.getObjectByName('SolenoidTube');
      if (solTube && solTube.isMesh && solTube.material) {
        solTube.material.transparent = true;
        solTube.material.opacity = 0.30;
      }
      const rings = [];
      for (const rr of [0.105, 0.185, 0.265]) {
        const rm = new THREE.MeshStandardMaterial({ color: 0x9d8df1, emissive: 0x9d8df1, emissiveIntensity: 1.1 });
        const ring = new THREE.Mesh(new THREE.TorusGeometry(rr, 0.0055, 10, 56), rm);
        ring.rotation.x = Math.PI / 2;
        ring.position.set(-0.30, 0.36, 0);
        g.add(ring); rings.push(ring);
      }
      const needles = [];
      for (let k = 0; k < 8; k++) {
        const nd = modelRoot.getObjectByName(`CompassNeedle_${k}`);
        if (nd) needles.push({ obj: nd, th: (k / 8) * Math.PI * 2 });
      }
      // Axial solenoid B-field glowing core & directional vector arrow (reacts live to n and I!)
      const solBeamMat = new THREE.MeshStandardMaterial({ color: 0xf2ff00, emissive: 0xf2ff00, emissiveIntensity: 1.0, transparent: true, opacity: 0.55 });
      const solBeam = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.44, 16), solBeamMat);
      solBeam.rotation.z = Math.PI / 2;
      solBeam.position.set(0.32, 0.24, 0);
      const solArrow = createArrowMesh(0xf2ff00);
      solArrow.position.set(0.32, 0.24, 0);
      g.add(solBeam, solArrow);

      return () => {
        const I = state.curr;
        const bWire_uT = (MU_0 * I / (2 * Math.PI * 0.05)) * 1e6;
        const bSol_mT = (MU_0 * state.turns * I) * 1e3;
        const intensity = clamp(Math.abs(I) / 10, 0.05, 1);
        const solInt = clamp(Math.abs(bSol_mT) / 8.0, 0.04, 1.2);
        solBeam.visible = Math.abs(I) > 0.1;
        solArrow.visible = Math.abs(I) > 0.1;
        solBeamMat.emissiveIntensity = 0.3 + 2.4 * solInt;
        solBeamMat.opacity = clamp(0.18 + 0.65 * solInt, 0.15, 0.85);
        const dirS = I >= 0 ? 1 : -1;
        solArrow.rotation.z = dirS > 0 ? -Math.PI / 2 : Math.PI / 2;
        solArrow.position.x = 0.32 - dirS * 0.18;
        solArrow.scale.set(0.18, 0.24 + 0.18 * solInt, 0.18);
        for (const r of rings) {
          r.material.emissiveIntensity = 0.12 + 1.8 * intensity;
          r.rotation.z += 0.022 * Math.sign(I || 1) * intensity;
        }
        for (const n of needles) {
          const bx = -Math.sin(n.th) * bWire_uT + 22;
          const by = Math.cos(n.th) * bWire_uT;
          n.obj.rotation.y = Math.atan2(by, bx);
        }
        return {
          metrics: [
            { label: 'مجال السلك المستقيم', val: bWire_uT.toFixed(1), unit: 'µT', accent: true },
            { label: 'مجال الملف اللولبي', val: bSol_mT.toFixed(2), unit: 'mT' },
            { label: 'شدة التيار I', val: I.toFixed(1), unit: 'A' }
          ],
          scopeVal: bWire_uT / 45
        };
      };
    }

    // --------------------------------------------------------- CH 30: Faraday's Law
    if (ch === 30) {
      const magnet = modelRoot.getObjectByName('BarMagnet');
      const fLed = modelRoot.getObjectByName('FaradayLED');
      const ledLight = new THREE.PointLight(0xffe820, 0.4, 0.8);
      ledLight.position.set(0.36, 0.22, 0.15);
      g.add(ledLight);

      return () => {
        const w = 2 * Math.PI * state.freq;
        const amp = 0.30;
        const x = amp * Math.sin(w * simTime);
        const v = amp * w * Math.cos(w * simTime);
        if (magnet) magnet.position.x = x;
        const sigma = 0.11;
        const denom = 1 + (x / sigma) ** 2;
        const phi = 0.12 * Math.PI * 0.04 * 0.04 * (denom ** -1.5);
        const dphiDt = 0.12 * Math.PI * 0.04 * 0.04 * (-3 * x / (sigma * sigma)) * (denom ** -2.5) * v;
        const emf = -state.nturns * dphiDt;
        const glow = clamp((Math.abs(emf) / 4.2) ** 0.85, 0, 1);
        setGroupEmissive(fLed, 0xffe81a, 0.15 + 5.5 * glow);
        ledLight.intensity = glow * 2.4;
        return {
          metrics: [
            { label: 'القوة الدافعة المستحثة', val: emf.toFixed(2), unit: 'V', accent: true },
            { label: 'التدفق المغناطيسي Φ', val: (phi * 1e6).toFixed(1), unit: 'µWb' },
            { label: 'سطوع المصباح', val: Math.round(glow * 100) + '%', unit: '' }
          ],
          scopeVal: emf / 5.0
        };
      };
    }

    // --------------------------------------------------------- CH 31: Inductance & Back-EMF Arc
    if (ch === 31) {
      const pivot = modelRoot.getObjectByName('KnifeBladePivot');
      const arcMat = new THREE.LineBasicMaterial({ color: 0x7ef2ff });
      const arcGeo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]);
      const arcLine = new THREE.Line(arcGeo, arcMat);
      const arcCoreMat = new THREE.LineBasicMaterial({ color: 0xffffff });
      const arcCoreGeo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]);
      const arcCore = new THREE.Line(arcCoreGeo, arcCoreMat);
      const sparkMat = new THREE.MeshBasicMaterial({ color: 0xc8f9ff, transparent: true, opacity: 0.9 });
      const sparkBall = new THREE.Mesh(new THREE.SphereGeometry(0.032, 14, 12), sparkMat);
      sparkBall.visible = false;
      const arcGlow = new THREE.PointLight(0x70e8ff, 0, 2.2);
      arcGlow.position.set(0.41, 0.22, -0.02);
      g.add(arcLine, arcCore, sparkBall, arcGlow);

      return dt => {
        const L = state.ind, R = 6.0;
        let vL = 0, arc = 0;
        const isOpen = switchOpenedAt >= 0 && simTime >= switchOpenedAt;
        if (!isOpen) {
          rlCurrent += ((state.vsrc - R * rlCurrent) / L) * dt;
          vL = state.vsrc - R * rlCurrent;
          if (pivot) pivot.rotation.z = 0;
        } else {
          const gapT = simTime - switchOpenedAt;
          const ang = clamp(gapT / 0.35, 0, 1) * 0.72;
          if (pivot) pivot.rotation.z = ang;
          const rGap = 45 + 2400 * (gapT ** 1.4);
          const iPrev = rlCurrent;
          rlCurrent = rlCurrent / (1 + dt * (R + rGap) / L);
          vL = -L * (rlCurrent - iPrev) / Math.max(dt, 1e-4);
          const physArc = clamp((Math.abs(rlCurrent * rGap) - 35) / 320, 0, 1);
          const visDecay = clamp(1 - gapT / 0.75, 0, 1);
          arc = Math.max(physArc, visDecay * 0.9 * clamp(state.ind * state.vsrc / 14, 0.4, 1));
        }

        arcLine.visible = arc > 0.04;
        arcCore.visible = arc > 0.04;
        sparkBall.visible = arc > 0.08;
        arcGlow.intensity = arc * 8.0;
        if (arcLine.visible) {
          const ang = pivot ? pivot.rotation.z : 0.45;
          const pStart = new THREE.Vector3(0.12 + 0.30 * Math.cos(ang), 0.155 + 0.30 * Math.sin(ang), -0.02);
          const pEnd = new THREE.Vector3(0.42, 0.160, -0.02);
          const pts = [], ptsCore = [];
          for (let k = 0; k <= 8; k++) {
            const u = k / 8;
            const p = pStart.clone().lerp(pEnd, u);
            const c = p.clone();
            if (k > 0 && k < 8) {
              p.x += (Math.random() - 0.5) * 0.045;
              p.y += (Math.random() - 0.5) * 0.06 + 0.03 * Math.sin(u * Math.PI);
              p.z += (Math.random() - 0.5) * 0.045;
              c.x += (Math.random() - 0.5) * 0.02;
              c.y += (Math.random() - 0.5) * 0.03 + 0.02 * Math.sin(u * Math.PI);
              c.z += (Math.random() - 0.5) * 0.02;
            }
            pts.push(p); ptsCore.push(c);
          }
          arcGeo.setFromPoints(pts);
          arcCoreGeo.setFromPoints(ptsCore);
          sparkBall.position.copy(pStart.clone().lerp(pEnd, 0.5));
          sparkBall.scale.setScalar(0.5 + arc * 0.85);
          sparkMat.opacity = clamp(arc, 0, 0.92);
        }

        return {
          metrics: [
            { label: 'القوة الدافعة العكسية', val: vL.toFixed(0), unit: 'V', accent: true },
            { label: 'شدة التيار I', val: rlCurrent.toFixed(2), unit: 'A' },
            { label: 'الطاقة المغناطيسية', val: (0.5 * L * rlCurrent * rlCurrent).toFixed(2), unit: 'J' }
          ],
          alert: arc > 0.12 ? '⚡ شرارة القوة الدافعة العكسية' : '',
          scopeVal: clamp(vL / 450, -1, 1)
        };
      };
    }

    // --------------------------------------------------------- CH 32: AC & RLC Resonance (Real RLC Breadboard!)
    const resLed = modelRoot.getObjectByName('ResonanceLED');
    const ledLight = new THREE.PointLight(0xff4c1a, 0.6, 0.85);
    ledLight.position.set(3.3 * 0.095, 0.14, -0.9 * 0.095);
    g.add(ledLight);

    return () => {
      const f = state.freq, R = state.rval, L = state.lval * 1e-3, C = 100e-6;
      const w = 2 * Math.PI * f;
      const XL = w * L, XC = 1 / (w * C);
      const Z = Math.hypot(R, XL - XC);
      const f0 = 1 / (2 * Math.PI * Math.sqrt(L * C));
      const iRms = 12 / Z;
      const glow = clamp(iRms / (12 / R), 0, 1);
      setGroupEmissive(resLed, 0xff3b10, 0.25 + 5.5 * glow);
      ledLight.intensity = 0.2 + 2.5 * glow;
      const wave = glow * Math.sin(simTime * (2 + f / 18));
      return {
        metrics: [
          { label: 'المعاوقة الكلية Z', val: Z.toFixed(1), unit: 'Ω', accent: true },
          { label: 'التيار الفعّال', val: (iRms * 1000).toFixed(0), unit: 'mA' },
          { label: 'تردد الرنين f₀', val: f0.toFixed(1), unit: 'Hz' }
        ],
        alert: Math.abs(f - f0) < 2.5 ? '★ عند ذروة الرنين الكهربائي' : '',
        scopeVal: wave
      };
    };
  }

  function drawScope(val) {
    scopeHistory.push(clamp(val, -1.1, 1.1));
    if (scopeHistory.length > 140) scopeHistory.shift();
    const W = scopeCanvas.width, H = scopeCanvas.height;
    sctx.clearRect(0, 0, W, H);
    sctx.strokeStyle = 'rgba(181,168,255,0.14)';
    sctx.lineWidth = 1;
    for (let i = 1; i < 6; i++) {
      const x = (W / 6) * i;
      sctx.beginPath(); sctx.moveTo(x, 0); sctx.lineTo(x, H); sctx.stroke();
    }
    sctx.beginPath(); sctx.moveTo(0, H / 2); sctx.lineTo(W, H / 2); sctx.stroke();

    if (scopeHistory.length > 1) {
      sctx.strokeStyle = '#f2ff00';
      sctx.lineWidth = 2.2;
      sctx.beginPath();
      scopeHistory.forEach((v, i) => {
        const x = (i / 139) * W;
        const y = H / 2 - v * (H * 0.40);
        if (i === 0) sctx.moveTo(x, y); else sctx.lineTo(x, y);
      });
      sctx.stroke();
    }
  }

  async function selectChapter(ch) {
    currentCh = ch;
    const serial = ++loadSerial;
    const meta = CHAPTERS.find(c => c.ch === ch) || CHAPTERS[0];
    target.querySelectorAll('.lab3d-tab').forEach(b => b.setAttribute('aria-selected', String(+b.dataset.ch === ch)));
    target.querySelector('#l3dNum').textContent = `CH ${ch}`;
    target.querySelector('#l3dTag').textContent = meta.ar;
    target.querySelector('#l3dTitle').textContent = `الفصل ${ch} · ${meta.ar}`;
    target.querySelector('#l3dEnSub').textContent = meta.en;
    renderFormulaKaTeX(target.querySelector('#l3dFormulaBox'), meta.tex);
    target.querySelector('#l3dDesc').textContent = meta.desc;

    card.classList.remove('show-render');
    target.querySelector('#mode3D').setAttribute('aria-pressed', 'true');
    target.querySelector('#modeCycles').setAttribute('aria-pressed', 'false');
    renderImg.src = `lab3d/renders/ch${ch}_hero.png?v=4`;

    const ctrlHost = target.querySelector('#l3dControls');
    ctrlHost.innerHTML = '';
    for (const c of meta.controls) {
      state[c.id] = c.val;
      const row = document.createElement('label');
      row.className = 'lab3d-slider-row';
      row.innerHTML = `<div class="lab3d-slider-head"><span>${c.label}</span><output>${c.val} ${c.unit}</output></div><input type="range" min="${c.min}" max="${c.max}" step="${c.step}" value="${c.val}">`;
      const inp = row.querySelector('input'), out = row.querySelector('output');
      inp.oninput = () => { state[c.id] = +inp.value; out.textContent = `${inp.value} ${c.unit}`; };
      ctrlHost.appendChild(row);
    }

    if (meta.probes) {
      const nodes = [
        ['VCC', 'VCC (+9V)'],
        ['N2_LED1', 'عقدة LED₁'],
        ['N3_SPLIT', 'عقدة التفرّع'],
        ['GND', 'GND (0V)']
      ];
      const pr = document.createElement('div');
      pr.className = 'lab3d-select-row';
      pr.innerHTML = `<span>مجسّ الملتيميتر (أحمر / أسود)</span><div><select id="pRed">${nodes.map(([v, l]) => `<option value="${v}" ${v === probeRed ? 'selected' : ''}>${l}</option>`).join('')}</select> <select id="pBlk">${nodes.map(([v, l]) => `<option value="${v}" ${v === probeBlack ? 'selected' : ''}>${l}</option>`).join('')}</select></div>`;
      pr.querySelector('#pRed').onchange = e => { probeRed = e.target.value; };
      pr.querySelector('#pBlk').onchange = e => { probeBlack = e.target.value; };
      ctrlHost.appendChild(pr);
    }

    const actHost = target.querySelector('#l3dActions');
    actHost.innerHTML = `<button type="button" class="lab3d-btn primary" id="l3dPlay">${playing ? 'إيقاف مؤقت' : 'تشغيل'}</button><button type="button" class="lab3d-btn" id="l3dReset">إعادة ضبط</button>`;
    if (meta.switchAction) {
      actHost.insertAdjacentHTML('beforeend', `<button type="button" class="lab3d-btn danger" id="l3dTrip">⚡ افتح المفتاح فجأة</button>`);
      const tripBtn = actHost.querySelector('#l3dTrip');
      tripBtn.onclick = () => {
        if (switchOpenedAt < 0) {
          switchOpenedAt = simTime;
          tripBtn.textContent = '🔌 أغلق المفتاح لإعادة الشحن';
        } else {
          switchOpenedAt = -1;
          rlCurrent = 0;
          tripBtn.textContent = '⚡ افتح المفتاح فجأة';
        }
      };
    }
    actHost.querySelector('#l3dPlay').onclick = e => {
      playing = !playing;
      e.currentTarget.textContent = playing ? 'إيقاف مؤقت' : 'تشغيل';
    };
    actHost.querySelector('#l3dReset').onclick = () => selectChapter(currentCh);

    // Load sculpted Blender 4.2 PBR hardware GLB cleanly
    clearStage();
    sceneHandle = null;
    scopeHistory = [];
    simTime = 0;
    switchOpenedAt = -1;
    rlCurrent = 0;
    ch24Ball = { x: -0.18, z: 0.14, vx: 0.06, vz: 0.02 };
    loadingEl.classList.add('visible');

    try {
      const modelRoot = await loadChapterGLB(ch);
      if (serial !== loadSerial || !target.isConnected) return;
      loadingEl.classList.remove('visible');
      sceneHandle = bindChapterRig(ch, modelRoot);
    } catch (err) {
      console.error('Failed to load GLB for CH', ch, err);
      if (serial === loadSerial) loadingEl.textContent = 'تعذر تحميل النموذج ثلاثي الأبعاد';
    }
  }

  target.querySelectorAll('.lab3d-tab').forEach(b => b.onclick = () => selectChapter(+b.dataset.ch));
  target.querySelector('#mode3D').onclick = () => {
    card.classList.remove('show-render');
    target.querySelector('#mode3D').setAttribute('aria-pressed', 'true');
    target.querySelector('#modeCycles').setAttribute('aria-pressed', 'false');
  };
  target.querySelector('#modeCycles').onclick = () => {
    card.classList.add('show-render');
    target.querySelector('#mode3D').setAttribute('aria-pressed', 'false');
    target.querySelector('#modeCycles').setAttribute('aria-pressed', 'true');
  };

  selectChapter(currentCh);

  let rafId = 0, lastTs = performance.now();
  let disposed = false;
  const dispose = () => {
    if (disposed) return;
    disposed = true;
    ++loadSerial;
    cancelAnimationFrame(rafId);
    ro.disconnect();
    clearStage();
    controls.dispose();
    envTex.dispose();
    pmrem.dispose();
    renderer.dispose();
    if (activeDispose === dispose) activeDispose = null;
  };

  function animate(ts) {
    if (disposed || !target.isConnected || !host.isConnected) {
      dispose();
      return;
    }
    rafId = requestAnimationFrame(animate);
    const dt = Math.min(0.05, (ts - lastTs) / 1000);
    lastTs = ts;
    if (playing) simTime += dt;

    if (sceneHandle) {
      const out = sceneHandle(playing ? dt : 0);
      if (out) {
        const mHost = target.querySelector('#l3dMetrics');
        const al = target.querySelector('#l3dAlert');
        const clk = target.querySelector('#l3dClock');
        if (!mHost || !al || !clk) { dispose(); return; }
        mHost.innerHTML = out.metrics.map(m => `<div class="lab3d-metric ${m.accent ? 'accent' : ''}"><small>${m.label}</small><strong>${m.val}<span>${m.unit}</span></strong></div>`).join('');
        al.textContent = out.alert || '';
        al.classList.toggle('visible', Boolean(out.alert));
        clk.textContent = `t = ${simTime.toFixed(2)} s`;
        if (playing && typeof out.scopeVal === 'number') drawScope(out.scopeVal);
      }
    }
    controls.update();
    renderer.render(scene, camera);
  }
  rafId = requestAnimationFrame(animate);
  activeDispose = dispose;
  return dispose;
}

window.mountLab3D = mountLab3D;
window.dispatchEvent(new CustomEvent('lab3d:ready'));

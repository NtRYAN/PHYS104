// Authentic Casio fx-991EX CLASSWIZ Scientific Calculator Engine for PHYS 104
// Supports SHIFT secondary functions, DEG/RAD, S<->D exact fractions/pi, ENG notation,
// M+/M-/MR memory, Replay D-Pad history/cursor, implicit multiplication, and PHYS 104 constants.

function initCasio991(modalEl, openTriggers = []) {
  if (!modalEl) return;

  const state = {
    expr: '',
    lastExpr: '',
    lastVal: null,
    ans: 0,
    mem: 0,
    deg: true,
    shift: false,
    alpha: false,
    sdMode: 'dec', // 'dec' | 'exact'
    engMode: false,
    constOpen: false,
    history: [],
    histIdx: -1
  };

  const els = {
    indS: modalEl.querySelector('#c991IndS'),
    indA: modalEl.querySelector('#c991IndA'),
    indM: modalEl.querySelector('#c991IndM'),
    indAngle: modalEl.querySelector('#c991IndAngle'),
    indExact: modalEl.querySelector('#c991IndExact'),
    exprInput: modalEl.querySelector('#c991ExprInput'),
    prevExpr: modalEl.querySelector('#c991PrevExpr'),
    result: modalEl.querySelector('#c991Result'),
    constBar: modalEl.querySelector('#c991ConstBar'),
    copyBtn: modalEl.querySelector('#c991CopyBtn'),
    closeBtn: modalEl.querySelector('#closeCalcModal'),
    body: modalEl.querySelector('#c991Body')
  };

  function factorial(n) {
    if (!Number.isFinite(n) || n < 0 || n > 170 || Math.floor(n) !== n) {
      throw new Error('Math ERROR');
    }
    let r = 1;
    for (let i = 2; i <= n; i++) r *= i;
    return r;
  }

  function nCr(n, r) {
    if (r < 0 || r > n || Math.floor(n) !== n || Math.floor(r) !== r) throw new Error('Math ERROR');
    return factorial(n) / (factorial(r) * factorial(n - r));
  }

  function nPr(n, r) {
    if (r < 0 || r > n || Math.floor(n) !== n || Math.floor(r) !== r) throw new Error('Math ERROR');
    return factorial(n) / factorial(n - r);
  }

  function evaluateExpression(raw) {
    const toRad = (x) => (state.deg ? (x * Math.PI) / 180 : x);
    const fromRad = (x) => (state.deg ? (x * 180) / Math.PI : x);

    const scope = {
      sin: (x) => Math.sin(toRad(x)),
      cos: (x) => Math.cos(toRad(x)),
      tan: (x) => Math.tan(toRad(x)),
      asin: (x) => fromRad(Math.asin(x)),
      acos: (x) => fromRad(Math.acos(x)),
      atan: (x) => fromRad(Math.atan(x)),
      sinh: Math.sinh,
      cosh: Math.cosh,
      tanh: Math.tanh,
      sqrt: Math.sqrt,
      cbrt: Math.cbrt,
      abs: Math.abs,
      log: Math.log10,
      ln: Math.log,
      exp: Math.exp,
      fact: factorial,
      nCr,
      nPr,
      Pol: (x, y) => Math.hypot(x, y),
      Rec: (r, th) => r * Math.cos(toRad(th)),
      pi: Math.PI,
      E_CONST: Math.E,
      g: 9.8,
      Ans: state.ans,
      M: state.mem
    };

    let expr = String(raw || '').trim();
    if (!expr) return 0;

    // Normalize display symbols to JS math (inverse trig BEFORE generic ⁻¹!)
    expr = expr
      .replace(/sin⁻¹\(/g, 'asin(')
      .replace(/cos⁻¹\(/g, 'acos(')
      .replace(/tan⁻¹\(/g, 'atan(')
      .replace(/×10\^/g, '*10^')
      .replace(/×/g, '*')
      .replace(/÷/g, '/')
      .replace(/−/g, '-')
      .replace(/π/g, 'pi')
      .replace(/²/g, '^2')
      .replace(/³/g, '^3')
      .replace(/⁻¹/g, '^(-1)')
      .replace(/√\(/g, 'sqrt(')
      .replace(/∛\(/g, 'cbrt(')
      .replace(/√([0-9.]+)/g, 'sqrt($1)')
      .replace(/10\^\(/g, '10^(')
      .replace(/e\^\(/g, 'exp(')
      .replace(/\bANS\b/gi, 'Ans')
      .replace(/(?<![A-Za-z0-9_])e(?![A-Za-z0-9_+\-0-9])/g, 'E_CONST');

    // Handle postfix factorial like 5! or (3+2)!
    expr = expr.replace(/(\d+(?:\.\d+)?|\([^()]+\))!/g, 'fact($1)');

    // Implicit multiplication: 2pi, 3sin(30), 2(3+4), )(, pi(2), Ans(2)
    expr = expr
      .replace(/(\d|\)|pi|Ans|E_CONST|M)\s*(?=(?:asin|acos|atan|sinh|cosh|tanh|sin|cos|tan|sqrt|cbrt|abs|log|ln|exp|Pol|Rec|pi|Ans|E_CONST|\())/g, '$1*')
      .replace(/(\)|pi|Ans|E_CONST)\s*(\d)/g, '$1*$2');

    // Power operator
    expr = expr.replace(/\^/g, '**');

    // Validate safe tokens only
    const stripped = expr.replace(
      /\b(asin|acos|atan|sinh|cosh|tanh|sin|cos|tan|sqrt|cbrt|abs|log|ln|exp|fact|nCr|nPr|Pol|Rec|pi|E_CONST|Ans|g|M)\b/g,
      ''
    );
    if (/[^0-9+\-*/().,eE\s]/.test(stripped)) {
      throw new Error('Syntax ERROR');
    }

    // Auto-close missing trailing parentheses
    const opens = (expr.match(/\(/g) || []).length;
    const closes = (expr.match(/\)/g) || []).length;
    if (opens > closes) expr += ')'.repeat(opens - closes);

    const fn = new Function(...Object.keys(scope), `"use strict"; return (${expr});`);
    const val = fn(...Object.values(scope));
    if (typeof val !== 'number' || !Number.isFinite(val)) {
      throw new Error('Math ERROR');
    }
    return val;
  }

  function toExactString(val) {
    if (!Number.isFinite(val)) return 'Math ERROR';
    if (val === 0) return '0';
    if (Number.isInteger(val)) return String(val);

    // Check simple multiples of pi (p/q * pi)
    const piRatio = val / Math.PI;
    for (let q = 1; q <= 24; q++) {
      const p = Math.round(piRatio * q);
      if (p !== 0 && Math.abs(piRatio - p / q) < 1e-7) {
        const sign = p < 0 ? '−' : '';
        const ap = Math.abs(p);
        if (q === 1) return `${sign}${ap === 1 ? '' : ap}π`;
        return `${sign}${ap === 1 ? '' : ap}π / ${q}`;
      }
    }

    // Check simple sqrt forms (p*sqrt(k)/q) for k in [2,3,5,6]
    for (const k of [2, 3, 5]) {
      const r = val / Math.sqrt(k);
      for (let q = 1; q <= 12; q++) {
        const p = Math.round(r * q);
        if (p !== 0 && Math.abs(r - p / q) < 1e-7) {
          const sign = p < 0 ? '−' : '';
          const ap = Math.abs(p);
          if (q === 1) return `${sign}${ap === 1 ? '' : ap}√${k}`;
          return `${sign}${ap === 1 ? '' : ap}√${k} / ${q}`;
        }
      }
    }

    // Continued fraction rational approximation (max denominator 1000)
    const sign = val < 0 ? '−' : '';
    const x = Math.abs(val);
    let h1 = 1, h2 = 0, k1 = 0, k2 = 1;
    let b = x;
    for (let i = 0; i < 15; i++) {
      const a = Math.floor(b);
      const h = a * h1 + h2;
      const k = a * k1 + k2;
      if (k > 1000) break;
      h2 = h1; h1 = h;
      k2 = k1; k1 = k;
      if (Math.abs(x - h1 / k1) < 1e-8) break;
      const rem = b - a;
      if (rem < 1e-12) break;
      b = 1 / rem;
    }
    if (k1 > 1 && Math.abs(x - h1 / k1) < 1e-7) {
      return `${sign}${h1} / ${k1}`;
    }
    return formatDecimal(val);
  }

  function formatEngineering(val) {
    if (val === 0) return '0';
    const exp = Math.floor(Math.log10(Math.abs(val)) / 3) * 3;
    const mant = val / Math.pow(10, exp);
    const mStr = Number(mant.toPrecision(8)).toString();
    if (exp === 0) return mStr;
    return `${mStr} ×10^${exp}`;
  }

  function formatDecimal(val) {
    if (val === 0) return '0';
    const abs = Math.abs(val);
    if (abs >= 1e10 || abs < 1e-5) {
      const [m, e] = val.toExponential(6).split('e');
      const mClean = parseFloat(m).toString();
      const eClean = parseInt(e, 10);
      return `${mClean} ×10^${eClean}`;
    }
    return Number(val.toPrecision(10)).toString();
  }

  function updateIndicators() {
    if (els.indS) els.indS.classList.toggle('on', state.shift);
    if (els.indA) els.indA.classList.toggle('on', state.alpha);
    if (els.indM) els.indM.classList.toggle('on', state.mem !== 0);
    if (els.indAngle) els.indAngle.textContent = state.deg ? 'D' : 'R';
    if (els.indExact) els.indExact.textContent = state.engMode ? 'ENG' : (state.sdMode === 'exact' ? 'Math▲' : 'Dec');
    if (els.body) {
      els.body.classList.toggle('shift-active', state.shift);
      els.body.classList.toggle('alpha-active', state.alpha);
    }
    if (els.constBar) {
      els.constBar.classList.toggle('open', state.constOpen);
    }
  }

  function renderDisplay(errorText = null) {
    updateIndicators();
    if (els.exprInput && els.exprInput.value !== state.expr) {
      els.exprInput.value = state.expr;
    }
    if (els.prevExpr) {
      els.prevExpr.textContent = state.lastExpr || '\u00A0';
    }
    if (els.result) {
      if (errorText) {
        els.result.textContent = errorText;
        els.result.classList.add('is-err');
      } else {
        els.result.classList.remove('is-err');
        if (state.lastVal === null) {
          els.result.textContent = '0';
        } else if (state.engMode) {
          els.result.textContent = formatEngineering(state.lastVal);
        } else if (state.sdMode === 'exact') {
          els.result.textContent = toExactString(state.lastVal);
        } else {
          els.result.textContent = formatDecimal(state.lastVal);
        }
      }
    }
  }

  function insertText(txt) {
    const inp = els.exprInput;
    if (!inp) {
      state.expr += txt;
      renderDisplay();
      return;
    }
    const start = inp.selectionStart ?? state.expr.length;
    const end = inp.selectionEnd ?? state.expr.length;
    // If starting fresh with an operator after an evaluation, prepend Ans automatically like real Casio!
    if (state.expr === '' && state.lastVal !== null && /^[+\-×÷^²³]/.test(txt)) {
      state.expr = 'Ans' + txt;
      inp.value = state.expr;
      inp.setSelectionRange(state.expr.length, state.expr.length);
    } else {
      state.expr = state.expr.slice(0, start) + txt + state.expr.slice(end);
      inp.value = state.expr;
      const newPos = start + txt.length;
      inp.setSelectionRange(newPos, newPos);
    }
    state.shift = false;
    state.alpha = false;
    renderDisplay();
    inp.focus();
  }

  function deleteChar() {
    const inp = els.exprInput;
    if (!state.expr) return;
    const start = inp ? (inp.selectionStart ?? state.expr.length) : state.expr.length;
    const end = inp ? (inp.selectionEnd ?? state.expr.length) : state.expr.length;
    if (start !== end) {
      state.expr = state.expr.slice(0, start) + state.expr.slice(end);
      if (inp) { inp.value = state.expr; inp.setSelectionRange(start, start); }
    } else if (start > 0) {
      state.expr = state.expr.slice(0, start - 1) + state.expr.slice(start);
      if (inp) { inp.value = state.expr; inp.setSelectionRange(start - 1, start - 1); }
    }
    renderDisplay();
    inp?.focus();
  }

  function allClear() {
    state.expr = '';
    state.lastExpr = '';
    state.lastVal = null;
    state.shift = false;
    state.alpha = false;
    state.sdMode = 'dec';
    state.engMode = false;
    state.histIdx = -1;
    renderDisplay();
    els.exprInput?.focus();
  }

  function evaluateNow() {
    const raw = (els.exprInput?.value ?? state.expr).trim();
    if (!raw) return;
    try {
      const val = evaluateExpression(raw);
      state.ans = val;
      state.lastVal = val;
      state.lastExpr = raw;
      state.sdMode = 'dec';
      state.engMode = false;
      state.history.unshift({ expr: raw, val });
      if (state.history.length > 25) state.history.pop();
      state.histIdx = -1;
      state.expr = '';
      renderDisplay();
    } catch (err) {
      renderDisplay(err.message || 'Syntax ERROR');
    }
  }

  function moveCursor(delta) {
    const inp = els.exprInput;
    if (!inp) return;
    if (!state.expr && state.lastExpr) {
      state.expr = state.lastExpr;
      inp.value = state.expr;
      const p = delta < 0 ? state.expr.length : 0;
      inp.setSelectionRange(p, p);
      renderDisplay();
      inp.focus();
      return;
    }
    const pos = Math.max(0, Math.min(state.expr.length, (inp.selectionStart ?? state.expr.length) + delta));
    inp.setSelectionRange(pos, pos);
    inp.focus();
  }

  function replayHistory(dir) {
    if (!state.history.length) return;
    if (dir === 'up') {
      state.histIdx = Math.min(state.history.length - 1, state.histIdx + 1);
    } else {
      state.histIdx = Math.max(-1, state.histIdx - 1);
    }
    if (state.histIdx === -1) {
      state.expr = '';
      state.lastExpr = '';
      state.lastVal = null;
    } else {
      const item = state.history[state.histIdx];
      state.expr = item.expr;
      state.lastExpr = item.expr;
      state.lastVal = item.val;
    }
    renderDisplay();
    els.exprInput?.focus();
  }

  // Handle key button clicks
  modalEl.addEventListener('click', (e) => {
    if (e.target === modalEl) {
      modalEl.classList.add('hidden');
      return;
    }
    const btn = e.target.closest('[data-c991-act], [data-c991-ins], [data-c991-const]');
    if (!btn) return;

    if (btn.dataset.c991Const !== undefined) {
      insertText(btn.dataset.c991Const);
      return;
    }

    const act = btn.dataset.c991Act;
    if (act) {
      if (act === 'shift') {
        state.shift = !state.shift;
        if (state.shift) state.alpha = false;
        renderDisplay();
        return;
      }
      if (act === 'alpha') {
        state.alpha = !state.alpha;
        if (state.alpha) state.shift = false;
        renderDisplay();
        return;
      }
      if (act === 'angle') {
        state.deg = !state.deg;
        state.shift = false;
        renderDisplay();
        return;
      }
      if (act === 'const') {
        state.constOpen = !state.constOpen;
        state.shift = false;
        renderDisplay();
        return;
      }
      if (act === 'ac') { allClear(); return; }
      if (act === 'del') { deleteChar(); return; }
      if (act === 'eval') { evaluateNow(); return; }
      if (act === 'sd') {
        if (state.lastVal !== null) {
          state.engMode = false;
          state.sdMode = state.sdMode === 'dec' ? 'exact' : 'dec';
          renderDisplay();
        }
        return;
      }
      if (act === 'eng') {
        if (state.lastVal !== null) {
          state.engMode = !state.engMode;
          renderDisplay();
        }
        return;
      }
      if (act === 'mplus') {
        const v = state.expr ? (() => { try { return evaluateExpression(state.expr); } catch { return state.lastVal || 0; } })() : (state.lastVal || 0);
        if (state.shift) {
          state.mem -= v;
        } else {
          state.mem += v;
        }
        state.shift = false;
        renderDisplay();
        return;
      }
      if (act === 'mr') {
        if (state.shift) {
          state.mem = 0;
          state.shift = false;
          renderDisplay();
        } else {
          insertText('M');
        }
        return;
      }
      if (act === 'up') { replayHistory('up'); return; }
      if (act === 'down') { replayHistory('down'); return; }
      if (act === 'left') { moveCursor(-1); return; }
      if (act === 'right') { moveCursor(1); return; }
      if (act === 'copy') {
        const txt = els.result?.textContent || '0';
        navigator.clipboard?.writeText(txt).catch(() => {});
        if (els.copyBtn) {
          const prev = els.copyBtn.textContent;
          els.copyBtn.textContent = '✓ تم النسخ';
          setTimeout(() => { els.copyBtn.textContent = prev; }, 1200);
        }
        return;
      }
    }

    const ins = state.shift && btn.dataset.c991Shift ? btn.dataset.c991Shift : btn.dataset.c991Ins;
    if (ins !== undefined) {
      insertText(ins);
    }
  });

  els.exprInput?.addEventListener('input', (e) => {
    state.expr = e.target.value;
  });

  els.exprInput?.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      evaluateNow();
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      replayHistory('up');
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      replayHistory('down');
    }
  });

  els.closeBtn?.addEventListener('click', () => modalEl.classList.add('hidden'));

  const openModal = () => {
    modalEl.classList.remove('hidden');
    renderDisplay();
    setTimeout(() => els.exprInput?.focus(), 40);
  };

  openTriggers.forEach((el) => el?.addEventListener('click', openModal));

  renderDisplay();
  return { open: openModal };
}

// CollaNote / PencilKit-grade Dual-Layer Ink Engine for PHYS 104 Exam Simulator
// Zero-lag 120Hz/240Hz Apple Pencil architecture:
//   - Layer 1 (#spCanvas): committed ink bitmap (never redrawn while writing!)
//   - Layer 2 (#spLiveCanvas): live active stroke overlay (incremental O(1) segment draw)
//   - Cached bounding rect (zero layout thrash during pointermove)
//   - Safari iOS touchstart preventDefault + touch-action:none (eliminates WebKit stroke stutter)
//   - EMA pressure smoothing + Quadratic midpoint Bezier curves + desynchronized 2D context

const PREFS_KEY = 'phys104_sp_prefs_v1';
const NOTES_PREFIX = 'phys104_sp_note_v1::';

const PEN_COLORS = [
  { id: 'auto', label: 'أساسي', dark: '#f8fafc', light: '#0f172a' },
  { id: '#38bdf8', label: 'سماوي', dark: '#38bdf8', light: '#0284c7' },
  { id: '#facc15', label: 'أصفر', dark: '#facc15', light: '#ca8a04' },
  { id: '#34d399', label: 'أخضر', dark: '#34d399', light: '#059669' },
  { id: '#fb7185', label: 'وردي', dark: '#fb7185', light: '#e11d48' },
  { id: '#a78bfa', label: 'بنفسجي', dark: '#a78bfa', light: '#7c3aed' },
];

const PEN_SIZES = [
  { id: 's', label: 'رفيع', pen: 2.2, hl: 14, eraser: 14 },
  { id: 'm', label: 'متوسط', pen: 3.6, hl: 22, eraser: 24 },
  { id: 'l', label: 'سميك', pen: 6.0, hl: 32, eraser: 40 },
];

const PAPER_STYLES = [
  { id: 'grid', label: 'شبكة', icon: '⊞' },
  { id: 'dots', label: 'نقاط', icon: '⠿' },
  { id: 'lines', label: 'سطور', icon: '☰' },
  { id: 'blank', label: 'سادة', icon: '□' },
];

const memNotes = new Map();
const memRedo = new Map();
let saveTimer = null;

function loadPrefs() {
  try {
    const raw = localStorage.getItem(PREFS_KEY);
    if (raw) {
      const p = JSON.parse(raw);
      return {
        tool: ['pen', 'highlighter', 'eraser'].includes(p.tool) ? p.tool : 'pen',
        color: PEN_COLORS.some((c) => c.id === p.color) ? p.color : 'auto',
        size: PEN_SIZES.some((s) => s.id === p.size) ? p.size : 'm',
        paper: PAPER_STYLES.some((ps) => ps.id === p.paper) ? p.paper : 'grid',
        pencilOnly: Boolean(p.pencilOnly),
        expanded: Boolean(p.expanded),
        collapsed: Boolean(p.collapsed),
      };
    }
  } catch {}
  return {
    tool: 'pen',
    color: 'auto',
    size: 'm',
    paper: 'grid',
    pencilOnly: false,
    expanded: false,
    collapsed: false,
  };
}

let prefs = loadPrefs();

function savePrefs() {
  try {
    localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
  } catch {}
}

function getStrokeColor(colorId, isDark) {
  const found = PEN_COLORS.find((c) => c.id === colorId) || PEN_COLORS[0];
  return isDark ? found.dark : found.light;
}

function isDarkTheme() {
  return document.documentElement.getAttribute('data-theme') !== 'light';
}

function getStrokes(noteKey) {
  if (memNotes.has(noteKey)) return memNotes.get(noteKey);
  try {
    const raw = localStorage.getItem(NOTES_PREFIX + noteKey);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) {
        memNotes.set(noteKey, parsed);
        return parsed;
      }
    }
  } catch {}
  const empty = [];
  memNotes.set(noteKey, empty);
  return empty;
}

function persistStrokes(noteKey, strokes, immediate = false) {
  memNotes.set(noteKey, strokes);
  const doWrite = () => {
    try {
      if (!strokes.length) {
        localStorage.removeItem(NOTES_PREFIX + noteKey);
      } else {
        localStorage.setItem(NOTES_PREFIX + noteKey, JSON.stringify(strokes));
      }
    } catch {}
  };
  if (saveTimer) clearTimeout(saveTimer);
  if (immediate) doWrite();
  else saveTimer = setTimeout(doWrite, 180);
}

function getSizeSpec(sizeId) {
  return PEN_SIZES.find((s) => s.id === sizeId) || PEN_SIZES[1];
}

function widthForPoint(stroke, p) {
  if (stroke.tool !== 'pen' || !stroke.isPen) return stroke.baseWidth;
  const pressure = typeof p === 'number' && p > 0 ? p : 0.5;
  // Natural CollaNote/Apple Pencil taper curve (never drops to invisible 0)
  return Math.max(1.0, stroke.baseWidth * (0.48 + pressure * 1.05));
}

// Fast incremental segment renderer — O(1) per sample!
function drawSegment(ctx, stroke, x0, y0, x1, y1, x2, y2, p, dark) {
  ctx.save();
  ctx.lineCap = stroke.tool === 'highlighter' ? 'butt' : 'round';
  ctx.lineJoin = 'round';
  if (stroke.tool === 'eraser') {
    ctx.globalCompositeOperation = 'destination-out';
    ctx.strokeStyle = 'rgba(0,0,0,1)';
    ctx.globalAlpha = 1;
  } else if (stroke.tool === 'highlighter') {
    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = getStrokeColor(stroke.color, dark);
    ctx.globalAlpha = dark ? 0.28 : 0.34;
  } else {
    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = getStrokeColor(stroke.color, dark);
    ctx.globalAlpha = 1;
  }
  ctx.lineWidth = widthForPoint(stroke, p);
  ctx.beginPath();
  ctx.moveTo(x0, y0);
  ctx.quadraticCurveTo(x1, y1, x2, y2);
  ctx.stroke();
  ctx.restore();
}

function drawDot(ctx, stroke, x, y, p, dark) {
  ctx.save();
  if (stroke.tool === 'eraser') {
    ctx.globalCompositeOperation = 'destination-out';
    ctx.fillStyle = 'rgba(0,0,0,1)';
    ctx.globalAlpha = 1;
  } else if (stroke.tool === 'highlighter') {
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = getStrokeColor(stroke.color, dark);
    ctx.globalAlpha = dark ? 0.28 : 0.34;
  } else {
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = getStrokeColor(stroke.color, dark);
    ctx.globalAlpha = 1;
  }
  ctx.beginPath();
  ctx.arc(x, y, widthForPoint(stroke, p) * 0.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

// Full stroke renderer (used only for commit of highlighter, undo/redo, resize, load)
function drawFullStroke(ctx, stroke, dark) {
  const pts = stroke.points;
  if (!pts || pts.length === 0) return;

  if (pts.length === 1) {
    drawDot(ctx, stroke, pts[0][0], pts[0][1], pts[0][2], dark);
    return;
  }

  ctx.save();
  ctx.lineJoin = 'round';
  if (stroke.tool === 'eraser') {
    ctx.globalCompositeOperation = 'destination-out';
    ctx.strokeStyle = 'rgba(0,0,0,1)';
    ctx.lineCap = 'round';
    ctx.globalAlpha = 1;
  } else if (stroke.tool === 'highlighter') {
    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = getStrokeColor(stroke.color, dark);
    ctx.lineCap = 'butt';
    ctx.globalAlpha = dark ? 0.28 : 0.34;
  } else {
    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = getStrokeColor(stroke.color, dark);
    ctx.lineCap = 'round';
    ctx.globalAlpha = 1;
  }

  // Variable-width Apple Pencil pen path (batched gently by width bucket to stay fast)
  if (stroke.tool === 'pen' && stroke.isPen) {
    let prevMidX = (pts[0][0] + pts[1][0]) * 0.5;
    let prevMidY = (pts[0][1] + pts[1][1]) * 0.5;
    ctx.beginPath();
    ctx.lineWidth = widthForPoint(stroke, pts[0][2]);
    ctx.moveTo(pts[0][0], pts[0][1]);
    ctx.lineTo(prevMidX, prevMidY);
    ctx.stroke();

    for (let i = 1; i < pts.length - 1; i++) {
      const midX = (pts[i][0] + pts[i + 1][0]) * 0.5;
      const midY = (pts[i][1] + pts[i + 1][1]) * 0.5;
      ctx.beginPath();
      ctx.lineWidth = widthForPoint(stroke, pts[i][2]);
      ctx.moveTo(prevMidX, prevMidY);
      ctx.quadraticCurveTo(pts[i][0], pts[i][1], midX, midY);
      ctx.stroke();
      prevMidX = midX;
      prevMidY = midY;
    }
    const last = pts[pts.length - 1];
    ctx.beginPath();
    ctx.lineWidth = widthForPoint(stroke, last[2]);
    ctx.moveTo(prevMidX, prevMidY);
    ctx.lineTo(last[0], last[1]);
    ctx.stroke();
  } else {
    // Single GPU path draw call for mouse, touch, highlighter, and eraser!
    ctx.beginPath();
    ctx.lineWidth = stroke.baseWidth;
    ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length - 1; i++) {
      const midX = (pts[i][0] + pts[i + 1][0]) * 0.5;
      const midY = (pts[i][1] + pts[i + 1][1]) * 0.5;
      ctx.quadraticCurveTo(pts[i][0], pts[i][1], midX, midY);
    }
    const last = pts[pts.length - 1];
    ctx.lineTo(last[0], last[1]);
    ctx.stroke();
  }

  ctx.restore();
}

function renderScratchpadHtml(noteKey) {
  const strokes = getStrokes(noteKey);
  const dark = isDarkTheme();
  const hasStrokes = strokes.length > 0;
  const redoList = memRedo.get(noteKey) || [];
  const paperObj = PAPER_STYLES.find((p) => p.id === prefs.paper) || PAPER_STYLES[0];

  return `
    <section class="exam-scratchpad ${prefs.collapsed ? 'is-collapsed' : ''} ${prefs.expanded ? 'is-expanded' : ''}" id="examScratchpad" data-note-key="${noteKey.replace(/"/g, '&quot;')}">
      <div class="sp-toolbar" role="toolbar" aria-label="أدوات مساحة الحل">
        <div class="sp-group sp-brand">
          <button type="button" class="sp-collapse-btn" id="spCollapseBtn" title="${prefs.collapsed ? 'إظهار مساحة الحل' : 'طيّ مساحة الحل'}">
            <span class="sp-title-icon">📝</span>
            <span class="sp-title-text">مساحة الحل</span>
            <span class="sp-chevron">${prefs.collapsed ? '▾' : '▴'}</span>
          </button>
          <span class="sp-saved-badge ${hasStrokes ? 'visible' : ''}" id="spSavedBadge">✓ محفوظ</span>
        </div>

        <div class="sp-group sp-tools">
          <button type="button" class="sp-btn ${prefs.tool === 'pen' ? 'active' : ''}" data-sp-tool="pen" title="قلم">
            ✏️ <span class="sp-lbl">قلم</span>
          </button>
          <button type="button" class="sp-btn ${prefs.tool === 'highlighter' ? 'active' : ''}" data-sp-tool="highlighter" title="مُظلّل (هايلايتر)">
            🖍️ <span class="sp-lbl">تظليل</span>
          </button>
          <button type="button" class="sp-btn ${prefs.tool === 'eraser' ? 'active' : ''}" data-sp-tool="eraser" title="ممحاة">
            🧹 <span class="sp-lbl">ممحاة</span>
          </button>
        </div>

        <div class="sp-group sp-colors" aria-label="ألوان القلم">
          ${PEN_COLORS.map((c) => `
            <button type="button" class="sp-swatch ${prefs.color === c.id ? 'active' : ''}" data-sp-color="${c.id}" title="${c.label}" style="--sw:${dark ? c.dark : c.light};"></button>
          `).join('')}
        </div>

        <div class="sp-group sp-sizes" aria-label="سُمك الخط">
          ${PEN_SIZES.map((sz) => `
            <button type="button" class="sp-size-btn ${prefs.size === sz.id ? 'active' : ''}" data-sp-size="${sz.id}" title="${sz.label}">
              <span class="sp-dot sp-dot-${sz.id}"></span>
            </button>
          `).join('')}
        </div>

        <div class="sp-group sp-actions">
          <button type="button" class="sp-btn sp-btn-pencil ${prefs.pencilOnly ? 'active' : ''}" id="spPencilOnlyBtn" title="وضع Apple Pencil فقط (منع اللمس العرضي لراحة اليد)">
            ${prefs.pencilOnly ? '🖊️ قلم فقط' : '✋ الكل'}
          </button>
          <button type="button" class="sp-btn sp-btn-icon" id="spPaperBtn" title="تغيير نمط الورقة (${paperObj.label})">
            ${paperObj.icon}
          </button>
          <button type="button" class="sp-btn sp-btn-icon" id="spUndoBtn" title="تراجع" ${hasStrokes ? '' : 'disabled'}>↩</button>
          <button type="button" class="sp-btn sp-btn-icon" id="spRedoBtn" title="إعادة" ${redoList.length ? '' : 'disabled'}>↪</button>
          <button type="button" class="sp-btn sp-btn-icon sp-btn-danger" id="spClearBtn" title="مسح الصفحة" ${hasStrokes ? '' : 'disabled'}>🗑️</button>
          <button type="button" class="sp-btn sp-btn-icon" id="spExpandBtn" title="${prefs.expanded ? 'تصغير المساحة' : 'توسيع المساحة'}">
            ${prefs.expanded ? '⤡' : '⤢'}
          </button>
        </div>
      </div>

      <div class="sp-stage sp-paper-${prefs.paper}" id="spStage">
        <canvas class="sp-canvas sp-canvas-base" id="spCanvas"></canvas>
        <canvas class="sp-canvas sp-canvas-live" id="spLiveCanvas"></canvas>
        <div class="sp-hint ${hasStrokes ? 'hidden' : ''}" id="spHint">
          اكتب خطوات الحل هنا بقلم Apple Pencil أو الفأرة…
          ${prefs.pencilOnly ? '<span>(وضع منع راحة اليد مُفعّل — الكتابة بالقلم فقط)</span>' : ''}
        </div>
      </div>
    </section>
  `;
}

function bindScratchpad(noteKey) {
  const root = document.getElementById('examScratchpad');
  const stage = document.getElementById('spStage');
  const baseCanvas = document.getElementById('spCanvas');
  const liveCanvas = document.getElementById('spLiveCanvas');
  if (!root || !stage || !baseCanvas || !liveCanvas) return;

  const baseCtx = baseCanvas.getContext('2d');
  const liveCtx = liveCanvas.getContext('2d');

  const hint = document.getElementById('spHint');
  const savedBadge = document.getElementById('spSavedBadge');
  const undoBtn = document.getElementById('spUndoBtn');
  const redoBtn = document.getElementById('spRedoBtn');
  const clearBtn = document.getElementById('spClearBtn');

  let strokes = getStrokes(noteKey);
  if (!memRedo.has(noteKey)) memRedo.set(noteKey, []);
  let activeStroke = null;
  let activePointerId = null;
  let cachedRect = null;
  let lastW = 0;
  let lastH = 0;
  let lastDpr = 1;
  let lastMidX = 0;
  let lastMidY = 0;
  let smoothPressure = 0.5;
  let hlRafPending = false;

  function syncActionState() {
    const has = strokes.length > 0;
    const redo = memRedo.get(noteKey) || [];
    if (undoBtn) undoBtn.disabled = !has;
    if (redoBtn) redoBtn.disabled = redo.length === 0;
    if (clearBtn) clearBtn.disabled = !has;
    if (hint) hint.classList.toggle('hidden', has || Boolean(activeStroke));
    if (savedBadge) savedBadge.classList.toggle('visible', has);
  }

  function resizeCanvasesIfNeeded(force = false) {
    const w = stage.clientWidth;
    const h = stage.clientHeight;
    if (w === 0 || h === 0) return false;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (!force && w === lastW && h === lastH && dpr === lastDpr) return false;

    lastW = w;
    lastH = h;
    lastDpr = dpr;
    const targetW = Math.round(w * dpr);
    const targetH = Math.round(h * dpr);

    [baseCanvas, liveCanvas].forEach((c) => {
      if (c.width !== targetW || c.height !== targetH) {
        c.width = targetW;
        c.height = targetH;
      }
    });
    baseCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
    liveCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return true;
  }

  function redrawAllCommitted() {
    resizeCanvasesIfNeeded(false);
    baseCtx.clearRect(0, 0, lastW, lastH);
    const dark = isDarkTheme();
    for (let i = 0; i < strokes.length; i++) {
      drawFullStroke(baseCtx, strokes[i], dark);
    }
  }

  function clearLiveLayer() {
    liveCtx.clearRect(0, 0, lastW, lastH);
  }

  function readPoint(ev) {
    const rect = cachedRect || liveCanvas.getBoundingClientRect();
    let p = 0.5;
    if (ev.pointerType === 'pen') {
      const rawP = ev.pressure > 0 ? Math.min(1, ev.pressure) : 0.5;
      // Exponential moving average eliminates Apple Pencil width jitter
      smoothPressure = smoothPressure * 0.65 + rawP * 0.35;
      p = smoothPressure;
    }
    return [
      Math.round((ev.clientX - rect.left) * 10) / 10,
      Math.round((ev.clientY - rect.top) * 10) / 10,
      Math.round(p * 100) / 100,
    ];
  }

  function scheduleHighlighterPreview() {
    if (hlRafPending) return;
    hlRafPending = true;
    requestAnimationFrame(() => {
      hlRafPending = false;
      if (!activeStroke || activeStroke.tool !== 'highlighter') return;
      clearLiveLayer();
      drawFullStroke(liveCtx, activeStroke, isDarkTheme());
    });
  }

  function onPointerDown(ev) {
    if (ev.button !== undefined && ev.button !== 0 && ev.pointerType === 'mouse') return;
    if (prefs.pencilOnly && ev.pointerType === 'touch') return;
    if (activePointerId !== null) return;

    ev.preventDefault();
    resizeCanvasesIfNeeded(false);
    cachedRect = liveCanvas.getBoundingClientRect();
    try { liveCanvas.setPointerCapture(ev.pointerId); } catch {}
    activePointerId = ev.pointerId;
    smoothPressure = ev.pointerType === 'pen' && ev.pressure > 0 ? Math.min(1, ev.pressure) : 0.5;

    const sz = getSizeSpec(prefs.size);
    const baseWidth = prefs.tool === 'eraser' ? sz.eraser : prefs.tool === 'highlighter' ? sz.hl : sz.pen;
    const pt = readPoint(ev);
    activeStroke = {
      tool: prefs.tool,
      color: prefs.color,
      baseWidth,
      isPen: ev.pointerType === 'pen',
      points: [pt],
    };
    lastMidX = pt[0];
    lastMidY = pt[1];

    if (hint) hint.classList.add('hidden');
    const dark = isDarkTheme();

    // Instant zero-latency dot on touchdown
    if (activeStroke.tool === 'eraser') {
      drawDot(baseCtx, activeStroke, pt[0], pt[1], pt[2], dark);
    } else if (activeStroke.tool === 'highlighter') {
      scheduleHighlighterPreview();
    } else {
      drawDot(liveCtx, activeStroke, pt[0], pt[1], pt[2], dark);
    }
  }

  function onPointerMove(ev) {
    if (!activeStroke || ev.pointerId !== activePointerId) return;
    ev.preventDefault();

    const events = typeof ev.getCoalescedEvents === 'function' ? ev.getCoalescedEvents() : [ev];
    const dark = isDarkTheme();
    const isHL = activeStroke.tool === 'highlighter';
    const isEraser = activeStroke.tool === 'eraser';
    const targetCtx = isEraser ? baseCtx : liveCtx;

    for (let i = 0; i < events.length; i++) {
      const pt = readPoint(events[i]);
      const pts = activeStroke.points;
      const prev = pts[pts.length - 1];
      const dx = pt[0] - prev[0];
      const dy = pt[1] - prev[1];
      // Skip sub-pixel noise to keep curves silky and storage compact
      if (dx * dx + dy * dy < 0.7 && events.length > 1) continue;

      pts.push(pt);
      if (isHL) continue;

      // O(1) incremental quadratic Bezier segment! ZERO full-canvas redraw!
      const midX = (prev[0] + pt[0]) * 0.5;
      const midY = (prev[1] + pt[1]) * 0.5;
      drawSegment(targetCtx, activeStroke, lastMidX, lastMidY, prev[0], prev[1], midX, midY, pt[2], dark);
      lastMidX = midX;
      lastMidY = midY;
    }

    if (isHL) scheduleHighlighterPreview();
  }

  function finishStroke(ev) {
    if (!activeStroke || (ev && ev.pointerId !== activePointerId)) return;
    if (ev) {
      try { liveCanvas.releasePointerCapture(ev.pointerId); } catch {}
    }

    const finished = activeStroke;
    activeStroke = null;
    activePointerId = null;
    cachedRect = null;

    const dark = isDarkTheme();
    const pts = finished.points;

    // Commit finished stroke reliably onto base layer (zero desync/blank-blit issues across WebKit & Chromium!)
    if (finished.tool === 'pen' || finished.tool === 'highlighter') {
      drawFullStroke(baseCtx, finished, dark);
      clearLiveLayer();
    }

    strokes.push(finished);
    memRedo.set(noteKey, []);
    persistStrokes(noteKey, strokes, false);
    syncActionState();
  }

  // Critical for iPadOS Safari: prevent WebKit from stalling initial Apple Pencil touch events
  function blockTouchGesture(ev) {
    if (prefs.pencilOnly) {
      // Allow single-finger scroll only when Apple Pencil-only palm rejection is on
      return;
    }
    ev.preventDefault();
  }

  liveCanvas.addEventListener('pointerdown', onPointerDown, { passive: false });
  liveCanvas.addEventListener('pointermove', onPointerMove, { passive: false });
  liveCanvas.addEventListener('pointerup', finishStroke);
  liveCanvas.addEventListener('pointercancel', finishStroke);
  liveCanvas.addEventListener('touchstart', blockTouchGesture, { passive: false });
  liveCanvas.addEventListener('touchmove', blockTouchGesture, { passive: false });
  liveCanvas.addEventListener('contextmenu', (e) => e.preventDefault());

  // Toolbar bindings
  liveCanvas.dataset.tool = prefs.tool;
  root.querySelectorAll('[data-sp-tool]').forEach((btn) => {
    btn.addEventListener('click', () => {
      prefs.tool = btn.dataset.spTool;
      savePrefs();
      root.querySelectorAll('[data-sp-tool]').forEach((b) => b.classList.toggle('active', b === btn));
      liveCanvas.dataset.tool = prefs.tool;
    });
  });

  root.querySelectorAll('[data-sp-color]').forEach((btn) => {
    btn.addEventListener('click', () => {
      prefs.color = btn.dataset.spColor;
      if (prefs.tool === 'eraser') {
        prefs.tool = 'pen';
        root.querySelectorAll('[data-sp-tool]').forEach((b) => b.classList.toggle('active', b.dataset.spTool === 'pen'));
        liveCanvas.dataset.tool = 'pen';
      }
      savePrefs();
      root.querySelectorAll('[data-sp-color]').forEach((b) => b.classList.toggle('active', b === btn));
    });
  });

  root.querySelectorAll('[data-sp-size]').forEach((btn) => {
    btn.addEventListener('click', () => {
      prefs.size = btn.dataset.spSize;
      savePrefs();
      root.querySelectorAll('[data-sp-size]').forEach((b) => b.classList.toggle('active', b === btn));
    });
  });

  document.getElementById('spPencilOnlyBtn')?.addEventListener('click', (e) => {
    prefs.pencilOnly = !prefs.pencilOnly;
    savePrefs();
    e.currentTarget.classList.toggle('active', prefs.pencilOnly);
    e.currentTarget.textContent = prefs.pencilOnly ? '🖊️ قلم فقط' : '✋ الكل';
    if (hint) {
      hint.innerHTML = `اكتب خطوات الحل هنا بقلم Apple Pencil أو الفأرة…${prefs.pencilOnly ? '<span>(وضع منع راحة اليد مُفعّل — الكتابة بالقلم فقط)</span>' : ''}`;
    }
  });

  document.getElementById('spPaperBtn')?.addEventListener('click', (e) => {
    const idx = PAPER_STYLES.findIndex((p) => p.id === prefs.paper);
    const next = PAPER_STYLES[(idx + 1) % PAPER_STYLES.length];
    prefs.paper = next.id;
    savePrefs();
    PAPER_STYLES.forEach((p) => stage.classList.remove(`sp-paper-${p.id}`));
    stage.classList.add(`sp-paper-${next.id}`);
    e.currentTarget.textContent = next.icon;
    e.currentTarget.title = `تغيير نمط الورقة (${next.label})`;
  });

  undoBtn?.addEventListener('click', () => {
    if (!strokes.length) return;
    const popped = strokes.pop();
    const redo = memRedo.get(noteKey) || [];
    redo.push(popped);
    memRedo.set(noteKey, redo);
    persistStrokes(noteKey, strokes, true);
    syncActionState();
    redrawAllCommitted();
  });

  redoBtn?.addEventListener('click', () => {
    const redo = memRedo.get(noteKey) || [];
    if (!redo.length) return;
    const restored = redo.pop();
    memRedo.set(noteKey, redo);
    strokes.push(restored);
    persistStrokes(noteKey, strokes, true);
    syncActionState();
    redrawAllCommitted();
  });

  clearBtn?.addEventListener('click', () => {
    if (!strokes.length) return;
    strokes = [];
    memRedo.set(noteKey, []);
    persistStrokes(noteKey, strokes, true);
    syncActionState();
    clearLiveLayer();
    baseCtx.clearRect(0, 0, lastW, lastH);
  });

  document.getElementById('spExpandBtn')?.addEventListener('click', (e) => {
    prefs.expanded = !prefs.expanded;
    if (prefs.expanded) prefs.collapsed = false;
    savePrefs();
    root.classList.toggle('is-expanded', prefs.expanded);
    root.classList.remove('is-collapsed');
    e.currentTarget.textContent = prefs.expanded ? '⤡' : '⤢';
    e.currentTarget.title = prefs.expanded ? 'تصغير المساحة' : 'توسيع المساحة';
    requestAnimationFrame(() => redrawAllCommitted());
  });

  document.getElementById('spCollapseBtn')?.addEventListener('click', () => {
    prefs.collapsed = !prefs.collapsed;
    savePrefs();
    root.classList.toggle('is-collapsed', prefs.collapsed);
    const chev = root.querySelector('.sp-chevron');
    if (chev) chev.textContent = prefs.collapsed ? '▾' : '▴';
    if (!prefs.collapsed) requestAnimationFrame(() => redrawAllCommitted());
  });

  // Only redraw if container size ACTUALLY changed
  if (typeof ResizeObserver === 'function') {
    const ro = new ResizeObserver(() => {
      if (resizeCanvasesIfNeeded(false)) redrawAllCommitted();
    });
    ro.observe(stage);
  }
  const themeObserver = new MutationObserver(() => redrawAllCommitted());
  themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  // Initial draw
  syncActionState();
  requestAnimationFrame(() => {
    resizeCanvasesIfNeeded(true);
    redrawAllCommitted();
  });
}

document.body.insertAdjacentHTML("beforeend","  <div class=\"modal-backdrop hidden\" id=\"calcModal\" role=\"dialog\" aria-modal=\"true\" aria-label=\"Casio fx-991EX CLASSWIZ\">\n    <div class=\"c991-shell\" id=\"c991Body\" dir=\"ltr\">\n      <!-- Metallic Top Plate + Solar Cell + Branding -->\n      <div class=\"c991-top-bezel\">\n        <div class=\"c991-brand-col\">\n          <div class=\"c991-casio-logo\">CASIO</div>\n          <div class=\"c991-model-row\">\n            <span class=\"c991-model\">fx-991EX</span>\n            <span class=\"c991-classwiz\">CLASSWIZ</span>\n          </div>\n          <div class=\"c991-vpam\">NATURAL-V.P.A.M.</div>\n        </div>\n        <div class=\"c991-solar-col\">\n          <div class=\"c991-solar-panel\" title=\"TWO WAY POWER \u00b7 Solar Cell\">\n            <span></span><span></span><span></span><span></span>\n          </div>\n          <div class=\"c991-solar-sub\">TWO WAY POWER</div>\n        </div>\n        <button class=\"c991-close-btn\" id=\"closeCalcModal\" type=\"button\" title=\"\u0625\u063a\u0644\u0627\u0642 \u0627\u0644\u0622\u0644\u0629 \u0627\u0644\u062d\u0627\u0633\u0628\u0629\" aria-label=\"\u0625\u063a\u0644\u0627\u0642\">\u2715</button>\n      </div>\n\n      <!-- High-Resolution Sage-Silver Natural-VPAM LCD Screen -->\n      <div class=\"c991-lcd-frame\">\n        <div class=\"c991-lcd\">\n          <div class=\"c991-lcd-status\">\n            <span class=\"c991-ind\" id=\"c991IndS\">S</span>\n            <span class=\"c991-ind c991-ind-a\" id=\"c991IndA\">A</span>\n            <span class=\"c991-ind\" id=\"c991IndM\">M</span>\n            <span class=\"c991-ind on\" id=\"c991IndAngle\">D</span>\n            <span class=\"c991-ind on\" id=\"c991IndExact\">Dec</span>\n            <button class=\"c991-copy-pill\" id=\"c991CopyBtn\" data-c991-act=\"copy\" type=\"button\" title=\"\u0646\u0633\u062e \u0627\u0644\u0646\u0627\u062a\u062c\">\u0646\u0633\u062e</button>\n          </div>\n          <div class=\"c991-lcd-prev\" id=\"c991PrevExpr\">&nbsp;</div>\n          <input type=\"text\" id=\"c991ExprInput\" class=\"c991-lcd-input\" placeholder=\"0\" autocomplete=\"off\" spellcheck=\"false\" />\n          <div class=\"c991-lcd-result\" id=\"c991Result\">0</div>\n        </div>\n      </div>\n\n      <!-- Expandable PHYS 104 Quick Constants Drawer (toggled via CONST) -->\n      <div class=\"c991-const-drawer\" id=\"c991ConstBar\">\n        <button type=\"button\" class=\"c991-chip\" data-c991-const=\"8.988e9\">k</button>\n        <button type=\"button\" class=\"c991-chip\" data-c991-const=\"\u03c0\">\u03c0</button>\n        <button type=\"button\" class=\"c991-chip\" data-c991-const=\"1.602e-19\">e</button>\n        <button type=\"button\" class=\"c991-chip\" data-c991-const=\"8.854e-12\">\u03b5\u2080</button>\n        <button type=\"button\" class=\"c991-chip\" data-c991-const=\"1.257e-6\">\u03bc\u2080</button>\n        <button type=\"button\" class=\"c991-chip\" data-c991-const=\"2.998e8\">c</button>\n      </div>\n\n      <!-- Control Deck: SHIFT / ALPHA + Metallic 4-Way Replay D-Pad + DEG/RAD / ON -->\n      <div class=\"c991-control-deck\">\n        <div class=\"c991-deck-side\">\n          <div class=\"c991-key-wrap\">\n            <span class=\"c991-lbl c991-lbl-gold\">SHIFT</span>\n            <button class=\"c991-pill c991-pill-shift\" data-c991-act=\"shift\" type=\"button\">SHIFT</button>\n          </div>\n          <div class=\"c991-key-wrap\">\n            <span class=\"c991-lbl c991-lbl-pink\">ALPHA</span>\n            <button class=\"c991-pill c991-pill-alpha\" data-c991-act=\"alpha\" type=\"button\">ALPHA</button>\n          </div>\n          <div class=\"c991-key-wrap\">\n            <span class=\"c991-lbl c991-lbl-gold\">PHYS</span>\n            <button class=\"c991-fn\" data-c991-act=\"const\" type=\"button\">CONST</button>\n          </div>\n          <div class=\"c991-key-wrap\">\n            <span class=\"c991-lbl c991-lbl-gold\">Pol(</span>\n            <button class=\"c991-fn\" data-c991-ins=\"abs(\" data-c991-shift=\"Pol(\" type=\"button\">Abs</button>\n          </div>\n        </div>\n\n        <!-- Iconic Casio Metallic Silver Replay Ring -->\n        <div class=\"c991-replay-ring\" aria-label=\"Replay D-Pad\">\n          <button class=\"c991-dpad c991-up\" data-c991-act=\"up\" type=\"button\" title=\"\u0627\u0644\u0633\u0627\u0628\u0642 \u0641\u064a \u0627\u0644\u0633\u062c\u0644\">\u25b2</button>\n          <button class=\"c991-dpad c991-left\" data-c991-act=\"left\" type=\"button\" title=\"\u062a\u062d\u0631\u064a\u0643 \u0627\u0644\u0645\u0624\u0634\u0631 \u064a\u0633\u0627\u0631\u0627\u064b\">\u25c4</button>\n          <span class=\"c991-dpad-center\">REPLAY</span>\n          <button class=\"c991-dpad c991-right\" data-c991-act=\"right\" type=\"button\" title=\"\u062a\u062d\u0631\u064a\u0643 \u0627\u0644\u0645\u0624\u0634\u0631 \u064a\u0645\u064a\u0646\u0627\u064b\">\u25ba</button>\n          <button class=\"c991-dpad c991-down\" data-c991-act=\"down\" type=\"button\" title=\"\u0627\u0644\u062a\u0627\u0644\u064a \u0641\u064a \u0627\u0644\u0633\u062c\u0644\">\u25bc</button>\n        </div>\n\n        <div class=\"c991-deck-side\">\n          <div class=\"c991-key-wrap\">\n            <span class=\"c991-lbl c991-lbl-gold\">SETUP</span>\n            <button class=\"c991-pill\" data-c991-act=\"angle\" type=\"button\">D/R</button>\n          </div>\n          <div class=\"c991-key-wrap\">\n            <span class=\"c991-lbl c991-lbl-gold\">RESET</span>\n            <button class=\"c991-pill c991-pill-on\" data-c991-act=\"ac\" type=\"button\">ON</button>\n          </div>\n          <div class=\"c991-key-wrap\">\n            <span class=\"c991-lbl c991-lbl-gold\">x!</span>\n            <button class=\"c991-fn\" data-c991-ins=\"\u207b\u00b9\" data-c991-shift=\"!\" type=\"button\">x\u207b\u00b9</button>\n          </div>\n          <div class=\"c991-key-wrap\">\n            <span class=\"c991-lbl c991-lbl-gold\">Rec(</span>\n            <button class=\"c991-fn\" data-c991-ins=\",\" data-c991-shift=\"Rec(\" type=\"button\"> , </button>\n          </div>\n        </div>\n      </div>\n\n      <!-- Scientific Function Matrix (6 Columns, Authentic fx-991EX Layout) -->\n      <div class=\"c991-sci-grid\">\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">\u221b\u25a0</span>\n          <button class=\"c991-fn\" data-c991-ins=\"\u221a(\" data-c991-shift=\"\u221b(\" type=\"button\">\u221a\u25a0</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">x\u00b3</span>\n          <button class=\"c991-fn\" data-c991-ins=\"\u00b2\" data-c991-shift=\"\u00b3\" type=\"button\">x\u00b2</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">x^(1/n)</span>\n          <button class=\"c991-fn\" data-c991-ins=\"^(\" data-c991-shift=\"^(1/\" type=\"button\">x\u25a0</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">10\u02e3</span>\n          <button class=\"c991-fn\" data-c991-ins=\"log(\" data-c991-shift=\"10^(\" type=\"button\">log</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">e\u02e3</span>\n          <button class=\"c991-fn\" data-c991-ins=\"ln(\" data-c991-shift=\"e^(\" type=\"button\">ln</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">e</span>\n          <button class=\"c991-fn\" data-c991-ins=\"g\" data-c991-shift=\"e\" type=\"button\">g</button>\n        </div>\n\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">\u00b1</span>\n          <button class=\"c991-fn\" data-c991-ins=\"\u2212\" data-c991-shift=\"-\" type=\"button\">(\u2212)</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">nCr</span>\n          <button class=\"c991-fn\" data-c991-act=\"eng\" type=\"button\">ENG</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">sin\u207b\u00b9</span>\n          <button class=\"c991-fn\" data-c991-ins=\"sin(\" data-c991-shift=\"sin\u207b\u00b9(\" type=\"button\">sin</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">cos\u207b\u00b9</span>\n          <button class=\"c991-fn\" data-c991-ins=\"cos(\" data-c991-shift=\"cos\u207b\u00b9(\" type=\"button\">cos</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">tan\u207b\u00b9</span>\n          <button class=\"c991-fn\" data-c991-ins=\"tan(\" data-c991-shift=\"tan\u207b\u00b9(\" type=\"button\">tan</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">M\u2212</span>\n          <button class=\"c991-fn\" data-c991-act=\"mplus\" type=\"button\">M+</button>\n        </div>\n\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">MC</span>\n          <button class=\"c991-fn\" data-c991-act=\"mr\" type=\"button\">MR</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">%</span>\n          <button class=\"c991-fn\" data-c991-ins=\"(\" data-c991-shift=\"/100\" type=\"button\">(</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">nPr</span>\n          <button class=\"c991-fn\" data-c991-ins=\")\" data-c991-shift=\"nPr(\" type=\"button\">)</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">a b/c</span>\n          <button class=\"c991-fn c991-fn-sd\" data-c991-act=\"sd\" type=\"button\">S\u21d4D</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">\u03c0</span>\n          <button class=\"c991-fn\" data-c991-ins=\"\u03c0\" data-c991-shift=\"\u03c0\" type=\"button\">\u03c0</button>\n        </div>\n        <div class=\"c991-key-wrap\">\n          <span class=\"c991-lbl c991-lbl-gold\">\u00f73.6</span>\n          <button class=\"c991-fn\" data-c991-ins=\"\u00f73.6\" data-c991-shift=\"\u00d73.6\" type=\"button\">km/h</button>\n        </div>\n      </div>\n\n      <!-- Classic Off-White Tactile Numeric Pad + Cobalt Blue DEL & AC -->\n      <div class=\"c991-num-grid\">\n        <button class=\"c991-num\" data-c991-ins=\"7\" type=\"button\">7</button>\n        <button class=\"c991-num\" data-c991-ins=\"8\" type=\"button\">8</button>\n        <button class=\"c991-num\" data-c991-ins=\"9\" type=\"button\">9</button>\n        <button class=\"c991-del\" data-c991-act=\"del\" type=\"button\">DEL</button>\n        <button class=\"c991-ac\" data-c991-act=\"ac\" type=\"button\">AC</button>\n\n        <button class=\"c991-num\" data-c991-ins=\"4\" type=\"button\">4</button>\n        <button class=\"c991-num\" data-c991-ins=\"5\" type=\"button\">5</button>\n        <button class=\"c991-num\" data-c991-ins=\"6\" type=\"button\">6</button>\n        <button class=\"c991-op\" data-c991-ins=\"\u00d7\" type=\"button\">\u00d7</button>\n        <button class=\"c991-op\" data-c991-ins=\"\u00f7\" type=\"button\">\u00f7</button>\n\n        <button class=\"c991-num\" data-c991-ins=\"1\" type=\"button\">1</button>\n        <button class=\"c991-num\" data-c991-ins=\"2\" type=\"button\">2</button>\n        <button class=\"c991-num\" data-c991-ins=\"3\" type=\"button\">3</button>\n        <button class=\"c991-op\" data-c991-ins=\"+\" type=\"button\">+</button>\n        <button class=\"c991-op\" data-c991-ins=\"\u2212\" type=\"button\">\u2212</button>\n\n        <button class=\"c991-num\" data-c991-ins=\"0\" type=\"button\">0</button>\n        <button class=\"c991-num\" data-c991-ins=\".\" type=\"button\">.</button>\n        <button class=\"c991-num c991-exp\" data-c991-ins=\"\u00d710^\" data-c991-shift=\"\u03c0\" type=\"button\">\u00d710\u02e3</button>\n        <button class=\"c991-num c991-ans\" data-c991-ins=\"Ans\" type=\"button\">Ans</button>\n        <button class=\"c991-eq\" data-c991-act=\"eval\" type=\"button\">=</button>\n      </div>\n    </div>\n  </div>");

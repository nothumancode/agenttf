(() => {
  const stage = document.querySelector("#blood");
  const flow = stage.querySelector(".flow");
  const title = stage.querySelector("h2");
  const outline = stage.querySelector(".lettering path");
  const masters = {/* Blood outlines */};
  const sheets = [...flow.querySelectorAll("canvas")];
  const [back, front] = sheets.map(canvas => canvas.getContext("2d"));
  const cuts = stage.querySelector(".cuts");
  const tryLink = stage.querySelector(".try");
  const button = stage.querySelector("#pulse");
  const note = stage.querySelector("#pulse-note");
  const trace = button.querySelector(".trace use");
  const bpm = stage.querySelector("#bpm");
  const rate = stage.querySelector("#bpm-value");
  const wait = stage.querySelector("#interval");
  const steps = [...stage.querySelectorAll("[data-step]")];
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const contrast = matchMedia("(forced-colors: active)");
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

  const cutsByName = {
    blood: "Blood",
    "blood-mono": "Blood Mono",
    "blood-sans": "Blood Sans",
    "blood-serif": "Blood Serif",
  };

  // Run the displayed Blood program. Keep an equivalent clock on browsers
  // without WebAssembly, or when a network or content policy blocks the module.
  const bump = x => Math.max(0, 1 - x*x) ** 3;
  let interval = n => n < 40 || n > 180 ? 0 : Math.floor(60000 / n);
  let pressure = p => bump((p - .22) * 5) + .38 * bump((p - .56) * 4);
  let duration, frame, last, drag, mesh, loading;
  let visible = false, paused = false, chosen = 0, beat = 0;
  let slowFrames = 0, lighter = false;

  async function startClock() {
    try {
      const response = await fetch(flow.dataset.module);
      if (!response.ok) throw new Error();
      const { instance } = await WebAssembly.instantiate(await response.arrayBuffer());
      instance.exports.__wasm_call_ctors?.();
      ({ interval, pressure } = instance.exports);
      flow.dataset.clock = "blood";
      tempo();
    } catch {
      flow.dataset.clock = "fallback";
    }
  }

  function tempo() {
    const value = bpm.valueAsNumber;
    duration = interval(value);
    rate.value = bpm.value;
    wait.value = duration;
    const unit = value + " beats per minute";
    bpm.setAttribute("aria-valuetext", unit);
    bpm.style.setProperty("--amount", (value - 40) / 1.4 + "%");
    button.querySelector(".tempo").textContent = value + " bpm";
    steps[0].disabled = value === 40;
    steps[1].disabled = value === 180;
  }

  // The live heading supplies its own baseline, kerning and size. During
  // a change, draw only the five compatible Bold outlines in its place.
  let change;
  function measure(withLetters = false) {
    const rect = flow.getBoundingClientRect();
    const master = masters[cutsByName[stage.dataset.cut]];
    const unit = parseFloat(getComputedStyle(title).fontSize) / 1000;
    const letters = [...title.firstChild.data];
    const range = document.createRange();
    const starts = letters.map((_, i) => {
      range.setStart(title.firstChild, i);
      range.setEnd(title.firstChild, i+1);
      return range.getBoundingClientRect().left - rect.left;
    });

    // The second contour is the open space in O and D and the lower
    // bowl of B. Follow the actual shapes and their kerned positions.
    function center(i) {
      const xs = master[letters[i]][1].filter((_, j) => j % 2 === 0);
      return starts[i] + (Math.min(...xs) + Math.max(...xs)) * unit / 2;
    }
    const cap = Math.max(...master.B[0].filter((_, j) => j % 2 === 1)) * unit;
    const b = center(0), left = center(2);
    const guide = [cap, b, b + (left - b) * .59, left, center(3), center(4)];
    const result = { w: rect.width, h: rect.height, guide };
    if (withLetters) {
      const baseline = title.firstElementChild.getBoundingClientRect().top - rect.top;
      result.letters = letters.map((letter, i) => master[letter].map(path => path.map((v, j) =>
        j % 2 ? baseline - v * unit : starts[i] + v * unit)));
    }
    return result;
  }

  function finish() {
    change = null;
    flow.classList.remove("changing");
    outline.removeAttribute("d");
  }

  function drawLetters(word) {
    let d = "";
    for (const letter of word.letters) {
      for (const path of letter) {
        const [x, y, ...points] = path.map(v => Math.round(v * 100) / 100);
        d += "M" + x + " " + y + "Q" + points.join(" ") + "Z";
      }
    }
    outline.setAttribute("d", d);
  }

  function morph(now) {
    const { from, to } = change;
    change.start ??= now;
    const t = (now - change.start) / 640;
    if (t >= 1) {
      Object.assign(mesh, thread(to));
      finish();
      return;
    }
    // The leading edge reaches each letter, and the corresponding bend
    // of the thread, in reading order. Keep the current curves for reversals.
    const progress = from.letters.map((_, i) => {
      const u = clamp(t * 1.32 - .08 * i, 0, 1);
      return u * u * (3 - 2 * u);
    });
    const mix = (a, b, u) => a + u * (b-a);
    const guide = from.guide.map((v, i) => mix(v, to.guide[i], progress[i ? i-1 : 2]));
    const letters = from.letters.map((letter, i) => letter.map((path, j) =>
      path.map((v, k) => mix(v, to.letters[i][j][k], progress[i]))));
    change.current = { ...to, guide, letters };
    drawLetters(change.current);
    Object.assign(mesh, thread(change.current));
  }

  // A bundle of fine filaments twists around a curved centre line. Each
  // knot gives position, height, radius and rotation around the tangent.
  function thread({ w, h, guide }) {
    const [scale, b, open, left, right, end] = guide;
    const height = Math.min(h * .30, Math.max(h * .212, scale * .477));
    const points = [
      [-w*.17, -height*.67, height*.33, -.55],
      [0, -height*.162, height*.762, .33],
      [b, scale*.181, scale*.062, 1.77],
      [(open+b)*.5, -height*.183, height*.304, 2.18],
      [open, -height*.891, height*.454, 3.73],
      [left, -scale*.009, scale*.143, 4.763],
      [(left*.453+right*.547), height*.898, height*.391, 5.88],
      [right, scale*.084, scale*.101, 7.38],
      [(right+end)*.5, -height*.536, height*.44, 8.67],
      [end, -scale*.091, scale*.122, 10.924],
      [w, height*.463, height*.74, 12.398],
      [w*1.18, -height*.827, height*.28, 13.32],
    ];
    // Fixed subdivisions keep each mote on the same span as it stretches.
    const spans = [.17, .14, .10, .10, .10, .10, .10, .10, .10, .16, .18];
    const samples = [];
    for (let i = 0; i < points.length-1; i++) {
      const a = points[Math.max(0, i-1)], b = points[i];
      const c = points[i+1], d = points[Math.min(points.length-1, i+2)];
      const dx = c[0]-b[0];
      const n = Math.max(10, Math.ceil(w * spans[i] / 7));
      for (let j = 0; j < n; j++) {
        const t = j/n, u = 1-t;
        function sample(k) {
          const m = (c[k]-a[k]) * dx / (c[0]-a[0]) * (k === 1 && (i === 5 || i === 7) ? 1.53 : 1);
          const l = (d[k]-b[k]) * dx / (d[0]-b[0]) * (k === 1 && (i === 4 || i === 6) ? 1.53 : 1);
          return b[k]*(1+2*t)*u*u + c[k]*(1+2*u)*t*t + t*u*(u*m-t*l);
        }
        const px = b[0] + t*dx;
        if (px < -w*.12 || px > w*1.12) continue;
        samples.push({
          x: px, y: h/2 + sample(1), radius: sample(2), twist: sample(3), t: px/w,
          plane: i > 1 && i < 4 || i > 4 && i < 7 || i >= 9,
        });
      }
    }
    const bands = [];
    for (const p of samples) {
      if (!bands.length || bands.at(-1).front !== p.plane) {
        if (bands.length) bands.at(-1).points.push(p);
        bands.push({ front: p.plane, points: [] });
      }
      bands.at(-1).points.push(p);
    }
    return { samples, bands };
  }

  function geometry(word) {
    const {w,h} = word;
    const ratio = Math.min(devicePixelRatio, 2, Math.sqrt(1800000 / (w*h))) * (lighter ? .72 : 1);
    for (const canvas of sheets) {
      canvas.width = Math.round(w*ratio);
      canvas.height = Math.round(h*ratio);
    }
    for (const pen of [back, front]) {
      pen.setTransform(ratio, 0, 0, ratio, 0, 0);
      pen.lineJoin = "round";
      pen.lineCap = "round";
    }
    const count = clamp(Math.round(w*.055), 44, 90);
    const strands = [];
    const stride = lighter ? (count >= 60 ? 3 : 2) : 1;
    const factor = clamp(w/1240, .662, 1.31);
    for (let i = 0; i < count; i++) {
      if (i % stride && i !== count-1) continue;
      const s = 2*i/(count-1) - 1;
      const hot = (.5+.5*Math.cos(s*8.2+1.322))**3;
      const texture = .5 + .5*Math.sin(i*249.137);
      const ink = `rgb(${133+129*hot+62*texture} ${3+42*hot} ${17+41*hot})`;
      const width = (.59+texture*.99) * factor * (1 + .26 * (stride-1));
      strands.push({s, ink, width, offset: Math.sin(i*212)*.018});
    }
    // A repeatable scatter. More distant motes are smaller and slower.
    let seed = 4843;
    const random = () => ((seed = (Math.imul(seed, 1664525)+1013904223) >>> 0) / 4294967296);
    const cells = [];
    const motes = Math.round(w * (lighter ? .68 : 1.28));
    for (let i = 0; i < motes; i++) {
      const size = random()**3;
      cells.push({
        phase: random(), speed: .08 + random()*.099 + size*.039,
        s: (random()-.5)*2.4, spread: random()**2*(random()-.5)*1.66,
        radius: (.403+size*1.177)*factor, light: random() > .886,
      });
    }
    return { w, h, ...thread(word), strands, cells };
  }

  function ribbon(pen, points, color, width, offset) {
    pen.beginPath();
    for (const p of points) pen.lineTo(p.x, p.axis+p.r*offset-p.band*width);
    for (let i = points.length-1; i >= 0; i--) {
      const p = points[i];
      pen.lineTo(p.x, p.axis+p.r*offset+p.band*width);
    }
    pen.closePath();
    pen.fillStyle = color;
    pen.fill();
  }

  function paint() {
    if (!mesh || contrast.matches) return;
    const {w,h,samples,strands,cells,bands} = mesh;
    trace.setAttribute("stroke-dashoffset", 10 - (beat % 1) * 110);
    for (const pen of [back, front]) pen.clearRect(0, 0, w+1, h+1);
    for (const p of samples) {
      const wave = pressure((beat - 1.31*p.t + 2) % 1);
      const angle = p.twist + .511*Math.sin(beat*.883 - p.t*11) + .194*wave;
      const radius = p.radius * (1 + .196*wave);
      p.cy = p.y + p.radius*(.204*Math.sin(beat*1.266 - p.t*16) - .193*wave);
      p.fan = radius*Math.cos(angle);
      p.fold = radius*Math.sin(angle);
      p.ripple = radius*.111*Math.sin(beat*1.433 - p.t*20);
      p.axis = p.cy + .305*p.fold;
      p.band = .496 * Math.hypot(p.fan,p.fold*.36);
      p.r = radius;
      p.wave = wave;
    }
    for (const band of bands) {
      const ctx = band.front ? front : back;
      if (band.front) {
        for (let j=0; j<7; j++) ribbon(ctx, band.points, "#15080c0d", 1.003+j*.122, .114+j*.014);
      }
      ribbon(ctx, band.points, "#650011bb", .95, 0);
      ribbon(ctx, band.points, "#95000d", .724, -.016);
      ribbon(ctx, band.points, "#cd000f", .474, -.044);
    }
    for (const strand of strands) {
      const {s, ink, width, offset} = strand;
      for (const pen of [back, front]) {
        pen.lineWidth = width;
        pen.strokeStyle = ink;
        pen.beginPath();
      }
      const curl = .419*(1-s*s) + offset + .125*Math.sin(s*7.7);
      let prev = null;
      for (const p of samples) {
        const dy = s*p.fan + curl*p.fold + s*s*p.ripple;
        const z = (curl*p.fan - s*p.fold)/w;
        const x = p.x + z * .253 * (p.x-w/2);
        const y = p.cy + dy*(1+z);
        const pen = p.plane ? front : back;
        if (prev && pen !== prev) {
          prev.lineTo(x, y);
          pen.moveTo(x, y);
        } else pen.lineTo(x, y);
        prev = pen;
      }
      back.stroke();
      front.stroke();
    }
    const glint = front.createLinearGradient(0,0,w,0);
    for (let j=0; j<=24; j++) {
      const light = pressure((beat - 1.31*j/24 + 2)%1);
      glint.addColorStop(j/24, `rgb(255 87 63 / ${.54*light})`);
    }
    for (const band of bands) ribbon(band.front ? front : back, band.points, glint, .484, -.022);
    for (const light of [false, true]) {
      for (const ctx of [front, back]) {
        ctx.fillStyle = light ? "#ffb681cf" : "#ff2636cf";
        ctx.beginPath();
      }
      for (const cell of cells) {
        if (cell.light !== light) continue;
        const pos = ((cell.phase + beat*cell.speed)%1)*(samples.length-1);
        const n = Math.floor(pos), f = pos-n;
        const a = samples[n], b = samples[n+1];
        const x = a.x + (b.x-a.x)*f;
        const s = cell.s;
        const curl = .419*(1-s*s)+.125*Math.sin(s*7.7);
        const v = a.cy + s*a.fan + curl*a.fold + a.ripple*s*s + cell.spread*a.r;
        const y = v*(1-f) + (b.cy + s*b.fan + curl*b.fold + b.ripple*s*s + cell.spread*b.r)*f;
        const ctx = a.plane ? front : back;
        const r = cell.radius*(.89+.33*a.wave);
        ctx.moveTo(x+r, y);
        ctx.arc(x, y, r, 0, Math.PI*2);
      }
      front.fill();
      back.fill();
    }
  }

  function canMove() {
    return visible && !motion.matches && !contrast.matches && !document.hidden && !stage.inert;
  }

  function play(now) {
    frame = null;
    if (!canMove()) return;
    if (!paused && last != null) {
      const elapsed = Math.max(0, now-last);
      beat += Math.min(100, elapsed)/duration;
      // Ease sustained rasterization pressure without touching the type,
      // changing the clock or making a single dropped frame change the art.
      if (!lighter && !change) {
        slowFrames = elapsed > 48 ? slowFrames + 1 : 0;
        if (slowFrames === 12) {
          lighter = true;
          mesh = geometry(measure());
        }
      }
    }
    last = now;
    if (change) morph(now);
    paint();
    if (!paused || change) frame = requestAnimationFrame(play);
  }

  function sync() {
    cancelAnimationFrame(frame);
    last = frame = null;
    if (change && !canMove()) finish();
    if (!back || !front || contrast.matches) {
      button.hidden = true;
      flow.classList.remove("live");
      return;
    }
    button.hidden = false;
    flow.classList.add("live");
    button.classList.toggle("still", paused || motion.matches);
    const action = motion.matches ? "Step through pulse" : paused ? "Play pulse" : "Pause pulse";
    button.setAttribute("aria-label", action);
    button.title = action;
    note.textContent = (motion.matches ? "Activate to step through the stills." : "Click the word to pause or resume.") +
      " Drag across it to adjust the pulse. Use the slider in Blood Sans to set a precise rate.";
    if (!visible || document.hidden || stage.inert) return;
    if (!flow.clientWidth || !flow.clientHeight) return;
    const word = measure();
    slowFrames = 0;
    if (motion.matches || !mesh || word.w !== mesh.w || word.h !== mesh.h) lighter = false;
    if (change && (word.w !== change.to.w || word.h !== change.to.h)) finish();
    mesh = geometry(change?.current || word);
    paint();
    if (canMove() && (!paused || change)) frame = requestAnimationFrame(play);
  }

  function toggle() {
    if (motion.matches) beat += .25;
    else paused = !paused;
    sync();
  }

  function underline() {
    const selected = cuts.querySelector('[aria-pressed="true"]');
    cuts.style.setProperty("--offset", selected.offsetLeft + "px");
    cuts.style.setProperty("--length", selected.offsetWidth + "px");
  }

  async function select(cut) {
    const ticket = ++chosen;
    const key = cut.dataset.cut;
    const family = cutsByName[key];
    if (document.fonts?.size) {
      try {
        await document.fonts.load(`700 64px "${family}"`);
      } catch {
        cut.disabled = true;
        return;
      }
    }
    if (chosen !== ticket || stage.dataset.cut === key) return;
    const current = cutsByName[stage.dataset.cut];
    const ready = document.fonts?.check(`700 64px "${current}"`) && masters[family] && masters[current];
    const from = ready && canMove() && back && front && (change?.current || measure(true));
    stage.dataset.cut = key;
    if (from) {
      change = { from, current: from, to: measure(true) };
      drawLetters(from);
      flow.classList.add("changing");
    }
    for (const option of cuts.children) option.setAttribute("aria-pressed", option === cut);
    cuts.classList.add("moving");
    underline();
    tryLink.dataset.family = key;
    tryLink.querySelector("span").textContent = "Try " + (key === "blood" ? "Blood" : cut.textContent);
    sync();
  }

  for (const cut of cuts.children) cut.addEventListener("click", () => select(cut));
  cuts.hidden = false;
  new ResizeObserver(underline).observe(cuts);
  underline();
  button.addEventListener("click", toggle);
  bpm.addEventListener("input", tempo);
  for (const step of steps) step.addEventListener("click", () => {
    bpm.stepUp(Number(step.dataset.step));
    tempo();
  });
  bpm.parentElement.hidden = false;
  tempo();

  flow.addEventListener("pointerdown", e => {
    if (!flow.classList.contains("live") || !e.isPrimary || e.button) return;
    flow.setPointerCapture(e.pointerId);
    drag = { id: e.pointerId, start: e.clientX, bpm: bpm.valueAsNumber, moved: false };
  });
  flow.addEventListener("pointermove", e => {
    if (drag?.id !== e.pointerId) return;
    const dx = e.clientX - drag.start;
    if (!drag.moved && Math.abs(dx) < 5) return;
    drag.moved = true;
    bpm.value = Math.round(drag.bpm + dx*210/flow.clientWidth);
    tempo();
    if (paused || motion.matches) {
      beat = bpm.valueAsNumber/23;
      paint();
    }
  });
  flow.addEventListener("pointerup", e => {
    if (drag?.id === e.pointerId && !drag.moved) toggle();
    drag = null;
  });
  flow.addEventListener("lostpointercapture", () => drag = null);
  const onView = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) loading ||= startClock();
      if (entry.target === flow) {
        visible = entry.isIntersecting;
        sync();
      }
    }
  });
  onView.observe(flow);
  onView.observe(bpm);
  const size = new ResizeObserver(() => { if (visible) sync(); });
  size.observe(flow);
  size.observe(title);
  // Reversing a collection switch can reactivate a still-visible stage.
  new MutationObserver(() => {
    if (!stage.inert && visible) sync();
  }).observe(stage, { attributeFilter: ["inert"] });
  stage.addEventListener("retire", () => {
    visible = false;
    drag = mesh = null;
    sync();
  });
  document.addEventListener("visibilitychange", sync);
  motion.addEventListener("change", sync);
  contrast.addEventListener("change", sync);
})();

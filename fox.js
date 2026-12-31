(() => {
  const sheet = document.querySelector(".woodcut");
  const title = sheet.querySelector("#fable-title");
  const button = sheet.querySelector("#find-fox");
  const canvas = sheet.querySelector("canvas");
  const ctx = canvas.getContext("2d", { alpha: false });
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const word = title.textContent;
  const font = '700 1000px "Fable"';
  const ink = "#0e0e0e", paper = "#fafafa";
  const clamp = n => Math.max(0, Math.min(1, n));
  const mix = (a, b, t) => a + (b - a) * t;
  const ramp = (t, start, end) => {
    const x = clamp((t - start) / (end - start));
    return x * x * (3 - 2 * x);
  };
  let frame, press, dragged, arrow, layout, pressure, cuts;
  let position = 0, blink = 0, direction = 1;

  function typeset(pen) {
    pen.font = font;
    pen.fontKerning = "normal";
    pen.fillStyle = ink;
  }

  function lettering() {
    typeset(ctx);
    const advance = text => ctx.measureText(text).width;
    const width = advance(word);
    const origin = index => width - advance(word.slice(index));
    function opening(index, left, top, w, h) {
      const image = document.createElement("canvas");
      const ratio = 512 / w;
      image.width = 512;
      image.height = Math.ceil(h * ratio);
      const pen = image.getContext("2d");
      typeset(pen);
      pen.scale(ratio, ratio);
      pen.fillText(word[index], -left, top);
      pen.globalCompositeOperation = "source-out";
      pen.fillStyle = paper;
      pen.fillRect(0, 0, w, h);
      return { image, x: origin(index) + left + w / 2, y: h / 2 - top, w, h };
    }
    return {
      width, tail: origin(1),
      leftEye: opening(1, 192, 249, 207, 189),
      rightEye: opening(4, 145, 433, 295, 198),
      nose: opening(2, 198, 431, 224, 364),
      leftEar: opening(2, 60, 732, 140, 45),
      rightEar: opening(3, 60, 732, 140, 45),
    };
  }

  function impression() {
    const mask = document.createElement("canvas");
    const ratio = 640 / Math.max(canvas.width, canvas.height);
    const w = mask.width = Math.ceil(canvas.width * ratio);
    const h = mask.height = Math.ceil(canvas.height * ratio);
    const pen = mask.getContext("2d", { willReadFrequently: true });
    typeset(pen);
    pen.translate(layout.x * ratio, layout.y * ratio);
    pen.scale(layout.scale * ratio, layout.scale * ratio);
    pen.fillText(word, 0, 0);
    const layer = pen.getImageData(0, 0, w, h);
    const distance = new Float32Array(w * h);
    const nearest = new Int32Array(w * h);
    function spread(i, neighbor) {
      const source = nearest[neighbor];
      if (source < 0) return;
      const dx = i % w - source % w;
      const dy = Math.floor(i / w) - Math.floor(source / w);
      const d = dx * dx + dy * dy;
      if (d < distance[i]) {
        distance[i] = d;
        nearest[i] = source;
      }
    }
    for (let i = 0; i < distance.length; i++) {
      nearest[i] = i;
      if (layer.data[4 * i + 3] >= 128) continue;
      nearest[i] = -1;
      distance[i] = Infinity;
      if (i % w) spread(i, i - 1);
      if (i >= w) spread(i, i - w);
    }
    for (let i = distance.length - 1; i >= 0; i--) {
      if ((i + 1) % w) spread(i, i + 1);
      if (i + w < distance.length) spread(i, i + w);
    }
    const arrival = [new Float32Array(w * h), new Float32Array(w * h)];
    const ranges = arrival.map((field, index) => {
      let start = Infinity, end = 0;
      for (let i = 0; i < field.length; i++) {
        const x = i % w, y = Math.floor(i / w);
        const value = .7 * (index ? x : w - x) + .09 * y + .56 * Math.sqrt(distance[i]);
        field[i] = value;
        start = Math.min(start, value);
        end = Math.max(end, value);
        layer.data[4 * i] = layer.data[4 * i + 1] = layer.data[4 * i + 2] = 14;
      }
      return [start, end + 1];
    });
    return progress => {
      const index = direction > 0 ? 1 : 0;
      const field = arrival[index];
      const front = mix(...ranges[index], progress);
      for (let i = 0; i < field.length; i++) layer.data[4 * i + 3] = 255 * (front - field[i]);
      pen.putImageData(layer, 0, 0);
      ctx.drawImage(mask, 0, 0, canvas.width, canvas.height);
    };
  }

  function print(t, shut = 0) {
    canvas.classList.toggle("inked", t > 0);
    position = t;
    blink = shut;
    const { x, y, scale, center, face } = layout;
    const sweep = ramp(t, .055, .64);
    ctx.fillStyle = sweep === 1 ? ink : paper;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    if (sweep < 1) {
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(scale, scale);
      ctx.fillStyle = ink;
      const turn = direction > 0 ? ramp(t, 0, .14) - ramp(t, .23, .37) : ramp(t, .3, .43) - ramp(t, .48, .6);
      if (turn) {
        ctx.fillText(word.slice(1), cuts.tail, 0);
        ctx.translate(cuts.tail / 2, 0);
        ctx.rotate(-.135 * turn);
        ctx.fillText(word[0], -cuts.tail / 2, 0);
      } else ctx.fillText(word, 0, 0);
      ctx.restore();
      if (sweep > 0) {
        pressure ??= impression();
        pressure(sweep);
      }
    }
    if (motion.matches) button.setAttribute("aria-pressed", String(t === 1));
    if (!t) return;
    const gather = ramp(t, .43, .98), perk = ramp(t, .455, .926);
    function reveal(part, dx, dy, degrees, size, progress, opening = 1) {
      const w = mix(part.w * scale, size * face, progress);
      const h = w * part.h / part.w;
      ctx.save();
      ctx.translate(mix(x + part.x * scale, canvas.width / 2 + dx * face, progress),
                    mix(y + part.y * scale, center + (dy + .065) * face, progress));
      ctx.rotate(degrees * Math.PI / 180 * progress);
      ctx.scale(1, opening);
      ctx.drawImage(part.image, -w / 2, -h / 2, w, h);
      ctx.restore();
    }
    const eyes = (1 - .94 * shut) * (1 - ramp(t, .635, .735) + ramp(t, .735, .87));
    reveal(cuts.leftEye, -.28, -.02, 25, .29, gather, (1 - .45 * gather) * eyes);
    reveal(cuts.rightEye, .28, -.02, -25, .295, gather, (t < .735 ? 1 : -.68) * eyes);
    reveal(cuts.nose, 0, .38, -90, .098, gather);
    reveal(cuts.leftEar, -.46, -.405, 53, .405, perk, 1 + .84 * perk);
    reveal(cuts.rightEar, .46 + .016 * shut, -.405 - .012 * shut, -55 + 8 * shut, .405, perk, 1 + .84 * perk);
  }

  function fit() {
    if (!sheet.clientWidth || !sheet.clientHeight) return;
    const density = Math.min(2, devicePixelRatio);
    const width = Math.round(sheet.clientWidth * density);
    const height = Math.round(sheet.clientHeight * density);
    if (layout && canvas.width === width && canvas.height === height) return;
    canvas.width = width;
    canvas.height = height;
    typeset(ctx);
    const center = (title.getBoundingClientRect().top - sheet.getBoundingClientRect().top + title.clientHeight / 2) * density;
    const scale = Math.min(.9 * canvas.width / cuts.width, title.clientHeight * density / 960);
    const face = Math.min(.62 * canvas.width, .72 * title.clientHeight * density);
    layout = { x: (canvas.width - cuts.width * scale) / 2, y: center + 378 * scale, scale, center, face };
    pressure = null;
    print(position, blink);
  }

  function pause() {
    cancelAnimationFrame(frame);
    frame = null;
  }

  function reset() {
    pause();
    press = arrow = null;
    direction = 1;
    button.removeAttribute("aria-pressed");
    if (layout) print(0);
  }

  function play(reveal) {
    pause();
    if (motion.matches) return print(reveal ? 1 : 0);
    const from = position, lid = blink, start = performance.now();
    const rise = reveal ? (1 - from) * 1120 : 0;
    const hold = reveal ? 1150 : 0;
    const fall = 950 * (reveal ? 1 : from);
    function next(time) {
      const t = Math.max(0, time - start);
      const opening = lid * (1 - ramp(t, 0, 85));
      if (t < rise) print(mix(from, 1, t / rise), opening);
      else if (t < rise + hold) {
        const elapsed = t - rise;
        const wink = Math.max(opening, ramp(elapsed, 412, 485) - ramp(elapsed, 508, 634));
        if (position !== 1 || wink !== blink) print(1, wink);
      } else if (t < rise + hold + fall) print((reveal ? 1 : from) * (1 - (t - rise - hold) / fall), opening);
      else return reset();
      frame = requestAnimationFrame(next);
    }
    frame = requestAnimationFrame(next);
  }

  function move(event) {
    if (press?.id !== event.pointerId) return;
    const dx = event.clientX - press.x;
    if (!dragged && (Math.abs(dx) < 5 || Math.abs(dx) < Math.abs(event.clientY - press.y))) return;
    if (!dragged && press.origin === 0) direction = Math.sign(dx);
    dragged = true;
    press.sign ??= press.origin === 1 ? -Math.sign(dx) : direction;
    const delta = dx / (sheet.clientWidth * .58);
    const t = clamp(press.origin + delta * press.sign);
    if (Math.abs(t - position) > .004) press.backwards = t < position;
    print(motion.matches ? Math.round(t) : t, press.lid * (1 - ramp(Math.abs(delta), 0, .09)));
  }

  function release(event) {
    if (press?.id !== event.pointerId) return;
    const { backwards } = press;
    press = null;
    if (event.type !== "pointerup") play(false);
    else if (dragged) play(motion.matches ? position === 1 : !backwards && position > .45);
  }

  async function mount() {
    const loaded = await document.fonts.load(font, word);
    if (!loaded.length) return;
    cuts = lettering();
    fit();
    title.classList.add("ready");
    canvas.hidden = button.hidden = false;
    new ResizeObserver(fit).observe(sheet);
    button.addEventListener("pointerdown", event => {
      if (!event.isPrimary || event.button !== 0) return;
      pause();
      arrow = null;
      button.setPointerCapture(event.pointerId);
      dragged = false;
      press = { id: event.pointerId, x: event.clientX, y: event.clientY, origin: position, lid: blink };
    });
    button.addEventListener("pointermove", move);
    for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) button.addEventListener(type, release);
    button.addEventListener("click", event => {
      if (!event.detail || !dragged) play(position < .5);
    });
    button.addEventListener("keydown", event => {
      if (event.key === "Escape") reset();
      if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
      event.preventDefault();
      if (press) return;
      arrow = event.key;
      pause();
      print(clamp(position + (event.key === "ArrowLeft" ? -1 : 1) * (motion.matches ? 1 : .1)));
    });
    button.addEventListener("keyup", event => {
      if (event.key !== arrow) return;
      arrow = null;
      if (!motion.matches) play(event.key === "ArrowRight");
    });
    button.addEventListener("blur", () => { if (arrow) reset(); });
    window.addEventListener("blur", reset);
    document.addEventListener("visibilitychange", () => { if (document.hidden) reset(); });
    motion.addEventListener("change", reset);
    sheet.closest(".collection").addEventListener("retire", reset);
  }

  if (!ctx || !document.fonts || !window.IntersectionObserver || !window.ResizeObserver) return;
  title.setAttribute("aria-busy", "true");
  const start = () => mount().catch(() => {
    canvas.hidden = button.hidden = true;
    title.classList.remove("ready");
  }).finally(() => title.removeAttribute("aria-busy"));
  if (location.hash === "#fable" && document.fonts.size) start();
  else {
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      observer.disconnect();
      start();
    }, { rootMargin: "240px" });
    observer.observe(title);
  }
})();

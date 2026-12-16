(() => {
  const root = document.documentElement;
  const header = document.querySelector(".masthead");
  const main = document.querySelector("main");
  const links = [...header.querySelectorAll(".collections a")];
  const canvas = document.querySelector("#ink");
  const pen = canvas.getContext("2d");
  const reduced = matchMedia("(prefers-reduced-motion: reduce), (forced-colors: active)");
  const stock = { astra: 8, codex: 244, opus: 222, fable: 250 };
  const titles = {
    astra: ["Astra", 400],
    codex: ["Codex Mono", 700],
    opus: ["Opus", 300, 400, 500, 700],
    fable: ["Fable", 700],
  };
  const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
  let active = document.getElementById(root.dataset.collection);
  let flight;
  let request = 0;

  function plate(section) {
    const size = 3;
    const width = Math.ceil(canvas.width / size), height = Math.ceil(canvas.height / size);
    const mask = document.createElement("canvas");
    mask.width = width;
    mask.height = height;
    const ctx = mask.getContext("2d", { willReadFrequently: true });
    const ratio = canvas.width / (size * canvas.clientWidth);
    ctx.scale(ratio, ratio);
    ctx.translate(0, -canvas.getBoundingClientRect().top);
    ctx.fillStyle = "white";
    ctx.textAlign = "center";
    function print(el, text, weight) {
      const css = getComputedStyle(el);
      const box = el.getBoundingClientRect();
      ctx.font = `${weight || css.fontWeight} ${css.fontSize} ${css.fontFamily}`;
      const metrics = ctx.measureText(text);
      const baseline = (metrics.fontBoundingBoxAscent - metrics.fontBoundingBoxDescent) / 2;
      ctx.fillText(text, box.x + box.width / 2, box.y + box.height / 2 + baseline);
    }
    const art = section.querySelector(".chamber canvas, .woodcut canvas");
    if (art && !art.hidden) {
      const rect = art.getBoundingClientRect();
      ctx.drawImage(art, rect.x, rect.y, rect.width, rect.height);
    } else if (section.id === "opus") {
      for (const letter of section.querySelectorAll("#opus-title > span")) {
        const cut = [...letter.children].find(layer => layer.style.opacity !== "0");
        print(letter, letter.textContent[0], cut?.style.fontWeight);
      }
    } else {
      const title = section.querySelector(".display, #fable-title");
      print(title, title.textContent);
    }
    const image = ctx.getImageData(0, 0, width, height);
    const pixels = new Uint32Array(image.data.buffer);
    const surface = art && !art.hidden;
    const black = section.id === "fable" && surface && (pixels[0] & 255) < 128;
    const tone = black ? 14 : stock[section.id];
    return { pixels, tone, width, height, size, negative: surface && !black, threshold: section.id === "codex" ? 26 : 100 };
  }

  function relief({ pixels, width: w, height: h, size, negative, threshold }) {
    const stride = canvas.width;
    const distance = new Float32Array(w * h);
    for (let y = 0, i = 0; y < h; y++) {
      for (let x = 0; x < w; x++, i++) {
        const value = pixels[i] & 255;
        const ink = (negative ? 255 - value : value) * (pixels[i] >>> 24) / 255;
        const sign = ink > threshold ? -1 : 1;
        let d = 80;
        if (x) d = Math.min(d, distance[i - 1] * sign + 1);
        if (y) {
          d = Math.min(d, distance[i - w] * sign + 1);
          if (x) d = Math.min(d, distance[i - w - 1] * sign + 1.414);
          if (x + 1 < w) d = Math.min(d, distance[i - w + 1] * sign + 1.414);
        }
        distance[i] = sign * Math.max(.5, d);
      }
    }
    for (let y = h - 1, i = w * h - 1; y >= 0; y--) {
      for (let x = w - 1; x >= 0; x--, i--) {
        const sign = Math.sign(distance[i]);
        let d = Math.abs(distance[i]);
        if (x + 1 < w) d = Math.min(d, distance[i + 1] * sign + 1);
        if (y + 1 < h) {
          d = Math.min(d, distance[i + w] * sign + 1);
          if (x) d = Math.min(d, distance[i + w - 1] * sign + 1.414);
          if (x + 1 < w) d = Math.min(d, distance[i + w + 1] * sign + 1.414);
        }
        distance[i] = sign * Math.max(.5, d);
      }
    }
    const smooth = new Float32Array(distance);
    for (let j = 0; j < 5; j++) {
      for (let i = w; i < distance.length - w; i++) {
        smooth[i] = (distance[i - w] + distance[i + w] + distance[i + 1] + distance[i - 1] + distance[i] * 2) / 6;
      }
      distance.set(smooth);
    }
    const field = new Float32Array(canvas.width * canvas.height);
    for (let y = 0, i = 0; y < canvas.height; y++) {
      const row = Math.floor(y / size) * w;
      const next = Math.min(row + w, distance.length - w);
      const t = y % size / size;
      for (let x = 0; x < stride; x++, i++) {
        const k = Math.floor(x / size), l = Math.min(k + 1, w - 1);
        const left = distance[row + k] * (1 - t) + distance[next + k] * t;
        const right = distance[row + l] * (1 - t) + distance[next + l] * t;
        field[i] = left * size + (right - left) * (x % size);
      }
    }
    return field;
  }

  function engrave(from, to, direction) {
    const w = canvas.width, h = canvas.height;
    const a = from.field, b = relief(to);
    const field = new Float32Array(w * h);
    const stock = new Uint8Array(w * h);
    const image = pen.createImageData(w, h);
    const pixels = new Uint32Array(image.data.buffer);
    const depth = Math.min(w * .6, h);
    const bends = Array.from({ length: h }, (_, y) => Math.round(w * .116 * Math.cos(y / h * 2 * Math.PI - Math.PI)));
    const length = Math.ceil(.88 * w);
    const offsets = new Float32Array(length), pull = new Float32Array(length);
    const opacity = new Uint32Array(length);
    const spacing = new Float32Array(length);
    for (let i = 0; i < length; i++) {
      const p = i / length;
      const mix = ease(p);
      const tension = 4 * mix * (1 - mix);
      offsets[i] = mix * depth * .235 - tension * depth * .115;
      pull[i] = tension;
      opacity[i] = Math.round(255 * ease(Math.min(i, length - i) / length * 5)) << 24;
      spacing[i] = 1 / (7 + 4 * tension);
    }
    return t => {
      const spread = from.layer ? Math.max(.001, Math.min(.62, t * 2.6, (1 - t) * 2.6)) : 1;
      const slope = direction * spread;
      const front = length / 2 + (t - .5) * (from.layer ? length : w * 2.15) + slope * w / 2;
      const cut = ((front - length / 2) / slope - bends[h - 1]) / w;
      for (let y = 0, i = 0; y < h; y++) {
        let phase = front - bends[y] * slope;
        for (let x = 0; x < w; x++, i++, phase -= slope) {
          const k = Math.round(phase);
          if (k <= 0) {
            pixels[i] = from.layer ? from.layer[i] : 0;
            field[i] = a[i];
            stock[i] = from.stock ? from.stock[i] : from.tone;
            continue;
          }
          if (k >= length) {
            pixels[i] = 0;
            field[i] = b[i];
            stock[i] = to.tone;
            continue;
          }
          const d1 = a[i] + offsets[k], d2 = b[i] + offsets[length - 1 - k];
          const weld = Math.max(0, 24 - Math.abs(d1 - d2));
          const d = Math.min(d1, d2) - weld * weld / 96;
          const paper = k < length / 2 ? (from.stock ? from.stock[i] : from.tone) : to.tone;
          let ink = d < 0 ? 1 : 0;
          const span = 1 + pull[k] * depth * .175;
          if (Math.abs(d) < span) {
            const edge = 1 - Math.abs(d) / span;
            const rings = Math.abs(d) * spacing[k];
            const lines = Math.max(0, Math.min(1, (Math.abs(rings - (rings | 0) - .5) - .39) * 8 + .5));
            ink += (d < 0 ? -1 : 1) * edge * lines;
          }
          const v = paper + (paper < 128 ? 255 - paper : 14 - paper) * ink;
          field[i] = d;
          stock[i] = paper;
          pixels[i] = opacity[k] | (v | 0) * 65793;
          if (from.layer && k < length / 5 && from.layer[i]) {
            const old = from.layer[i], alpha = pixels[i] >>> 24;
            const leftover = (old >>> 24) * (1 - alpha / 255);
            const value = (v * alpha + (old & 255) * leftover) / (alpha + leftover);
            pixels[i] = (alpha + leftover) << 24 | Math.round(value) * 65793;
          }
        }
      }
      pen.putImageData(image, 0, 0);
      return { layer: pixels, field, stock, cut };
    };
  }

  const collections = links.map(link => document.getElementById(link.hash.slice(1)));
  function expose(parts) {
    for (const section of collections) {
      if (section === active) continue;
      const strips = parts.filter(part => part.section === section);
      section.classList.toggle("leaving", strips.length > 0);
      section.style.clipPath = strips.length ? `polygon(${strips.map(({ left, right }) =>
        `${left * 100}% 0,${left * 100}% 100%,${right * 100}% 100%,${right * 100}% 0`).join(",")})` : "";
    }
  }

  function settle() {
    if (!flight) return;
    cancelAnimationFrame(flight.frame);
    expose([]);
    for (const section of collections) {
      if (section !== active) section.dispatchEvent(new Event("retire"));
    }
    flight = null;
    canvas.hidden = true;
    root.classList.remove("printing");
  }

  function change(next, animate) {
    if (active === next) return;
    const previous = active;
    const interrupted = flight;
    if (flight) cancelAnimationFrame(flight.frame);
    let from;
    if (animate && pen && !reduced.matches) {
      canvas.hidden = false;
      if (!interrupted) {
        const ratio = Math.min(devicePixelRatio, Math.sqrt(550000 / (canvas.clientWidth * canvas.clientHeight)));
        canvas.width = Math.round(canvas.clientWidth * ratio);
        canvas.height = Math.round(canvas.clientHeight * ratio);
      }
      from = interrupted?.painted || plate(previous);
      root.classList.add("printing");
    }
    active = next;
    root.dataset.collection = next.id;
    previous.inert = true;
    next.inert = false;
    next.classList.remove("leaving");
    next.style.clipPath = "";
    if (!from) {
      previous.dispatchEvent(new Event("retire"));
      return settle();
    }
    const parts = interrupted?.parts || [{ section: previous, left: 0, right: 1 }];
    expose(parts);
    const direction = collections.indexOf(next) > collections.indexOf(previous) ? 1 : -1;
    const start = performance.now();
    let print;
    function step(now) {
      const t = Math.max(0, (now - start) / (interrupted ? 555 : 850));
      if (t >= 1) return settle();
      if (!from.field) {
        from.field = relief(from);
        flight.frame = requestAnimationFrame(step);
        return;
      }
      if (!print) print = engrave(from, plate(next), direction);
      flight.painted = print(t);
      const cut = Math.min(1, Math.max(0, flight.painted.cut));
      const left = direction > 0 ? cut : 0, right = direction > 0 ? 1 : cut;
      flight.parts = parts.map(p => ({
        section: p.section, left: Math.max(left, p.left), right: Math.min(right, p.right),
      })).filter(p => p.left < p.right);
      flight.parts.push({ section: next, left: direction > 0 ? 0 : cut, right: direction > 0 ? cut : 1 });
      expose(flight.parts);
      flight.frame = requestAnimationFrame(step);
    }
    flight = { parts, painted: from, frame: requestAnimationFrame(step) };
  }

  function route(animate) {
    const ticket = ++request;
    const id = location.hash.slice(1);
    const target = document.getElementById(id) || document.body;
    const remembered = collections.find(section => section.id === history.state?.collection);
    const next = target.closest(".collection") || remembered || active;
    const opening = target === next || target === document.body;
    if (!opening) settle();
    if (opening) {
      scrollTo(0, 0);
      if (main.contains(document.activeElement)) {
        links[collections.indexOf(next)].focus({ preventScroll: true });
      }
    }
    header.removeAttribute("aria-busy");
    for (const link of links) {
      if (link.hash === "#" + next.id) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
    if (opening && animate && next !== active && document.fonts?.size) {
      const [name, ...weights] = titles[next.id];
      const pending = [...document.fonts].filter(face => face.family === name && face.style === "normal"
        && weights.includes(Number(face.weight)) && face.status !== "loaded");
      if (pending.length) {
        header.setAttribute("aria-busy", "true");
        Promise.allSettled(pending.map(face => face.load())).then(results => {
          if (ticket !== request) return;
          header.removeAttribute("aria-busy");
          change(next, !scrollY && results.every(result => result.status === "fulfilled"));
        });
        return;
      }
    }
    change(next, animate && opening);
    if (!opening) {
      target.scrollIntoView();
      if (animate) {
        if (!target.matches("input, select, button, textarea, a")) target.tabIndex = -1;
        target.focus({ preventScroll: true });
      }
    }
  }

  history.scrollRestoration = "manual";
  if (!history.state) history.replaceState({ collection: active.id }, "");
  document.addEventListener("click", event => {
    if (event.defaultPrevented || event.button || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const link = event.target.closest('a[href^="#"]');
    if (!link) return;
    if (link.hash !== location.hash) {
      const section = document.getElementById(link.hash.slice(1))?.closest(".collection") || active;
      try {
        history.pushState({ collection: section.id }, "", link.hash);
      } catch {
        return;
      }
    }
    event.preventDefault();
    if (link.closest("footer")) header.querySelector(".brand").focus({ preventScroll: true });
    route(true);
  });
  window.addEventListener("popstate", () => route(true));
  window.addEventListener("resize", settle);
  window.addEventListener("scroll", () => {
    root.classList.toggle("reading", scrollY > 0);
    if (scrollY > 0) settle();
  });
  main.addEventListener("pointerdown", settle, true);
  main.addEventListener("focusin", settle);
  document.addEventListener("visibilitychange", settle);
  reduced.addEventListener("change", settle);
  route(false);
})();

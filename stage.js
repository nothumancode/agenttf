(() => {
  const root = document.documentElement;
  const header = document.querySelector(".masthead");
  const main = document.querySelector("main");
  const links = [...header.querySelectorAll(".collections a")];
  const canvas = document.querySelector("#ink");
  const pen = canvas.getContext("2d");
  const reduced = matchMedia("(prefers-reduced-motion: reduce), (forced-colors: active)");
  const stock = { astra: 8, codex: 244, opus: 222, fable: 250, sonnet: 52, blood: 9 };
  const titles = {
    astra: ["Astra", 400],
    codex: ["Codex Mono", 700],
    opus: ["Opus", 300, 400, 500, 700],
    fable: ["Fable", 700],
    sonnet: ["Sonnet", 500],
    blood: ["Blood", 700],
  };
  const ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
  const impressions = new Map();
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
    } else if (section.querySelector(".flow.changing")) {
      // A collection change can arrive between two Blood cuts.
      const lettering = section.querySelector(".lettering");
      const rect = lettering.getBoundingClientRect();
      ctx.translate(rect.x, rect.y);
      ctx.fill(new Path2D(lettering.firstElementChild.getAttribute("d")));
    } else if (section.id === "opus") {
      for (const letter of section.querySelectorAll("#opus-title > span")) {
        const cut = [...letter.children].find(layer => layer.style.opacity !== "0");
        print(letter, letter.textContent[0], cut?.style.fontWeight);
      }
    } else {
      const title = section.querySelector(".display, #fable-title, #sonnet-title, #blood-title");
      print(title, title.textContent);
    }
    const image = ctx.getImageData(0, 0, width, height);
    const pixels = new Uint32Array(image.data.buffer);
    const surface = art && !art.hidden;
    const black = section.id === "fable" && surface && (pixels[0] & 255) < 128;
    const tone = black ? 14 : stock[section.id];
    return { section, pixels, tone, width, height, negative: surface && !black, threshold: section.id === "codex" ? 26 : 100 };
  }

  function matches(a, b) {
    if (a.length !== b.length) return false;
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
    return true;
  }

  function relief({ section, pixels, width: w, height: h, negative, threshold }) {
    const stride = canvas.width, rows = canvas.height;
    const last = impressions.get(section);
    impressions.delete(section);
    if (last && last.stride === stride && last.rows === rows && last.negative === negative &&
        matches(last.pixels, pixels)) {
      impressions.set(section, last);
      return last.field;
    }
    let distance = new Float32Array(w * h);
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
    let smooth = new Float32Array(distance);
    for (let j = 0; j < 5; j++) {
      for (let i = w; i < distance.length - w; i++) {
        smooth[i] = (distance[i - w] + distance[i + w] + distance[i + 1] + distance[i - 1] + distance[i] * 2) / 6;
      }
      const swap = distance;
      distance = smooth;
      smooth = swap;
    }
    const field = expand(distance, w, stride, rows);
    impressions.set(section, { stride, rows, negative, pixels, field });
    if (impressions.size > 4) impressions.delete(impressions.keys().next().value);
    return field;
  }

  function expand(distance, w, stride, rows) {
    const field = new Float32Array(stride * rows);
    for (let y = 0, i = 0; y < rows; y++) {
      const row = Math.floor(y / 3) * w;
      const next = Math.min(row + w, distance.length - w);
      const t = y % 3 / 3;
      const end = i + stride;
      let left = distance[row] * (1 - t) + distance[next] * t;
      for (let k = 1; k < w; k++) {
        const right = distance[row + k] * (1 - t) + distance[next + k] * t;
        const d = left * 3, step = right - left;
        field[i++] = d;
        field[i++] = d + step;
        field[i++] = d + step * 2;
        left = right;
      }
      while (i < end) field[i++] = left * 3;
    }
    return field;
  }

  function blend(a, b) {
    const weld = Math.max(0, 24 - Math.abs(a - b));
    return Math.min(a, b) - weld * weld / 96;
  }

  function shade(d, paper, span, spacing) {
    const radius = Math.abs(d);
    const ink = paper < 128 ? 255 : 14;
    if (radius >= span) return d < 0 ? ink : paper;
    const rings = radius * spacing;
    const lines = Math.max(0, Math.min(1, (Math.abs(rings - (rings | 0) - .5) - .39) * 8 + .5));
    const edge = (1 - radius / span) * lines;
    return paper + (ink - paper) * (d < 0 ? 1 - edge : edge);
  }

  function press({ field: a, stock: backing, layer }, { field: b }, pixels,
                 { offsets, spans, spacing, tones, opacity, bends, w, h }, front, slope) {
    const length = offsets.length;
    pixels.fill(0);
    for (let y = 0, row = 0; y < h; y++, row += w) {
      let phase = front - bends[y] * slope;
      let start = 0, end = w;
      if (!layer) {
        const first = Math.round(phase);
        start = Math.max(0, slope > 0 ? first - length + 1 : 1 - first);
        end = Math.min(w, slope > 0 ? first : length - first);
        phase = first - start * slope;
      }
      for (let i = row + start; i < row + end; i++, phase -= slope) {
        const k = (phase + .5) | 0;
        if (k <= 0) {
          pixels[i] = layer[i];
          continue;
        }
        if (k >= length) continue;
        const paper = backing && k < length / 2 ? backing[i] : tones[k];
        const d = blend(a[i] + offsets[k], b[i] + offsets[length - 1 - k]);
        const v = shade(d, paper, spans[k], spacing[k]);
        let color = opacity[k] | (v | 0) * 65793;
        if (layer && k < length / 5 && layer[i]) {
          const old = layer[i], alpha = color >>> 24;
          const leftover = (old >>> 24) * (1 - alpha / 255);
          const value = (v * alpha + (old & 255) * leftover) / (alpha + leftover);
          color = (alpha + leftover) << 24 | Math.round(value) * 65793;
        }
        pixels[i] = color;
      }
    }
  }

  function capture({ field: a, tone, stock: backing }, { field: b, tone: destination }, layer,
                   { offsets, bends, w, h }, front, slope) {
    const field = new Float32Array(w * h), stock = new Uint8Array(w * h);
    const length = offsets.length;
    for (let y = 0, i = 0; y < h; y++) {
      let phase = front - bends[y] * slope;
      for (let x = 0; x < w; x++, i++, phase -= slope) {
        const k = (phase + .5) | 0;
        field[i] = k <= 0 ? a[i] : k >= length ? b[i] : blend(a[i] + offsets[k], b[i] + offsets[length - 1 - k]);
        stock[i] = k < length / 2 ? (backing ? backing[i] : tone) : destination;
      }
    }
    return { layer, field, stock };
  }

  function engrave(from, to, direction) {
    if (from.capture) from = from.capture();
    const w = canvas.width, h = canvas.height;
    to.field = relief(to);
    const image = pen.createImageData(w, h);
    const pixels = new Uint32Array(image.data.buffer);
    const depth = Math.min(w * .6, h);
    const bends = Array.from({ length: h }, (_, y) => Math.round(w * .116 * Math.cos(y / h * 2 * Math.PI - Math.PI)));
    const length = Math.ceil(.88 * w);
    const offsets = new Float32Array(length), spans = new Float64Array(length);
    const opacity = new Uint32Array(length);
    const spacing = new Float32Array(length);
    const tones = new Uint8Array(length);
    for (let i = 0; i < length; i++) {
      const p = i / length;
      const mix = ease(p);
      const tension = 4 * mix * (1 - mix);
      offsets[i] = mix * depth * .235 - tension * depth * .115;
      spans[i] = 1 + Math.fround(tension) * depth * .175;
      opacity[i] = Math.round(255 * ease(Math.min(i, length - i) / length * 5)) << 24;
      spacing[i] = 1 / (7 + 4 * tension);
      tones[i] = i < length / 2 ? from.tone : to.tone;
    }
    const wave = { offsets, spans, spacing, tones, opacity, bends, w, h };
    return t => {
      const spread = from.layer ? Math.max(.001, Math.min(.62, t * 2.6, (1 - t) * 2.6)) : 1;
      const slope = direction * spread;
      const front = length / 2 + (t - .5) * (from.layer ? length : w * 2.15) + slope * w / 2;
      const cut = ((front - length / 2) / slope - bends[h - 1]) / w;
      press(from, to, pixels, wave, front, slope);
      pen.putImageData(image, 0, 0);
      return { capture: () => capture(from, to, pixels, wave, front, slope), cut };
    };
  }

  const collections = links.map(link => document.getElementById(link.hash.slice(1)));
  const papers = new Map(collections.map(section => {
    const paper = document.createElement("span");
    const value = stock[section.id];
    paper.className = "strip";
    paper.hidden = true;
    paper.setAttribute("aria-hidden", "true");
    paper.style.background = `rgb(${value} ${value} ${value})`;
    header.append(paper);
    return [section, { paper, clip: "" }];
  }));

  function expose(parts) {
    for (const section of collections) {
      const strips = section === active ? [] : parts.filter(part => part.section === section);
      const clip = strips.length ? `polygon(${strips.map(({ left, right }) =>
        `${left * 100}% 0,${left * 100}% 100%,${right * 100}% 100%,${right * 100}% 0`).join(",")})` : "";
      const state = papers.get(section);
      if (state.clip === clip) continue;
      if (!state.clip || !clip) {
        section.classList.toggle("leaving", strips.length > 0);
        state.paper.hidden = !clip;
      }
      state.clip = clip;
      section.style.clipPath = clip;
      state.paper.style.clipPath = clip;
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
        const w = canvas.clientWidth, h = canvas.clientHeight;
        const ratio = Math.min(devicePixelRatio, Math.sqrt(550000 / (w * h)));
        canvas.width = Math.round(w * ratio);
        canvas.height = Math.round(h * ratio);
      }
      from = interrupted?.painted || plate(previous);
      root.classList.add("printing");
    }
    active = next;
    root.dataset.collection = next.id;
    previous.inert = true;
    next.inert = false;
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
      if (!from.field && !from.capture) {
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
      const pending = [...document.fonts].filter(face => face.family.replace(/["']/g, "") === name && face.style === "normal"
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

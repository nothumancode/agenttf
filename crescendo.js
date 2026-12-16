(() => {
  const title = document.querySelector("#opus-title");
  const button = document.querySelector("#conduct");
  const cue = button.querySelector(".cue");
  const note = document.querySelector("#score-note");
  const description = note.textContent;
  const lines = document.querySelectorAll(".stave path");
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const activate = matchMedia("(pointer: fine)").matches ? "Click" : "Tap";
  const wipe = CSS.supports("mask-image", "linear-gradient(black, transparent)");
  const rest = [0, 1, 2, 3];
  const weights = [300, 400, 500, 700];
  const letters = [...title.children];
  let insets;
  let levels = rest;
  let frame = null;
  let press = null;
  let dragged = false;

  function mixCuts(letter, level) {
    const edge = (level % 1) * 116;
    for (const [index, layer] of [...letter.children].entries()) {
      const ink = Math.max(0, 1 - Math.abs(level - index));
      if (!wipe || ink === 0 || ink === 1) {
        layer.style.maskImage = "";
        layer.style.opacity = ink;
      } else {
        const [above, below] = index > level ? ["black", "transparent"] : ["transparent", "black"];
        layer.style.maskImage = `linear-gradient(204deg, ${above} ${edge - 16}%, ${below} ${edge}%)`;
        layer.style.opacity = 1;
      }
    }
  }

  function paint(next) {
    levels = next;
    const lift = next.map((level, i) => motion.matches ? 0 : level - rest[i]);
    const gaps = next.map((level, i) => insets[i].reduce((value, gap, j) =>
      value + gap * Math.max(0, 1 - Math.abs(level - j)), 0));
    let offset = gaps.reduce((sum, gap) => sum + gap, 0) / 2;
    letters.forEach((letter, i) => {
      letter.style.translate = `${offset - gaps[i] / 2}em ${-lift[i] * .024}em`;
      offset -= gaps[i];
      mixCuts(letter, next[i]);
    });
    const left = 34 * lift[0] + 26 * lift[1];
    const right = 26 * lift[2] + 34 * lift[3];
    lines.forEach((line, i) => {
      line.setAttribute("d", `M-5 ${178 + 8 * i} C325 ${195 + 6 * i - left} 550 ${362 + 8 * i - right} 1005 ${80 + 31 * i}`);
    });
  }

  function stop() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
  }

  function reset() {
    stop();
    press = null;
    paint(rest);
    cue.textContent = activate + (motion.matches ? " to change weight" : " or drag to conduct");
    note.textContent = motion.matches ? "Cycle through Light, Regular, Medium and Bold, then return to the four-weight setting." : description;
  }

  function ease(x) {
    const t = Math.max(0, Math.min(1, x));
    return t * t * (3 - 2 * t);
  }

  function pulse(beat) {
    return rest.map(i => 3 * ease(1 - Math.abs(i - beat) / 1.55));
  }

  function transition(duration, target) {
    stop();
    const start = performance.now();
    const from = levels;
    function step(now) {
      const elapsed = Math.max(0, now - start);
      const t = Math.min(1, elapsed / duration);
      const mix = ease(elapsed / Math.min(200, duration));
      paint(target(t).map((level, i) => from[i] + (level - from[i]) * mix));
      frame = t < 1 ? requestAnimationFrame(step) : null;
    }
    frame = requestAnimationFrame(step);
  }

  function play(start = -1) {
    const travel = (4 - start) * 350;
    transition(travel + 450, t => {
      const time = t * (travel + 450);
      const resolve = ease((time - travel) / 450);
      return pulse(start + time / 350).map((level, i) => level + (rest[i] - level) * resolve);
    });
  }

  function select(index) {
    paint(rest.map(() => index));
    cue.textContent = ["Light", "Regular", "Medium", "Bold"][index] + " · " + activate + " to change";
  }

  function move(event) {
    if (event.pointerId !== press?.id || (!dragged && Math.abs(press.x - event.clientX) < 4)) return;
    const { left, width } = title.getBoundingClientRect();
    dragged = true;
    press.beat = Math.max(0, Math.min(3, (event.clientX - left) / width * 4 - .5));
    if (motion.matches) return select(Math.round(press.beat));
    const chord = pulse(press.beat).map(Math.round);
    if (press.chord?.every((level, i) => level === chord[i])) return;
    press.chord = chord;
    transition(120, () => chord);
  }

  function release(event) {
    if (event.pointerId !== press?.id) return;
    if (!motion.matches) {
      if (dragged) play(press.beat);
      else if (event.type !== "pointerup") transition(260, () => rest);
    }
    press = null;
  }

  async function mount() {
    const cuts = await Promise.all(weights.map(weight => document.fonts.load(`${weight} 64px Opus`, "Opus")));
    if (cuts.some(faces => !faces.length)) return;
    if (!title.offsetWidth) {
      observer.observe(title);
      return;
    }
    for (const letter of letters) {
      letter.replaceChildren(...weights.map(weight => {
        const layer = document.createElement("span");
        layer.textContent = letter.textContent;
        layer.style.fontWeight = weight;
        return layer;
      }));
    }
    const em = parseFloat(getComputedStyle(title).fontSize);
    insets = letters.map(letter => {
      const width = letter.getBoundingClientRect().width;
      return [...letter.children].map(layer => (width - layer.getBoundingClientRect().width) / em);
    });
    title.classList.add("set");
    reset();
    button.hidden = false;
    button.addEventListener("pointerdown", event => {
      if (!event.isPrimary || event.button !== 0) return;
      stop();
      button.setPointerCapture(event.pointerId);
      press = { id: event.pointerId, x: event.clientX };
      dragged = false;
    });
    button.addEventListener("pointermove", move);
    button.addEventListener("pointerup", release);
    button.addEventListener("pointercancel", release);
    button.addEventListener("lostpointercapture", release);
    button.addEventListener("click", event => {
      if (event.detail && dragged) return;
      if (!motion.matches) play();
      else if (levels[0] === 3) reset();
      else select(levels === rest ? 0 : levels[0] + 1);
    });
    motion.addEventListener("change", reset);
    title.closest(".collection").addEventListener("retire", reset);
    window.addEventListener("blur", reset);
    document.addEventListener("visibilitychange", () => { if (document.hidden) reset(); });
  }

  if (!document.fonts || !window.IntersectionObserver) return;
  title.setAttribute("aria-busy", "true");
  const observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return;
    observer.disconnect();
    mount().catch(() => { button.hidden = true; }).finally(() => title.removeAttribute("aria-busy"));
  }, { rootMargin: "240px" });
  observer.observe(title);
})();

(() => {
  const stage = document.querySelector(".metre");
  const title = stage.querySelector("#sonnet-title");
  const verse = stage.querySelector(".verse");
  const strokes = stage.querySelector(".strokes");
  const button = stage.querySelector("#beat");
  const cue = button.querySelector(".cue");
  const syllables = [...verse.children];
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const activate = matchMedia("(pointer: fine)").matches ? "Click" : "Tap";
  const measure = 640;
  const cuts = [
    [[-30, 1000], [505, 1000], [505, 500], [264, 500], [264, 215], [-30, 215]],
    [[260, 500], [505, 500], [505, -300], [-30, -300], [-30, 215], [260, 215]],
    [[505, 1000], [787, 1000], [787, -300], [505, -300]],
    [[783, 1000], [1110, 1000], [1110, -300], [783, -300]],
    [[1110, 1000], [1218, 1000], [1218, -300], [1110, -300]],
    [[1214, 1000], [1690, 1000], [1690, -300], [1214, -300]],
    [[1690, 1000], [1798, 1000], [1798, -300], [1690, -300]],
    [[1794, 1000], [2255, 1000], [2255, -300], [1794, -300]],
    [[2255, 1000], [2509, 1000], [2509, 300], [2354, 300], [2354, 190], [2755, 190], [2755, -300], [2255, -300]],
    [[2505, 1000], [2755, 1000], [2755, 190], [2350, 190], [2350, 300], [2505, 300]],
    [[2755, 1000], [3250, 1000], [3250, -300], [2755, -300]],
  ];
  const starts = [28, 260, 560, 783, 1146, 1214, 1726, 1794, 2279, 2505, 2790];
  const end = cuts.length;
  let layers = [];
  let count = end;
  let foot = measure;
  let due = 0, tapped = 0, struck = 0;
  let frame = null, press = null, dragged = false;

  const scanning = () => stage.classList.contains("scanning");

  function sound(next) {
    if (next > count && next % 2 === 0) struck = performance.now();
    count = next;
    for (const row of [layers, syllables]) {
      row.forEach((element, i) => element.classList.toggle("on", i < next));
    }
  }

  function stop() {
    cancelAnimationFrame(frame);
    frame = null;
  }

  function rest() {
    stop();
    press = null;
    stage.classList.remove("scanning");
    stage.classList.add("whole");
    sound(end);
    button.removeAttribute("aria-pressed");
    cue.textContent = activate + (motion.matches ? " to mark the beat" : " in time or drag");
  }

  function scan(next) {
    stage.classList.add("scanning");
    stage.classList.remove("whole");
    sound(next);
  }

  function pause() {
    if (count === end) return 760;
    return foot * (count % 2 || count === end - 1 ? .42 : .58);
  }

  function follow(delay) {
    stop();
    due = performance.now() + delay;
    function step(now) {
      if (now >= due) {
        if (count < end) sound(count + 1);
        else if (!stage.classList.contains("whole")) stage.classList.add("whole");
        else return rest();
        due = now + (stage.classList.contains("whole") ? 460 : pause());
      }
      frame = requestAnimationFrame(step);
    }
    frame = requestAnimationFrame(step);
  }

  function tap() {
    if (motion.matches) {
      if (scanning()) return rest();
      scan(end);
      return button.setAttribute("aria-pressed", "true");
    }
    const now = performance.now();
    const held = frame === null;
    if (!scanning() || count >= end - 1) {
      foot = measure;
      scan(0);
      follow(170);
    } else {
      foot = held ? measure : Math.max(240, Math.min(1200, now - tapped));
      const answered = count && count % 2 === 0 && now - struck < foot * .4;
      if (!answered) sound(count + 2 - count % 2);
      follow(pause());
    }
    tapped = now;
  }

  function reach({ clientX, clientY }) {
    const word = title.getBoundingClientRect();
    if (clientY < word.bottom) {
      const x = (clientX - word.left) / parseFloat(getComputedStyle(title).fontSize) * 1000;
      return starts.filter(start => start <= x).length;
    }
    return syllables.filter(syllable => syllable.getBoundingClientRect().left <= clientX).length;
  }

  function move(event) {
    if (event.pointerId !== press?.id) return;
    const dx = Math.abs(event.clientX - press.x);
    if (!dragged && (dx < 5 || dx < Math.abs(event.clientY - press.y))) return;
    if (!dragged) stop();
    dragged = true;
    const next = reach(event);
    if (!scanning() || next !== count) scan(next);
  }

  function release(event) {
    if (event.pointerId !== press?.id) return;
    press = null;
    if (!dragged) return;
    if (motion.matches) {
      scan(end);
      return button.setAttribute("aria-pressed", "true");
    }
    foot = measure;
    follow(count === end ? pause() : 140);
  }

  async function mount() {
    const faces = [[title, "500 1em Sonnet"], [verse, '400 1em "Sonnet Serif"']].map(async ([element, font]) => {
      const loaded = await document.fonts.load(font, element.textContent).catch(() => []);
      element.removeAttribute("aria-busy");
      return loaded.length;
    });
    if (!(await faces[0])) return;
    layers = cuts.map((points, i) => {
      const layer = document.createElement("span");
      layer.textContent = title.textContent;
      layer.className = syllables[i].className;
      layer.style.clipPath = `polygon(${points.map(([x, y]) => `${x / 1000}em ${(980 - y) / 1000}em`).join()})`;
      return layer;
    });
    strokes.replaceChildren(...layers);
    rest();
    button.hidden = false;
    button.addEventListener("pointerdown", event => {
      if (!event.isPrimary || event.button !== 0) return;
      button.setPointerCapture(event.pointerId);
      press = { id: event.pointerId, x: event.clientX, y: event.clientY };
      dragged = false;
    });
    button.addEventListener("pointermove", move);
    for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) button.addEventListener(type, release);
    button.addEventListener("click", event => {
      if (!event.detail || !dragged) tap();
    });
    button.addEventListener("keydown", event => {
      if (event.key === "Escape") rest();
      if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
      event.preventDefault();
      if (press) return;
      stop();
      const right = event.key === "ArrowRight";
      const from = !scanning() && right ? 0 : count;
      scan(Math.max(0, Math.min(end, from + (right ? 1 : -1))));
    });
    button.addEventListener("blur", () => { if (frame === null) rest(); });
    window.addEventListener("blur", rest);
    document.addEventListener("visibilitychange", () => { if (document.hidden) rest(); });
    motion.addEventListener("change", rest);
    stage.closest(".collection").addEventListener("retire", rest);
  }

  if (!document.fonts || !window.IntersectionObserver) return;
  for (const element of [title, verse]) element.setAttribute("aria-busy", "true");
  const observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return;
    observer.disconnect();
    mount();
  }, { rootMargin: "240px" });
  observer.observe(stage);
})();

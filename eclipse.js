(() => {
  const sky = document.querySelector(".sky");
  const canvas = sky.querySelector("canvas");
  const position = document.querySelector("#position");
  const context = canvas.getContext("2d");
  const font = '500px "Astra"';
  if (!context || !document.fonts) return;

  function measureO() {
    const mask = sky.querySelector(".engraving");
    mask.width = mask.height = 800;
    const pen = mask.getContext("2d", { willReadFrequently: true });
    pen.font = font;
    const m = pen.measureText("O");
    const height = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent;
    pen.translate(400, 400);
    pen.scale(500 / height, 500 / height);
    const left = (m.actualBoundingBoxLeft - m.actualBoundingBoxRight) / 2;
    const baseline = (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2;
    pen.fillText("O", left, baseline);
    const ink = pen.getImageData(0, 0, 800, 800).data;
    pen.globalCompositeOperation = "source-in";
    pen.fillStyle = "#777";
    pen.fillRect(-400, -400, 800, 800);
    pen.globalCompositeOperation = "source-atop";
    pen.fillStyle = "#101010";
    for (let y = -240; y < 240; y += 4) pen.fillRect(-400, y, 800, 2.5);
    pen.strokeStyle = "#fff";
    pen.globalCompositeOperation = "source-over";
    pen.strokeText("O", left, baseline);
    return ink;
  }

  function illuminate() {
    const ink = measureO();
    const size = 1200;
    canvas.width = canvas.height = size;
    const image = context.createImageData(size, size);
    const pixels = image.data;
    let seed = 123;
    function random() {
      seed = Math.imul(seed, 1664525) + 1013904223 | 0;
      return (seed >>> 0) / 4294967296;
    }
    for (let i = 0; i < 4096; i++) {
      const theta = (i / 4096 - .5) * 2 * Math.PI;
      const dx = Math.cos(theta), dy = Math.sin(theta);
      let edge = 299;
      while (edge > 0) {
        const index = Math.floor(400 + edge * dy) * 800 + Math.floor(400 + edge * dx);
        if (ink[index * 4 + 3] > 100) break;
        edge--;
      }
      if (!edge) continue;
      const light = -dx * .55 - dy * .835;
      const power = .06 + .95 * Math.max(0, light) ** 3 + .58 * Math.max(0, -light) ** 3;
      const ray = .85 + random() * .3;
      for (let distance = -6; distance < 400 - edge; distance += .5) {
        const radius = (edge + distance) * 1.5;
        const x = Math.floor(600 + dx * radius);
        const y = Math.floor(600 + dy * radius);
        const d = Math.max(0, distance);
        const hairline = Math.min(1, distance + 1 + 3 * power, 2 - distance);
        const grain = random();
        const dust = grain > .966 ? (grain - .966) * 22 : 0;
        const corona = power * ray * (2.1 / (1 + d * .18) + .35 / (1 + d * .023));
        const fade = Math.max(0, 1 - d / 118);
        const glow = (corona * (.55 + .72 * grain) + dust) * fade * Math.min(1, distance + 1);
        const value = Math.max(glow, hairline * (.3 + power));
        const p = (y * size + x) * 4;
        pixels[p] = pixels[p + 1] = pixels[p + 2] = 255;
        pixels[p + 3] = value * 255;
      }
    }
    context.putImageData(image, 0, 0);
  }

  let press;
  function move() {
    const value = position.valueAsNumber;
    sky.style.setProperty("--offset", value * .42 + "cqw");
    sky.style.setProperty("--angle", value * .28 + "deg");
    sky.style.setProperty("--exposure", Math.min(.84, Math.abs(value) * .018));
    const phase = (value * .9 + 45) * Math.PI / 180;
    sky.style.setProperty("--x", 50 + Math.cos(phase) * 50 + "%");
    sky.style.setProperty("--y", 50 - Math.sin(phase) * 50 + "%");
    position.setAttribute("aria-valuetext", value === 0 ? "Center" : Math.abs(value) + "% " + (value < 0 ? "left" : "right"));
  }

  async function mount() {
    const loaded = await document.fonts.load(font, "ASTRAO*");
    if (!loaded.length) return;
    context.font = font;
    const width = context.measureText("ASTRA").width;
    sky.querySelector(".display").style.fontSize = 89 * 500 / width + "cqw";
    illuminate();
    document.querySelector(".transit").hidden = false;
    sky.classList.add("ready");
    move();
    position.addEventListener("input", move);
    sky.addEventListener("pointerdown", event => {
      if (!event.isPrimary || event.button !== 0) return;
      sky.setPointerCapture(event.pointerId);
      press = { x: event.clientX, value: position.valueAsNumber };
    });
    sky.addEventListener("pointermove", event => {
      if (!event.isPrimary || !sky.hasPointerCapture(event.pointerId)) return;
      position.value = press.value + (event.clientX - press.x) / (.0042 * sky.clientWidth);
      move();
    });
  }

  const start = () => mount().catch(() => { document.querySelector(".transit").hidden = true; });
  if (document.fonts.size) start();
  else window.addEventListener("load", start, { once: true });
})();

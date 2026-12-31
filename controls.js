(() => {
  const sample = document.querySelector("#sample");
  const family = document.querySelector("#family");
  const style = document.querySelector("#style");
  const size = document.querySelector("#size");
  const sizeValue = document.querySelector("#size-value");
  const reset = document.querySelector("#reset");
  const detail = document.querySelector("#detail");
  const weights = document.querySelector("#weights");
  const compareSize = document.querySelector("#compare-size");
  const compact = matchMedia("(max-width: 1150px)");
  const proofs = {
    astra: {
      text: sample.defaultValue,
      comparison: "Orbit",
      detail: detail.textContent,
      size: Math.max(40, Math.min(96, Math.round(window.innerWidth / 17))),
    },
    "astra-sans": {
      text: "Onde começa o céu?\nAt the edge of São João, the last streetlight goes out.",
      comparison: "Onde começa o céu?",
      detail: "In Astra Sans, O and o close into continuous curves. Compare “Onde” with the split letters in Astra and Astra Mono.",
      size: 18,
    },
    "astra-mono": {
      text: "$ printf '0O 1Il| rn/m\\n'\n0O 1Il| rn/m",
      comparison: "0O 1Il| rn/m",
      detail: "The O splits into two arcs. A lens sits inside the closed zero. Each takes one cell.",
      size: 16,
    },
    mono: {
      text: "$ printf '0O 1Il rn m\\n'\n0O 1Il rn m",
      comparison: "0O 1Il rn m",
      detail: "The stroke inside the zero floats clear of both sides. Compare rn with m, two cells against one.",
      size: 20,
    },
    sans: {
      text: "New observation\nSave as draft (2 files)",
      comparison: "New observation",
      detail: "The open ends of c and e leave a little more room inside small labels.",
      size: 18,
    },
    serif: {
      text: "At 06:40, the cursor stops at the end of a line. We notice the word before we notice its letters.",
      comparison: "The hour: 06:40",
      detail: "Serif’s text figures rise and fall like lowercase letters. Compare the heights of 0 and 6.",
      size: 22,
    },
    opus: {
      text: "Opus. Quase silêncio.\nOne more bar.",
      comparison: "Quase silêncio.",
      detail: "Every round letter keeps still outside and turns inside: compare the O, p and e. Turned half way round, the s lands on itself.",
      size: Math.max(32, Math.min(84, Math.round(window.innerWidth / 18))),
    },
    "opus-mono": {
      text: "4/4  1  &  2  &  3  &  4  &\n01   E5 C5 A4 E4 E4 A4 C5 E5",
      comparison: "01  E5 C5 A4 E4",
      detail: "A tilted dot marks the zero. Change the weight or slant and the notes stay under the count.",
      size: 16,
    },
    "opus-sans": {
      text: "Open rehearsal · 19:30\nBalcony, row M · Seats 12–13",
      comparison: "Seats 12–13",
      detail: "The digits take equal space. Try changing 19:30 to 11:11, then look for the turn at the foot of the l in Balcony.",
      size: 18,
    },
    "opus-serif": {
      text: "The girl in row M follows the tune back to the first violin.",
      comparison: "The girl in row M",
      detail: "Switch from upright to italic to see the two storeys of the a in back become one.",
      size: 22,
    },
    fable: {
      text: "fable",
      comparison: "fable",
      detail: "Look at the white shapes inside the a and e, then at the tops of the b and l.",
      size: Math.max(48, Math.min(96, Math.round(window.innerWidth / 12))),
    },
    "fable-mono": {
      text: "$ tail -2 orchard.log\n05:43  apple     12\n05:44  cherry    16",
      comparison: "05:43  apple",
      detail: "Compare the two rows. A space, a zero and a lowercase l each take one cell.",
      size: 18,
    },
    "fable-sans": {
      text: "East gate\n2 sightings before sunrise",
      comparison: "East gate",
      detail: "Compare the openings of the e and a in “East gate” at label size.",
      size: 18,
    },
    "fable-serif": {
      text: "At the far gate Mouse was waiting. “How did you find me?” asked Fox.",
      comparison: "The far gate",
      detail: "Compare the rhythm of the upright and italic in the same line of prose.",
      size: 20,
    },
    sonnet: {
      text: "Shall I compare thee\nto a summer’s day?",
      comparison: "Shall I compare",
      detail: "In every n, m and h the first stroke is light and the next is heavy. The t and l take one even beat.",
      size: Math.max(32, Math.min(84, Math.round(window.innerWidth / 18))),
    },
    "sonnet-mono": {
      text: "x   /   x     /   x /   x  /     x  /\nI know your step before I hear the key:",
      comparison: "I know your step",
      detail: "Each mark sits over its syllable because every character takes one cell. Change the weight or slant and they stay there.",
      size: 16,
    },
    "sonnet-sans": {
      text: "Stair light: off\nRadios low after 22:00",
      comparison: "Radios low after 22:00",
      detail: "The l turns at its foot, so it never reads as a capital I. The digits take equal space.",
      size: 18,
    },
    "sonnet-serif": {
      text: "I know your step before I hear the key: a light foot first, and then a heavy one.",
      comparison: "A light foot first",
      detail: "Switch to italic. The a in heavy drops to one storey and the letters lead in with a hairline.",
      size: 22,
    },
    blood: {
      text: "BLOOD\nEvery drop counts.",
      comparison: "Blood",
      detail: "Both O’s hold a drop of open space. Look for the same point inside b, d and p.",
      size: Math.max(48, Math.min(112, Math.round(window.innerWidth / 9))),
    },
    "blood-mono": {
      text: 'test "at rest" {\n    assert interval(72) == 833\n}\n// 0O  1Il|  rn m  !=  =>',
      comparison: "0O 1Il| rn m ->",
      detail: "The drop inside zero stays clear of its outline. Change weight or slant and every character still takes one cell.",
      size: 17,
    },
    "blood-sans": {
      text: "Pulse rate · 72 bpm\n833 milliseconds between beats.",
      comparison: "Pulse rate · 72 bpm",
      detail: "The digits are equally wide. Compare the curved foot of l with the straight stem of i and the rising cut on t.",
      size: 26,
    },
    "blood-serif": {
      text: "At the first beat, a thread passes through the eye of the letter. At the second, it pulls tight.",
      comparison: "At the first beat",
      detail: "Watch the two loops of g in “through” become a single bowl and a sweeping tail in italic.",
      size: 23,
    },
  };
  let edited = false;
  let resized = false;
  let selection = 0;
  let displayed = "";
  const faces = window.FontFace?.prototype.load ? Array.from(document.fonts || []) : [];

  const options = Array.from(style.options);
  const rows = options.filter(option => option.dataset.slant === "normal").map(option => {
    const italic = options.find(other => other.dataset.weight === option.dataset.weight && other.dataset.slant === "italic");
    const button = document.createElement("button");
    button.type = "button";
    const label = document.createElement("span");
    label.textContent = option.dataset.weight + " " + option.textContent;
    const preview = document.createElement("span");
    preview.className = "preview";
    preview.setAttribute("aria-hidden", "true");
    button.append(label, preview);
    button.addEventListener("click", () => {
      style.value = style.selectedOptions[0].dataset.slant === "italic" ? italic.value : option.value;
      setFace();
    });
    weights.append(button);
    return { button, preview, option, italic };
  });

  function comparisonText() {
    const proof = proofs[family.value];
    if (!edited) return compact.matches ? proof.comparison : proof.text;
    return sample.value.trim().slice(0, 160) || proof.comparison;
  }

  function updatePreviews() {
    const text = comparisonText();
    for (const { preview } of rows) {
      if (preview.style.fontFamily) preview.textContent = text;
    }
  }

  function setSize() {
    sample.style.fontSize = size.value + "px";
    sizeValue.value = size.value + " px";
    size.setAttribute("aria-valuetext", size.value + " pixels");
  }

  // Keep the real text control live. Slide out the previous setting, then
  // bring each new line into focus. Editing ends the transition immediately.
  const still = matchMedia("(prefers-reduced-motion: reduce), (forced-colors: active)");
  const transitions = new Set();
  function stopTransitions() {
    for (const stop of transitions) stop();
  }

  function previousSetting(element, family, weight, slant) {
    const old = element.style;
    if (still.matches || !element.animate || !old.fontFamily || document.hidden ||
        (old.fontFamily === family && old.fontWeight === weight && old.fontStyle === slant)) return;
    const rect = element.getBoundingClientRect();
    if (!rect.width || rect.top >= innerHeight || rect.bottom <= 0) return;
    const area = element.parentElement;
    const height = area.offsetHeight;
    const prior = element.cloneNode(true);
    prior.removeAttribute("id");
    prior.removeAttribute("aria-describedby");
    prior.setAttribute("aria-hidden", "true");
    prior.inert = true;
    prior.className = "previous-proof";
    Object.assign(prior.style, {
      top: element.offsetTop + "px", left: element.offsetLeft + "px",
      width: rect.width + "px", height: rect.height + "px", margin: 0,
    });
    const scroll = element.scrollTop;
    return () => {
      area.append(prior);
      prior.scrollTop = scroll;
      const delay = element === sample ? 0 : 18 * rows.findIndex(row => row.preview === element);
      const before = prior.animate({ opacity: [1, 0], transform: ["none", "translateY(-6px)"] },
        { duration: 104, delay, easing: "ease-in", fill: "both" });
      const after = element.animate({ opacity: [0, 1], transform: ["translateY(7px)", "none"] },
        { duration: 234, delay: 92 + delay, easing: "cubic-bezier(.2,.7,.2,1)", fill: "backwards" });
      const resize = element === sample && height !== area.offsetHeight
        ? area.animate({ height: [height + "px", area.offsetHeight + "px"] },
          { duration: 316, easing: "cubic-bezier(.42,0,.17,1)" }) : null;
      function stop() {
        before.cancel();
        after.cancel();
        resize?.cancel();
        prior.remove();
        transitions.delete(stop);
      }
      after.onfinish = stop;
      transitions.add(stop);
    };
  }

  for (const event of ["input", "focus", "pointerdown"]) sample.addEventListener(event, stopTransitions);
  size.addEventListener("input", stopTransitions);
  still.addEventListener("change", stopTransitions);
  window.addEventListener("resize", stopTransitions);
  document.addEventListener("visibilitychange", stopTransitions);

  function setFace() {
    stopTransitions();
    const request = ++selection;
    const key = family.value;
    const proof = proofs[key];
    const name = family.selectedOptions[0].textContent;
    const selected = style.selectedOptions[0];
    const label = name + " " + selected.textContent;
    const isItalic = selected.dataset.slant === "italic";
    const px = ["astra", "fable", "sonnet", "blood"].includes(key) ? 40 : 16;

    async function show(element, option) {
      const { weight, slant } = option.dataset;
      const face = faces.find(f => f.family.replace(/["']/g, "") === name && f.weight === weight && f.style === slant);
      if (faces.length && face?.status !== "loaded") {
        if (element === sample) detail.textContent = "Loading " + label + "…";
        else compareSize.textContent = "Loading…";
        const loaded = face && await face.load().catch(() => null);
        if (request !== selection) return;
        if (!loaded) {
          if (element === sample) {
            sample.removeAttribute("aria-busy");
            detail.textContent = label + " is unavailable. Showing " + (displayed || "browser text") + ".";
          } else {
            element.removeAttribute("style");
            element.textContent = "Unavailable";
          }
          return;
        }
      }
      const font = "var(--" + key + ")";
      const reveal = previousSetting(element, font, weight, slant);
      element.style.fontFamily = font;
      element.style.fontWeight = weight;
      element.style.fontStyle = slant;
      if (element === sample) {
        if (!resized) {
          size.value = proof.size;
          setSize();
        }
        if (!edited) sample.value = proof.text;
        displayed = label;
        detail.textContent = proof.detail;
        sample.removeAttribute("aria-busy");
      } else {
        element.style.fontSize = px + "px";
        element.textContent = comparisonText();
      }
      reveal?.();
    }

    show(sample, selected);
    const previews = rows.map(({ button, preview, option, italic }) => {
      button.setAttribute("aria-pressed", option.selected || italic.selected);
      return show(preview, isItalic ? italic : option);
    });
    Promise.all(previews).then(() => {
      if (request === selection) compareSize.textContent = (isItalic ? "Italic" : "Upright") + " · " + px + " px";
    });
  }

  for (const link of document.querySelectorAll("[data-family]")) {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
      family.value = link.dataset.family;
      setFace();
    });
  }
  family.addEventListener("change", setFace);
  style.addEventListener("change", setFace);
  size.addEventListener("input", () => {
    resized = true;
    setSize();
  });
  sample.addEventListener("input", () => {
    edited = true;
    updatePreviews();
  });
  reset.addEventListener("click", () => {
    sample.value = proofs[family.value].text;
    edited = false;
    updatePreviews();
    sample.focus();
  });
  if (document.documentElement.dataset.collection === "blood") {
    const key = location.hash.slice(1);
    family.value = key.startsWith("blood-") && Object.hasOwn(proofs, key) ? key : "blood";
  }
  size.value = proofs[family.value].size;
  setSize();
  setFace();
  document.querySelector(".settings").hidden = false;
  document.querySelector(".comparison").hidden = false;
  compact.addEventListener("change", updatePreviews);
  reset.hidden = false;

  const queue = [
    ...faces.filter(face => face.status === "loading"),
    ...faces.filter(face => face.status === "unloaded"),
  ].values();
  async function warm() {
    for (const face of queue) {
      const ready = face.status === "unloaded" ? face.load() : face.loaded;
      await ready.catch(() => {});
    }
  }
  for (let i = 0; i < 6; i++) warm();
})();

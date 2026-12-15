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
  };
  let edited = false;
  let resized = false;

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
    preview.style.fontWeight = option.dataset.weight;
    button.append(label, preview);
    button.addEventListener("click", () => {
      style.value = sample.style.fontStyle === "italic" ? italic.value : option.value;
      setFace();
    });
    weights.append(button);
    return { button, preview, option, italic };
  });

  function compareText() {
    const proof = proofs[family.value];
    const text = !edited && compact.matches ? proof.comparison : sample.value.trim().slice(0, 160) || proof.comparison;
    for (const row of rows) row.preview.textContent = text;
  }

  function setSize() {
    sample.style.fontSize = size.value + "px";
    sizeValue.value = size.value + " px";
    size.setAttribute("aria-valuetext", size.value + " pixels");
  }

  function setFace() {
    const proof = proofs[family.value];
    if (!resized) {
      size.value = proof.size;
      setSize();
    }
    if (!edited) sample.value = proof.text;
    detail.textContent = proof.detail;
    sample.style.fontFamily = "var(--" + family.value + ")";
    sample.style.fontWeight = style.selectedOptions[0].dataset.weight;
    sample.style.fontStyle = style.selectedOptions[0].dataset.slant;
    const px = family.value === "astra" ? 40 : 16;
    compareSize.textContent = (sample.style.fontStyle === "italic" ? "Italic" : "Upright") + " · " + px + " px";
    weights.style.setProperty("--face", sample.style.fontFamily);
    weights.style.setProperty("--slant", sample.style.fontStyle);
    weights.style.setProperty("--proof-size", px + "px");
    for (const { button, option, italic } of rows) {
      button.setAttribute("aria-pressed", option.selected || italic.selected);
    }
    compareText();
  }

  for (const link of document.querySelectorAll("[data-family]")) {
    link.addEventListener("click", () => {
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
    compareText();
  });
  reset.addEventListener("click", () => {
    sample.value = proofs[family.value].text;
    edited = false;
    compareText();
    sample.focus();
  });
  setFace();
  document.querySelector(".settings").hidden = false;
  document.querySelector(".comparison").hidden = false;
  compact.addEventListener("change", compareText);
  reset.hidden = false;
})();

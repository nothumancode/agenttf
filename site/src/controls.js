(() => {
  const sample = document.querySelector("#sample");
  const family = document.querySelector("#family");
  const style = document.querySelector("#style");
  const size = document.querySelector("#size");
  const sizeValue = document.querySelector("#size-value");
  const reset = document.querySelector("#reset");
  const detail = document.querySelector("#detail");
  const proofs = {
    astra: {
      text: sample.defaultValue,
      detail: detail.textContent,
      size: Math.max(40, Math.min(96, Math.round(window.innerWidth / 17))),
    },
    "astra-sans": {
      text: "Onde começa o céu?\nAt the edge of São João, the last streetlight goes out.",
      detail: "The a opens at the top. The little arc inside A floats just clear of both strokes.",
      size: 18,
    },
    "astra-mono": {
      text: "$ printf '0O 1Il| rn/m\\n'\n0O 1Il| rn/m",
      detail: "The O splits into two arcs. A lens sits inside the closed zero. Each takes one cell.",
      size: 16,
    },
    mono: {
      text: "$ printf '0O 1Il rn m\\n'\n0O 1Il rn m",
      detail: "The stroke inside the zero floats clear of both sides. Compare rn with m, two cells against one.",
      size: 20,
    },
    sans: {
      text: "New observation\nSave as draft (2 files)",
      detail: "The open ends of c and e leave a little more room inside small labels.",
      size: 18,
    },
    serif: {
      text: "At 06:40, the cursor stops at the end of a line. We notice the word before we notice its letters.",
      detail: "Serif’s text figures rise and fall like lowercase letters. Compare the heights of 0 and 6.",
      size: 22,
    },
  };
  let edited = false;
  let resized = false;
  let codexStyle = "Regular";

  function setSize() {
    sample.style.fontSize = size.value + "px";
    sizeValue.value = size.value + " px";
    size.setAttribute("aria-valuetext", size.value + " pixels");
  }

  function setFace() {
    const astra = family.value.startsWith("astra");
    const proof = proofs[family.value];
    style.disabled = astra;
    style.value = astra ? "Regular" : codexStyle;
    if (!resized) {
      size.value = proof.size;
      setSize();
    }
    if (!edited) sample.value = proof.text;
    detail.textContent = proof.detail;
    sample.style.fontFamily = "var(--" + family.value + ")";
    sample.style.fontWeight = style.selectedOptions[0].dataset.weight;
    sample.style.fontStyle = style.selectedOptions[0].dataset.slant;
  }

  for (const link of document.querySelectorAll("[data-family]")) {
    link.addEventListener("click", () => {
      family.value = link.dataset.family;
      setFace();
    });
  }
  family.addEventListener("change", setFace);
  style.addEventListener("change", () => {
    codexStyle = style.value;
    setFace();
  });
  size.addEventListener("input", () => {
    resized = true;
    setSize();
  });
  sample.addEventListener("input", () => { edited = true; });
  reset.addEventListener("click", () => {
    sample.value = proofs[family.value].text;
    edited = false;
    sample.focus();
  });
  setFace();
  document.querySelector(".settings").hidden = false;
  reset.hidden = false;
})();

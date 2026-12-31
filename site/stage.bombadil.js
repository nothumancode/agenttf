import { always, eventually } from "@antithesishq/bombadil";
import { actions, extract, registerCustomAction, weighted } from "@antithesishq/bombadil/browser";
import { back, clicks, forward, lastAction } from "@antithesishq/bombadil/browser/defaults/actions";
import { ClickablePoints, Viewport } from "@antithesishq/bombadil/browser/dom";

export { noConsoleErrors, noHttpErrorCodes, noUncaughtExceptions, noUnhandledPromiseRejections }
  from "@antithesishq/bombadil/browser/defaults/properties";

function readStage(document, window) {
  if (document.readyState !== "complete") return null;
  const find = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const root = document.documentElement;
  const hash = window.location.hash;
  const target = document.getElementById(hash.slice(1)) || document.body;
  const expected = target.closest(".collection")?.id || window.history.state?.collection;
  const section = document.getElementById(expected);
  const selected = all(".collections [aria-current]").map(link => link.hash);
  const visible = all(".collection").filter(el => el.checkVisibility({ opacityProperty: true, visibilityProperty: true }));
  const active = visible.filter(el => !el.inert).map(el => el.id);
  const points = new ClickablePoints(new Viewport(window));
  const canClick = el => !!el && !el.disabled && !!points.get(el);
  const controls = target.matches(".collection, body")
    ? window.scrollY === 0 && canClick(section?.querySelector("#position, .replay, #conduct, #find-fox, #beat, #pulse")) &&
      canClick(section?.querySelector(".try"))
    : hash === "#tester" ? canClick(find("#sample")) : target.checkVisibility();
  const idle = !root.classList.contains("printing") && find("#ink")?.hidden && !find(".masthead[aria-busy]");
  const clear = visible.length === 1 && !find(".collection.leaving") &&
    all(".collection").every(el => window.getComputedStyle(el).clipPath === "none");
  return {
    hash, expected, selected, active, idle, clear, controls,
    current: root.dataset.collection,
    settled: idle && clear && controls && root.dataset.collection === expected,
    glyphs: all('[data-glyph][aria-pressed="true"]').map(el => el.dataset.glyph),
    codepoint: find(".codepoint")?.textContent,
    weights: all('#weights [aria-pressed="true"]').map(el => el.textContent.slice(0, 3)),
    weight: find("#style")?.selectedOptions[0]?.dataset.weight,
  };
}

const stage = extract(({ document, window }) => readStage(document, window));

export const oneSelection = always(() => {
  const s = stage.current;
  const href = lastAction.current?.Click?.fingerprint.href;
  return !s || ((!href || s.hash === href) && s.selected.length === 1 && s.selected[0] === "#" + s.expected &&
    s.active.length === 1 && s.active[0] === s.current);
});

export const settles = always(() => {
  const hash = stage.current?.hash;
  return eventually(() => stage.current?.hash !== hash || !!stage.current?.settled).within(5, "seconds");
});

export const controlSelection = always(() => {
  const s = stage.current;
  const clicked = lastAction.current?.Click?.fingerprint.text_content;
  return !s || ((!["a", "g", "0"].includes(clicked) || s.glyphs[0] === clicked) &&
    s.glyphs.length === 1 && s.codepoint === "U+" +
    s.glyphs[0].codePointAt(0).toString(16).toUpperCase().padStart(4, "0") &&
    s.weights.length === 1 && s.weights[0] === s.weight);
});

const links = clicks.filter(({ Click }) => Click.fingerprint.href?.startsWith("#"));
const instruments = clicks.flatMap(({ Click }) => {
  const { fingerprint, point } = Click;
  if (fingerprint.tag === "button") return [{ Click }];
  if (fingerprint.inputType !== "range") return [];
  return [{ Click: { fingerprint, point: { x: [point.x - 32, point.x + 32], y: point.y } } }];
});
const interrupt = links.filter(({ Click }) => ["#astra", "#codex", "#opus", "#fable", "#sonnet", "#blood"].includes(Click.fingerprint.href));

const pause = registerCustomAction("pause", async (document, window) => {
  const deadline = window.performance.now() + 5000;
  while (!readStage(document, window)?.settled && window.performance.now() < deadline) {
    await new Promise(resolve => window.setTimeout(resolve, 50));
  }
});

export const explore = actions(() => {
  if (stage.current?.settled) return weighted([[5, links], [4, instruments], [2, back], [4, forward]]).generate();
  if (!stage.current || stage.current.idle) return [pause()];
  return weighted([[2, interrupt], [1, pause()]]).generate();
});

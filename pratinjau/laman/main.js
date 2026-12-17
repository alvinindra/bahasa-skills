const menu = document.getElementById("menu");
const toggle = document.querySelector(".menu-toggle");
const feedback = document.querySelector(".feedback");
const edit = document.querySelector(".edit");
const title = document.getElementById("judul");
const space = title.querySelector(".space");
const motion = window.matchMedia("(prefers-reduced-motion: no-preference)");
const easing = "cubic-bezier(.16,1,.3,1)";
document.documentElement.classList.add("js");

// Only cancel effects owned by this script, leaving CSS state transitions intact.
const transitions = new Set();
function play(element, frames, duration = 300) {
  if (!motion.matches || !element.animate) return;
  for (const animation of transitions) {
    if (animation.effect.target === element) animation.cancel();
  }
  const animation = element.animate(frames, { duration, easing });
  transitions.add(animation);
  animation.onfinish = animation.oncancel = () => transitions.delete(animation);
}

motion.addEventListener("change", () => {
  for (const animation of transitions) animation.cancel();
});

edit.addEventListener("click", () => {
  const edited = edit.getAttribute("aria-pressed") !== "true";
  edit.setAttribute("aria-pressed", String(edited));
  title.classList.add("touched");
  title.classList.toggle("draft", !edited);
  space.textContent = edited ? " " : "";
  title.setAttribute("aria-label", title.textContent.trim().replace(/\s+/g, " "));
  edit.nextElementSibling.textContent = edited
    ? "Spasi ditambahkan. Kata “ngopi” tetap."
    : "Draf awal. “Kapanpun” masih dirangkai.";
  play(edit.nextElementSibling, [{ opacity: .4 }, { opacity: 1 }], 220);
});

function setMenu(open) {
  toggle.setAttribute("aria-expanded", String(open));
  menu.classList.toggle("visible", open);
}

toggle.addEventListener("click", () => {
  setMenu(toggle.getAttribute("aria-expanded") !== "true");
  if (menu.classList.contains("visible")) menu.querySelector("a").focus();
});

document.addEventListener("focusin", (event) => {
  if (!menu.contains(event.target) && !toggle.contains(event.target)) setMenu(false);
});

document.addEventListener("click", (event) => {
  if (!toggle.contains(event.target)) setMenu(false);
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menu.classList.contains("visible")) {
    setMenu(false);
    toggle.focus();
  }
});

function switcher(group, counter) {
  const buttons = [...group.querySelectorAll("button")];
  const panels = buttons.map(button => document.getElementById(button.getAttribute("aria-controls")));
  const indicator = document.createElement("span");
  indicator.className = "indicator";
  indicator.setAttribute("aria-hidden", "true");
  let current = -1;

  function select(index) {
    if (counter && current >= 0 && folio.clientWidth !== measuredWidth) sizeFolio();
    const previous = current;
    current = (index + buttons.length) % buttons.length;
    if (current === previous) return;
    const animate = previous >= 0 && motion.matches;
    const from = animate && indicator.isConnected && indicator.getBoundingClientRect();
    buttons.forEach((button, i) => {
      const active = i === current;
      button.setAttribute("aria-pressed", String(active));
      panels[i].hidden = !active;
    });
    if (counter) {
      // Only the shared paper changes color. Neither column waits for an animation.
      panels[current].parentElement.style.backgroundColor = getComputedStyle(buttons[current]).backgroundColor;
      counter.textContent = `${current + 1} / ${buttons.length}`;
      counter.setAttribute("aria-label", `${buttons[current].textContent}, ${current + 1} dari ${buttons.length}`);
    } else {
      buttons[current].append(indicator);
      if (from) {
        const to = indicator.getBoundingClientRect();
        const offset = `translate(${from.left - to.left}px, ${from.top - to.top}px)`;
        play(indicator, [{ transform: `${offset} scaleX(${from.width / to.width})` }, { transform: "none" }]);
      }
    }
    if (animate) {
      const panel = panels[current];
      const direction = Math.sign(index - previous);
      const offset = group.classList.contains("platforms")
        ? `translateY(${direction * 10}px)`
        : `translateX(${direction * 16}px)`;
      const targets = counter ? [counter] : [...panel.children];
      for (const [i, child] of targets.entries()) {
        play(child, [{ transform: offset, opacity: .25 }, { transform: "none", opacity: 1 }], 240 + 50 * i);
      }
    }
    feedback.textContent = "";
  }

  buttons.forEach((button, i) => button.addEventListener("click", () => select(i)));
  group.addEventListener("keydown", event => {
    const target = buttons.indexOf(event.target);
    const indices = { ArrowLeft: target - 1, ArrowRight: target + 1, Home: 0, End: buttons.length - 1 };
    if (!Object.hasOwn(indices, event.key)) return;
    event.preventDefault();
    select(indices[event.key]);
    buttons[current].focus();
  });
  select(0);
  return step => select(current + step);
}

// Measure all sheets together only when sizing. During navigation, hidden
// sheets stay out of the render tree and the pager keeps its position.
const folio = document.querySelector(".folio");
let measuredWidth;
function sizeFolio() {
  measuredWidth = folio.clientWidth;
  folio.classList.add("measuring");
  folio.style.minHeight = "";
  folio.style.minHeight = folio.offsetHeight + "px";
  folio.classList.remove("measuring");
}
const move = switcher(document.querySelector(".folders"), document.querySelector(".number"));
sizeFolio();
document.fonts.ready.then(sizeFolio);
window.addEventListener("resize", sizeFolio);
if ("IntersectionObserver" in window) {
  const proof = new IntersectionObserver(entries => {
    for (const entry of entries) {
      entry.target.classList.toggle("reading", entry.isIntersecting);
    }
  }, { rootMargin: "0px 0px -10%" });
  document.querySelectorAll(".sample, .folio").forEach(panel => proof.observe(panel));
}
document.querySelector(".prev").addEventListener("click", () => move(-1));
document.querySelector(".next").addEventListener("click", () => move(1));
switcher(document.querySelector(".choices"));
switcher(document.querySelector(".platforms"));
for (const link of document.querySelectorAll("[data-agent]")) {
  link.addEventListener("click", () => {
    document.querySelector(`.platforms [aria-controls="${link.dataset.agent}"]`).click();
  });
}

let messageTimer;
for (const button of document.querySelectorAll(".copy")) {
  const label = button.querySelector("span");
  const source = button.previousElementSibling;
  const prompt = button.dataset.source === "prompt";
  const original = label.textContent;
  const icon = button.querySelector(".icon");
  const copySymbol = icon.firstElementChild;
  const check = document.createElementNS("http://www.w3.org/2000/svg", "path");
  check.setAttribute("d", "M4 12l5 5L20 6");
  check.setAttribute("pathLength", "1");
  function restore() {
    label.textContent = original;
    button.classList.remove("copied");
    icon.replaceChildren(copySymbol);
  }
  let reset;
  button.addEventListener("click", async () => {
    clearTimeout(reset);
    clearTimeout(messageTimer);
    restore();
    feedback.textContent = "";
    try {
      const text = source.textContent;
      await navigator.clipboard.writeText(prompt ? text.slice(1, -1) : text);
      label.textContent = "Tersalin";
      icon.replaceChildren(check);
      button.classList.add("copied");
      feedback.textContent = prompt ? "Prompt sudah disalin." : "Perintah sudah disalin.";
      reset = setTimeout(restore, 2200);
    } catch {
      const range = document.createRange();
      range.selectNodeContents(source);
      if (prompt) {
        range.setStart(source.firstChild, 1);
        range.setEnd(source.firstChild, source.textContent.length - 1);
      }
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      feedback.textContent = "Salin teks yang sudah dipilih secara manual.";
    }
    messageTimer = setTimeout(() => { feedback.textContent = ""; }, 2600);
  });
}

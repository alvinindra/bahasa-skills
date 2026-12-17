const menu = document.getElementById("menu");
const toggle = document.querySelector(".menu-toggle");
const feedback = document.querySelector(".feedback");
const edit = document.querySelector(".edit");
const space = document.querySelector(".space");
document.documentElement.classList.add("js");

edit.addEventListener("click", () => {
  const edited = edit.getAttribute("aria-pressed") !== "true";
  edit.setAttribute("aria-pressed", String(edited));
  space.hidden = !edited;
  edit.nextElementSibling.textContent = edited
    ? "Spasi ditambahkan. Kata “ngopi” tetap."
    : "Draf awal. “Kapanpun” masih dirangkai.";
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
  let current = 0;

  function select(index) {
    current = (index + buttons.length) % buttons.length;
    buttons.forEach((button, i) => {
      const active = i === current;
      button.setAttribute("aria-pressed", String(active));
      panels[i].hidden = !active;
    });
    if (counter) {
      counter.textContent = `${current + 1} / ${buttons.length}`;
      counter.setAttribute("aria-label", `${buttons[current].textContent}, ${current + 1} dari ${buttons.length}`);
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

const move = switcher(document.querySelector(".folders"), document.querySelector(".number"));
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
  let reset;
  button.addEventListener("click", async () => {
    clearTimeout(reset);
    clearTimeout(messageTimer);
    feedback.textContent = "";
    try {
      const text = source.textContent;
      await navigator.clipboard.writeText(prompt ? text.slice(1, -1) : text);
      label.textContent = "Tersalin";
      feedback.textContent = prompt ? "Prompt sudah disalin." : "Perintah sudah disalin.";
      reset = setTimeout(() => { label.textContent = original; }, 2200);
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

// Light reflected by the surface of the full cup. The two height fields
// alternate so a disturbance can travel, reflect at the rim and die away.
function coffeeSurface(canvas) {
  const ctx = canvas.getContext("2d");
  const n = canvas.width;
  const pixels = ctx.createImageData(n, n);
  let height = new Float32Array(n * n);
  let last = new Float32Array(n * n);
  const radius = n / 2 - 2;
  const rows = [];
  for (let y = 2; y < n - 2; y++) {
    const half = Math.floor(Math.sqrt(radius ** 2 - (y - n / 2) ** 2));
    const middle = y * n + n / 2;
    rows.push([middle - half, middle + half]);
  }

  function disturb(x, y, force) {
    const cx = Math.round(n * x);
    const cy = Math.round(n * y);
    for (let j = -10; j <= 10; j++) {
      for (let i = -10; i <= 10; i++) {
        if ((cx + i - n / 2) ** 2 + (cy + j - n / 2) ** 2 >= radius ** 2) continue;
        height[(cy + j) * n + cx + i] += force * Math.exp(-(i * i + j * j) / 26);
      }
    }
  }

  function step() {
    for (const [start, end] of rows) {
      for (let i = start; i <= end; i++) {
        const neighbors = height[i - 1] + height[i + 1] + height[i - n] + height[i + n];
        last[i] = (neighbors * .5 - last[i]) * .984;
      }
    }
    [height, last] = [last, height];
  }

  function draw(fade) {
    const data = pixels.data;
    for (const [start, end] of rows) {
      for (let i = start; i <= end; i++) {
        const slope = height[i + 1] - height[i - 1] + height[i + n] - height[i - n];
        const light = slope > 0;
        data[4 * i] = light ? 255 : 14;
        data[4 * i + 1] = light ? 223 : 4;
        data[4 * i + 2] = light ? 182 : 1;
        data[4 * i + 3] = Math.min(164, Math.abs(slope) * 56) * fade;
      }
    }
    ctx.putImageData(pixels, 0, 0);
  }

  return { disturb, step, draw };
}

// Soft translucent plumes. Each point samples an earlier moment as it rises.
function steam(ctx, time, strength) {
  ctx.clearRect(0, 0, 144, 192);
  ctx.globalAlpha = strength * .054;
  ctx.lineWidth = 3;
  ctx.strokeStyle = "#fff9ee";
  for (let strand = 0; strand < 24; strand++) {
    const phase = strand * .04 + Math.floor(strand / 8) * 2;
    ctx.beginPath();
    for (let j = 0; j <= 36; j++) {
      const t = j / 36;
      const drift = time * .0024 - 8 * t + phase;
      const x = 39 + strand * 2.4 + (4 + t * 20) * Math.sin(drift) + 7 * Math.cos(drift * 1.7);
      const y = 191 - t * (152 + 28 * Math.sin(phase + time * .002));
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
}

// Below the widest part of the bowl the last sip slides towards the
// lower rim. A thin film and the original flecks remain around the base.
function lastSip(ctx, time) {
  const t = Math.max(0, Math.min(1, (time - 270) / 1040));
  const level = t * t * (3 - 2 * t);
  const radius = 88 - 79 * level;
  ctx.clearRect(0, 0, 180, 180);
  ctx.save();
  ctx.translate(90, 90);
  const film = ctx.createRadialGradient(-9, -8, 3, -1, -2, 55);
  film.addColorStop(0, "#f8f5ec");
  film.addColorStop(.81, "#f8f4e9");
  film.addColorStop(.93, "#f3e5ce");
  film.addColorStop(.98, "rgba(218,159,92,.65)");
  film.addColorStop(1, "rgba(198,119,52,0)");
  ctx.fillStyle = film;
  ctx.fillRect(-60, -60, 120, 120);

  ctx.translate(13 * level, 39 * level ** 2);
  ctx.globalAlpha = 1 - .48 * level ** 4;
  ctx.beginPath();
  for (let i = 0; i <= 128; i++) {
    const a = i * Math.PI / 64;
    const wobble = 4 * Math.sin(2 * a + 9 * t) + 2 * Math.sin(5 * a - 14 * t);
    const r = radius + Math.sin(Math.PI * t * .88) * wobble;
    ctx.lineTo(r * Math.cos(a) * (1 + .6 * level ** 5), r * Math.sin(a) * (1 - .48 * level ** 5));
  }
  ctx.closePath();
  const coffee = ctx.createRadialGradient(0, 0, 0, 0, 0, radius);
  coffee.addColorStop(0, "#2c0f0b");
  coffee.addColorStop(.9, "#32110e");
  coffee.addColorStop(.985, "#682f13");
  coffee.addColorStop(1, "#a96634");
  ctx.fillStyle = coffee;
  ctx.fill();
  ctx.clip();
  ctx.rotate(-.6 * t);
  const light = ctx.createLinearGradient(-radius, -radius, 0, 0);
  light.addColorStop(0, "transparent");
  light.addColorStop(.53, "rgba(251,243,236,.21)");
  light.addColorStop(.74, "transparent");
  ctx.fillStyle = light;
  ctx.fillRect(-100, -100, 200, 200);
  ctx.restore();
}

function animateCup(cup) {
  const scene = cup.parentElement;
  const canvas = cup.querySelector(".coffee");
  const context = canvas.getContext("2d");
  const mist = cup.querySelector(".steam")?.getContext("2d");
  if (!context || !("IntersectionObserver" in window)) return;
  const surface = mist && coffeeSurface(canvas);
  const replay = cup.querySelector(".replay");
  const bounds = cup.getBoundingClientRect();
  let visible = bounds.top < innerHeight - .35 * bounds.height && bounds.bottom > .35 * bounds.height;
  let frame = 0;
  let start, previous, impact, lastMove = 0;
  const active = () => visible && !document.hidden && motion.matches;

  function render(now) {
    const elapsed = now - start;
    const age = now - impact;
    if (surface) {
      if (previous < impact && now >= impact) surface.disturb(.38, .44, 9);
      if (age >= 0 && previous < impact + 2400) {
        // Use a fixed time step even on 120 Hz displays. Bound work after a stall.
        const steps = Math.min(10, Math.floor((now - previous) / 6));
        for (let i = 0; i < steps; i++) surface.step();
        previous = now - (now - previous) % 6;
        surface.draw(Math.max(0, Math.min(1, (2400 - age) / 700)));
      } else {
        previous = now;
      }
      if (elapsed < 4800) {
        steam(mist, elapsed, Math.max(0, Math.min(1, (elapsed - 120) / 700, (4800 - elapsed) / 1450)));
      } else {
        mist.clearRect(0, 0, 144, 192);
      }
    } else {
      lastSip(context, elapsed);
    }
    frame = (surface ? elapsed < 4800 || age < 2400 : elapsed < 1310)
      ? requestAnimationFrame(render) : 0;
  }

  function begin() {
    start = previous = performance.now();
    impact = start + 310;
    scene.classList.add("perform");
    if (!frame) frame = requestAnimationFrame(render);
  }

  function sync() {
    if (active()) {
      begin();
    } else {
      cancelAnimationFrame(frame);
      frame = 0;
      scene.classList.remove("perform");
      context.clearRect(0, 0, canvas.width, canvas.height);
      if (!surface) lastSip(context, 1310);
      mist?.clearRect(0, 0, 144, 192);
    }
  }

  const observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting || (!visible && entry.intersectionRatio >= .35)) {
      visible = entry.isIntersecting;
      sync();
    }
  }, { threshold: [0, .35] });
  sync();
  observer.observe(cup);
  motion.addEventListener("change", sync);
  document.addEventListener("visibilitychange", sync);
  scene.classList.add("animated");

  function stir(x, y, force) {
    if (!active()) return;
    const now = performance.now();
    if (now - start > 3500) start = now;
    previous = impact = now;
    surface.disturb(x, y, force);
    if (!frame) frame = requestAnimationFrame(render);
  }

  replay.addEventListener("click", () => {
    if (!active()) return;
    if (surface) {
      stir(.52, .54, 14);
    } else {
      // Restart the signature and the last sip on the same frame.
      scene.classList.remove("perform");
      void scene.offsetWidth;
      begin();
    }
  });
  if (surface) {
    edit.addEventListener("click", () => stir(.24, .52, 8));
    replay.addEventListener("pointermove", event => {
      if (event.pointerType === "touch" || event.timeStamp - lastMove < 55) return;
      lastMove = event.timeStamp;
      const bounds = canvas.getBoundingClientRect();
      const x = (event.clientX - bounds.left) / bounds.width;
      const y = (event.clientY - bounds.top) / bounds.height;
      if (Math.hypot(x - .5, y - .5) < .48) stir(x, y, 3);
    });
  }
}

document.querySelectorAll(".cup").forEach(animateCup);

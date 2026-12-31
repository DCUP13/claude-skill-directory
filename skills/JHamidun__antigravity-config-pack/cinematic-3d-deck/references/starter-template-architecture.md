# Стартовая сборка из двух сцен

Лист с заголовком «Уровень воды» сменяется медным поплавком. Граница воды проходит через обе картинки. Стрелки переключают такты, кнопка включает звук. Пример проверяет общий контракт сцены, шейдера и HUD. В большом деке каждую сцену можно вынести в отдельный модуль.

Скопируй четыре файла ниже в пустую папку. Добавь `vendor/three.min.js` — классическую сборку с глобальным `window.THREE`. Подходит файл из `last-boring-slide-ru/vendor/`. Для чистого проекта тот же формат даёт `npm install --no-save three@0.146.0`, затем скопируй `node_modules/three/build/three.min.js`. Сборщик оставляет лицензионный заголовок внутри HTML.

## 1. shell.html

```html
<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,">
<meta name="deck-entry" content="1"><title>Уровень воды</title>
<style>
#water-deck { position:fixed; inset:0; z-index:100; overflow:hidden;
  background:white; color:#161d20; font:18px/1.25 Arial,sans-serif; }
#water-deck canvas { display:block; width:100%; height:100%; }
#water-deck .hud { position:absolute; inset:0; pointer-events:none; }
#water-deck h1 { margin:0; position:absolute; top:8%; left:6%; right:6%;
  font:600 clamp(28px,5vw,90px)/1.08 Arial,sans-serif; overflow-wrap:break-word; }
#water-deck .bar { position:absolute; inset:auto 0 0; height:14px; background:#3f6fb5; }
#water-deck nav { position:absolute; bottom:max(20px,env(safe-area-inset-bottom));
  right:20px; display:flex; gap:8px; }
#water-deck button { font:inherit; background:white; color:#18232a; border:1px solid #535f66;
  border-radius:5px; min-height:44px; min-width:44px; cursor:pointer; }
</style></head><body>
<main id="water-deck"><canvas aria-hidden="true"></canvas>
<div class="hud"><h1></h1><div class="bar"></div></div>
<nav aria-label="Управление показом"><button data-back aria-label="Назад">←</button>
<button data-next aria-label="Дальше">→</button><button data-sound aria-pressed="false">Звук</button></nav>
</main>
<!--DECK_SCRIPTS-->
</body></html>
```

## 2. deck.js

Время `t` измеряется долей такта. Вход в бассейн занимает первую половину его нулевого такта. При повторном вызове `seek` позы вычисляются заново. Предыдущая поза, системное время и частота монитора на снимок не влияют.

```js
(() => {
  function createAudioEngine() {
    let ctx, master, upper;
    let enabled = false;
    let depth = 0;
    const voices = [];
    function tune(value) {
      depth = value;
      if (upper) upper.frequency.setTargetAtTime(
        36.708 * 8 * (value ? 11 / 8 : 5 / 4), ctx.currentTime, 0.06);
    }
    async function toggle() {
      const Audio = window.AudioContext || window.webkitAudioContext;
      if (!Audio) throw new Error("Браузер не поддерживает Web Audio");
      if (!ctx) {
        ctx = new Audio();
        master = ctx.createGain();
        master.gain.value = 0;
        master.connect(ctx.destination);
        for (const harmonic of [2, 4, 8]) {
          const voice = ctx.createOscillator();
          voice.type = "sine";
          voice.frequency.value = 36.708 * harmonic;
          voice.connect(master);
          voice.start();
          voices.push(voice);
        }
        upper = voices[2];
        tune(depth);
      }
      await ctx.resume();
      enabled = !enabled;
      master.gain.setTargetAtTime(enabled ? 0.055 : 0, ctx.currentTime, 0.035);
      return enabled;
    }
    return { toggle, tune, getDiagnostics: () => ({
      state: ctx?.state || "idle", activeNodesCount: voices.length, enabled
    }) };
  }

  function boot() {
    const root = document.getElementById("water-deck");
    if (!root || root.dataset.booted) return;
    const canvas = root.querySelector("canvas");
    const renderer = new THREE.WebGLRenderer({canvas, antialias:true, preserveDrawingBuffer:true});
    const targets = [new THREE.WebGLRenderTarget(1, 1), new THREE.WebGLRenderTarget(1, 1)];
    const audio = createAudioEngine();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 40);
    const office = new THREE.Scene();
    office.background = new THREE.Color(0xffffff);
    const pool = new THREE.Scene();
    pool.background = new THREE.Color(0x254658);
    pool.add(new THREE.HemisphereLight(0xffedc4, 0x36566c, 1.2));
    const sun = new THREE.DirectionalLight(0xffe6b5, 1.6);
    sun.position.set(3, 4, 2);
    pool.add(sun);
    const float = new THREE.Mesh(new THREE.SphereGeometry(0.6, 48, 32),
      new THREE.MeshStandardMaterial({color:0xe88951, metalness:0.28, roughness:0.35}));
    pool.add(float);
    const water = new THREE.Mesh(new THREE.PlaneGeometry(16, 16),
      new THREE.MeshStandardMaterial({color:0x35697d, roughness:0.38}));
    water.rotation.x = -Math.PI / 2;
    pool.add(water);
    const scenes = [
      {id:"office", world:office, beats:["Уровень воды", "Отметка на листе"]},
      {id:"pool", world:pool, beats:["Лист уходит под воду", "Поплавок поднялся"]}
    ];
    const stops = scenes.flatMap((s, i) => s.beats.map((_, b) => [i, b]));
    const uniforms = {a:{value:targets[0].texture}, b:{value:targets[1].texture},
      progress:{value:1}};
    const quadScene = new THREE.Scene();
    const quadCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
      uniforms, depthTest:false, depthWrite:false,
      vertexShader:`varying vec2 v;
        void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }`,
      fragmentShader:`varying vec2 v; uniform sampler2D a,b; uniform float progress;
        void main() {
          float wave = v.y + .035 * sin(16. * v.x + 5. * progress);
          float mask = 1. - smoothstep(-.025,.025,wave-mix(-.07,1.07,progress));
          gl_FragColor = mix(texture2D(a,v),texture2D(b,v),mask);
        }`
    }));
    quad.frustumCulled = false;
    quadScene.add(quad);

    let index = 0, beat = 0, t = 0, animation = 0;
    const title = root.querySelector("h1"), bar = root.querySelector(".bar");
    const headless = new URLSearchParams(location.search).has("headless");
    function drawWorld(i, b, u, target) {
      camera.position.set(0, 1.3, 4.3);
      camera.lookAt(0, 0.35, 0);
      if (i === 1) float.position.y = 0.12 + 0.18 * (b + u);
      renderer.setRenderTarget(target);
      renderer.render(scenes[i].world, camera);
    }
    function paint() {
      const entering = index > 0 && beat === 0 && t < 0.5;
      const progress = entering ? 2 * t : 1;
      if (entering) drawWorld(index - 1, scenes[index - 1].beats.length - 1, 1, targets[0]);
      drawWorld(index, beat, t, targets[1]);
      uniforms.progress.value = progress;
      renderer.setRenderTarget(null);
      renderer.render(quadScene, quadCamera);
      const outgoing = entering && progress < 0.5;
      const visible = outgoing ? index - 1 : index;
      title.textContent = outgoing ? scenes[visible].beats.at(-1) : scenes[index].beats[beat];
      title.style.opacity = entering ? Math.abs(1 - 2 * progress) : 1;
      title.style.color = visible ? "#fff" : "#161d20";
      bar.hidden = visible !== 0;
    }
    function seek(scene, b, u) {
      const i = typeof scene === "string" ? scenes.findIndex(s => s.id === scene) : scene;
      if (!Number.isInteger(i) || !scenes[i] || !Number.isInteger(b) ||
          b < 0 || b >= scenes[i].beats.length || !Number.isFinite(u) || u < 0 || u > 1)
        throw new RangeError("Проверь сцену, такт и t от 0 до 1");
      cancelAnimationFrame(animation);
      index = i; beat = b; t = Math.round(u * 60) / 60;
      audio.tune(index);
      paint();
    }
    function move(step) {
      const current = stops.findIndex(([i,b]) => i === index && b === beat);
      const next = stops[current + step];
      if (!next) return;
      seek(...next, headless ? 1 : 0);
      if (headless) return;
      const start = performance.now();
      function tick(now) {
        t = Math.min(1, (now - start) / 1000);
        paint();
        if (t < 1) animation = requestAnimationFrame(tick);
      }
      animation = requestAnimationFrame(tick);
    }
    function resize() {
      const w = Math.max(1, innerWidth), h = Math.max(1, innerHeight);
      renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
      renderer.setSize(w, h, false);
      targets.forEach(rt => rt.setSize(canvas.width, canvas.height));
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      paint();
    }
    root.querySelector("[data-back]").onclick = () => move(-1);
    root.querySelector("[data-next]").onclick = () => move(1);
    root.querySelector("[data-sound]").onclick = async function () {
      this.disabled = true;
      try {
        this.setAttribute("aria-pressed", String(await audio.toggle()));
        this.textContent = audio.getDiagnostics().enabled ? "Выключить звук" : "Включить звук";
      } catch (error) {
        this.textContent = "Повторить запуск звука";
        this.title = error.message;
      } finally { this.disabled = false; }
    };
    addEventListener("keydown", e => {
      if (e.key === "ArrowRight") move(1);
      if (e.key === "ArrowLeft") move(-1);
    });
    addEventListener("resize", resize);
    resize();
    root.dataset.booted = "1";
    window.__deck = {audio, test:{seek}, scenes:scenes.map(s => ({id:s.id, beats:s.beats.length}))};
  }
  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", boot, {once:true});
  else boot();
})();
```

## 3. build_dist.py

```python
from pathlib import Path
import re

root = Path(__file__).resolve().parent
html = (root / "shell.html").read_text(encoding="utf-8")
scripts = []
for name in ("vendor/three.min.js", "deck.js"):
    js = (root / name).read_text(encoding="utf-8")
    js = re.sub(r"</script", lambda _: r"<\/script", js, flags=re.I)
    scripts.append("<script>\n" + js + "\n</script>")
marker = "<!--DECK_SCRIPTS-->"
if html.count(marker) != 1:
    raise ValueError("В shell.html нужна одна метка DECK_SCRIPTS")
out = root / "dist" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_bytes(html.replace(marker, "\n".join(scripts)).encode("utf-8"))
print(out)
```

## 4. verify.py

Верификатор проверяет все четыре остановки в двух движках, повторяет адреса в обратном порядке, сохраняет PNG по размеру экрана. Первый кадр бассейна должен совпасть с последним офисным, середина перехода должна отличаться от краёв. Дисперсию считаем по самому canvas без заголовка и кнопок.

```python
from base64 import b64decode
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

url = "http://127.0.0.1:8765/?headless"
shots = Path("qa")
with sync_playwright() as browsers:
    for engine in ("chromium", "webkit"):
        browser = getattr(browsers, engine).launch()
        for w, h in ((1920, 1080), (390, 844)):
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
            page.goto(url)
            page.wait_for_function("Boolean(window.__deck?.test.seek)")
            page.evaluate("document.fonts.ready")
            dest = shots / engine / f"{w}x{h}"
            dest.mkdir(parents=True, exist_ok=True)

            def frame(address):
                page.evaluate("args => window.__deck.test.seek(...args)", address)
                return page.screenshot()

            addresses = [(s["id"], b, 1) for s in page.evaluate("__deck.scenes")
                         for b in range(s["beats"])]
            addresses += [("pool", 0, t) for t in (0, 0.25, 0.5)]
            captures = {}
            for address in addresses:
                pixels = frame(address)
                captures[address] = pixels
                (dest / ("-".join(map(str, address)) + ".png")).write_bytes(pixels)
                assert page.locator("h1").evaluate("""el => {
                  const r=el.getBoundingClientRect();
                  return r.left>=0 && r.right<=innerWidth && r.bottom<=innerHeight &&
                         el.scrollWidth<=el.clientWidth+1;
                }"""), address
            for address in reversed(addresses):
                assert frame(address) == captures[address], address
            assert captures["office", 1, 1] == captures["pool", 0, 0]
            assert len({captures["pool", 0, t] for t in (0, 0.25, 0.5)}) == 3
            frame(("pool", 1, 1))
            raw = page.locator("canvas").evaluate("el => el.toDataURL().split(',')[1]")
            gray = Image.open(BytesIO(b64decode(raw))).convert("L")
            assert ImageStat.Stat(gray).stddev[0] > 8
            page.locator("[data-sound]").click()
            page.wait_for_function("__deck.audio.getDiagnostics().state === 'running'")
            assert page.evaluate("__deck.audio.getDiagnostics().activeNodesCount") > 0
            assert not errors, errors
            page.close()
        browser.close()
```

Собери файл и запусти сервер из папки примера.

```sh
python build_dist.py
python -m http.server 8765 --bind 127.0.0.1 --directory dist
```

В другом терминале, в той же папке, запусти приёмку.

```sh
python -m pip install playwright pillow
python -m playwright install chromium webkit
python verify.py
```

Открой PNG в исходном размере. После добавления сцен расширь проверки текста на все подписи, добавь адреса особых состояний и покажи судье старый и новый кадры со скрытыми именами версий. Для живого показа к этому каркасу можно подключить заметки, обзор глав и управление свайпом.

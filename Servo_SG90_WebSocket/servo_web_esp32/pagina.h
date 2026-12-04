// Generado por web/generar_pagina.py — no editar a mano.
#pragma once
#include <pgmspace.h>

const char PAGINA[] PROGMEM = R"rawliteral(<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
<title>Tostabot · Servo IoT</title>
<style>
  :root{
    --bg:#0b1220; --panel:#121c30; --line:#24324f; --txt:#e8eef9; --dim:#8a9bbd;
    --azul:#2f7df6; --naranja:#ff8a1f; --verde:#2fd27a; --rojo:#ff4d5e;
  }
  *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
  html,body{margin:0;background:radial-gradient(120% 80% at 50% 0%,#15233f 0%,var(--bg) 60%);color:var(--txt);
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;min-height:100%}
  .app{max-width:520px;margin:0 auto;padding:18px 16px 28px}
  header{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:10px}
  h1{font-size:20px;margin:0;letter-spacing:.3px}
  h1 small{display:block;font-size:12px;color:var(--dim);font-weight:500;margin-top:2px}
  .estado{display:flex;align-items:center;gap:7px;font-size:12px;color:var(--dim);background:var(--panel);
    border:1px solid var(--line);border-radius:999px;padding:6px 11px;white-space:nowrap}
  .punto{width:9px;height:9px;border-radius:50%;background:var(--rojo);box-shadow:0 0 8px var(--rojo);transition:.3s}
  .estado.ok .punto{background:var(--verde);box-shadow:0 0 8px var(--verde)}
  .estado.demo .punto{background:var(--naranja);box-shadow:0 0 8px var(--naranja)}
  .tarjeta{background:linear-gradient(180deg,#14203a,#101a2e);border:1px solid var(--line);border-radius:18px;padding:14px;
    box-shadow:0 10px 30px rgba(0,0,0,.35)}
  svg{display:block;width:100%;height:auto}
  .lectura{display:flex;align-items:baseline;justify-content:center;gap:4px;margin:-6px 0 6px}
  .lectura b{font-size:54px;font-variant-numeric:tabular-nums;line-height:1}
  .lectura span{font-size:26px;color:var(--dim)}
  .slider-wrap{padding:6px 4px 2px}
  input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:34px;background:transparent;margin:0}
  input[type=range]::-webkit-slider-runnable-track{height:10px;border-radius:6px;
    background:linear-gradient(90deg,var(--naranja) 0 var(--p,50%),#24324f var(--p,50%) 100%)}
  input[type=range]::-moz-range-track{height:10px;border-radius:6px;background:#24324f}
  input[type=range]::-moz-range-progress{height:10px;border-radius:6px;background:var(--naranja)}
  input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:28px;height:28px;border-radius:50%;margin-top:-9px;
    background:#fff;border:4px solid var(--naranja);box-shadow:0 2px 10px rgba(255,138,31,.55)}
  input[type=range]::-moz-range-thumb{width:22px;height:22px;border-radius:50%;background:#fff;border:4px solid var(--naranja)}
  .escala{display:flex;justify-content:space-between;font-size:11px;color:var(--dim);padding:0 6px}
  .botones{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:14px}
  button{font:inherit;border:0;cursor:pointer;border-radius:14px;transition:transform .12s,background .25s,box-shadow .25s}
  button:active{transform:scale(.95)}
  .preset{background:var(--panel);color:var(--txt);border:1px solid var(--line);padding:14px 0;font-size:18px;font-weight:700}
  .preset.activo{background:var(--azul);border-color:var(--azul);box-shadow:0 6px 18px rgba(47,125,246,.45)}
  .libre{display:flex;gap:10px;margin-top:12px}
  .libre input{flex:1;min-width:0;font:inherit;font-size:18px;font-weight:600;color:var(--txt);background:#0d1628;
    border:1px solid var(--line);border-radius:14px;padding:12px 14px;outline:none;transition:border-color .2s}
  .libre input:focus{border-color:var(--azul)}
  .libre input.error{border-color:var(--rojo);animation:sacude .35s}
  .ir{background:var(--naranja);color:#1b0f02;font-weight:800;padding:0 22px;font-size:17px}
  @keyframes sacude{25%{transform:translateX(-6px)}50%{transform:translateX(6px)}75%{transform:translateX(-3px)}}
  .info{display:flex;justify-content:space-between;margin-top:14px;font-size:12px;color:var(--dim)}
  .info b{color:var(--txt);font-variant-numeric:tabular-nums}
  footer{text-align:center;font-size:11px;color:var(--dim);margin-top:18px}
</style>
</head>
<body>
<div class="app">
  <header>
    <h1>Servo IoT<small>ESP32 DevKit V1 · WebSocket en tiempo real</small></h1>
    <div class="estado" id="estado"><i class="punto"></i><span id="estadoTxt">Conectando…</span></div>
  </header>

  <div class="tarjeta">
    <svg id="vista" viewBox="-12 6 424 340" aria-label="Vista superior del servo SG90">
      <defs>
        <filter id="sombra" x="-30%" y="-30%" width="160%" height="160%">
          <feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity=".45"/>
        </filter>
        <filter id="brillo" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
        </filter>
        <linearGradient id="cuerpo" x1="0" x2="1">
          <stop offset="0" stop-color="#1f5fd1"/><stop offset=".5" stop-color="#3b82f6"/><stop offset="1" stop-color="#1c55bd"/>
        </linearGradient>
        <linearGradient id="orejas" x1="0" x2="1">
          <stop offset="0" stop-color="#2a6ee0" stop-opacity=".75"/><stop offset="1" stop-color="#2a6ee0" stop-opacity=".55"/>
        </linearGradient>
      </defs>

      <!-- Transportador -->
      <path d="M35 200 A165 165 0 0 1 365 200" fill="none" stroke="#24324f" stroke-width="6" stroke-linecap="round"/>
      <path id="arcoAvance" d="" fill="none" stroke="#ff8a1f" stroke-width="6" stroke-linecap="round" filter="url(#brillo)"/>
      <g id="marcas"></g>

      <!-- Cables -->
      <g fill="none" stroke-width="5" stroke-linecap="round">
        <path d="M238 292 C270 292 280 318 330 318" stroke="#7a4a2a"/>
        <path d="M238 299 C266 299 276 326 330 326" stroke="#d93b3b"/>
        <path d="M238 306 C262 306 272 334 330 334" stroke="#ff9a2a"/>
      </g>

      <!-- Cuerpo SG90 (vista superior) -->
      <g filter="url(#sombra)">
        <rect x="162" y="140" width="76" height="196" rx="6" fill="url(#orejas)" stroke="#1a4aa8"/>
        <circle cx="200" cy="153" r="5.5" fill="#0b1220"/>
        <circle cx="200" cy="323" r="5.5" fill="#0b1220"/>
        <rect x="162" y="168" width="76" height="140" rx="7" fill="url(#cuerpo)" stroke="#173f92"/>
        <circle cx="200" cy="200" r="25" fill="#4b8ff8" stroke="#1d4fae"/>
        <circle cx="200" cy="237" r="13" fill="#4489f5" stroke="#1d4fae"/>
        <text x="200" y="285" text-anchor="middle" font-size="15" font-weight="800" fill="#e8f0ff" opacity=".9"
              font-family="Arial,Helvetica,sans-serif" letter-spacing="1">SG90</text>
      </g>

      <!-- Línea de objetivo (a dónde va) -->
      <g id="objetivo" opacity="0">
        <line x1="200" y1="200" x2="365" y2="200" stroke="#ff8a1f" stroke-width="2" stroke-dasharray="5 6"/>
        <circle cx="365" cy="200" r="7" fill="#ff8a1f" filter="url(#brillo)"/>
      </g>

      <!-- Brazo de plástico (horn), gira sobre el eje -->
      <g id="brazo" transform="rotate(-90 200 200)" filter="url(#sombra)">
        <path d="M200 186 L318 194 A6.5 6.5 0 0 1 318 206 L200 214 Z" fill="#f5f5f0" stroke="#c8c8c0" stroke-width="1.2"/>
        <circle cx="200" cy="200" r="18" fill="#f5f5f0" stroke="#c8c8c0" stroke-width="1.2"/>
        <g fill="#b8bcc4">
          <circle cx="238" cy="200" r="2.4"/><circle cx="258" cy="200" r="2.3"/>
          <circle cx="278" cy="200" r="2.2"/><circle cx="298" cy="200" r="2.1"/><circle cx="316" cy="200" r="2"/>
        </g>
        <circle cx="200" cy="200" r="6" fill="#9ea3ad"/>
        <path d="M196 200 H204 M200 196 V204" stroke="#5d626b" stroke-width="1.6"/>
      </g>
    </svg>

    <div class="lectura"><b id="lectura">90</b><span>°</span></div>

    <div class="slider-wrap">
      <input id="slider" type="range" min="0" max="180" step="1" value="90" aria-label="Ángulo del servo">
      <div class="escala"><span>0°</span><span>45°</span><span>90°</span><span>135°</span><span>180°</span></div>
    </div>

    <div class="botones">
      <button class="preset" data-a="0">0°</button>
      <button class="preset activo" data-a="90">90°</button>
      <button class="preset" data-a="180">180°</button>
    </div>

    <form class="libre" id="formLibre" autocomplete="off">
      <input id="txt" type="number" inputmode="numeric" min="0" max="180" step="1" value="90" placeholder="Ángulo 0–180">
      <button class="ir" type="submit">Ir</button>
    </form>

    <div class="info">
      <span>Objetivo: <b id="infoObj">90°</b></span>
      <span>Latencia: <b id="lat">— ms</b></span>
      <span>Mensajes/s: <b id="mps">0</b></span>
    </div>
  </div>

  <footer>Desarrollado por Tostatronic (Ing. Jorge Alvarado)</footer>
</div>

<script>
(() => {
  // Debe coincidir con VELOCIDAD del firmware para que la animación y el servo real vayan iguales.
  const VELOCIDAD = 300;          // grados por segundo
  const C = 200, R = 165;         // centro del eje y radio del transportador en el SVG

  const $ = id => document.getElementById(id);
  const slider = $('slider'), txt = $('txt'), brazo = $('brazo'), lectura = $('lectura');
  const arco = $('arcoAvance'), objetivoG = $('objetivo'), presets = [...document.querySelectorAll('.preset')];

  let objetivo = 90, mostrado = 90, arrastrando = false;

  // ---------- Marcas del transportador ----------
  const punto = (a, r) => [C + r * Math.cos(a * Math.PI / 180), C - r * Math.sin(a * Math.PI / 180)];
  let marcas = '';
  for (let a = 0; a <= 180; a += 10) {
    const mayor = a % 30 === 0;
    const [x1, y1] = punto(a, mayor ? 146 : 154), [x2, y2] = punto(a, 162);
    marcas += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${mayor ? '#8a9bbd' : '#3a4a6b'}" stroke-width="${mayor ? 2.5 : 1.5}"/>`;
    if (mayor) {
      const [tx, ty] = punto(a, 183);
      marcas += `<text x="${tx}" y="${ty + 5}" text-anchor="middle" font-size="13" fill="#8a9bbd" font-family="Arial">${a}°</text>`;
    }
  }
  $('marcas').innerHTML = marcas;

  // ---------- Dibujo ----------
  function dibujar(a) {
    brazo.setAttribute('transform', `rotate(${-a} ${C} ${C})`);
    const [x, y] = punto(a, R);
    arco.setAttribute('d', a < 0.2 ? '' : `M${C + R} ${C} A${R} ${R} 0 0 0 ${x.toFixed(2)} ${y.toFixed(2)}`);
    lectura.textContent = Math.round(a);
    if (!arrastrando) ponerSlider(a);
  }
  function ponerSlider(a) {
    slider.value = Math.round(a);
    slider.style.setProperty('--p', (a / 180 * 100) + '%');
  }
  function dibujarObjetivo() {
    objetivoG.setAttribute('transform', `rotate(${-objetivo} ${C} ${C})`);
    objetivoG.style.opacity = Math.abs(objetivo - mostrado) > 0.5 ? 1 : 0;
    $('infoObj').textContent = objetivo + '°';
    presets.forEach(b => b.classList.toggle('activo', +b.dataset.a === objetivo));
  }

  // ---------- Movimiento (misma regla que el ESP32) ----------
  let tPrev = performance.now();
  function cuadro(t) {
    const dt = Math.min((t - tPrev) / 1000, 0.05); tPrev = t;
    const dist = objetivo - mostrado;
    if (Math.abs(dist) > 0.01) {
      const v = VELOCIDAD * Math.min(1, 0.2 + Math.abs(dist) / 20);  // frena suave al llegar
      const paso = v * dt;
      mostrado = Math.abs(dist) <= paso ? objetivo : mostrado + Math.sign(dist) * paso;
      dibujar(mostrado);
    }
    objetivoG.style.opacity = Math.abs(objetivo - mostrado) > 0.5 ? 1 : 0;
    requestAnimationFrame(cuadro);
  }

  // ---------- Fijar ángulo desde cualquier control ----------
  function fijar(a, origen) {
    a = Math.max(0, Math.min(180, Math.round(a)));
    objetivo = a;
    if (origen !== 'texto') txt.value = a;
    txt.classList.remove('error');
    dibujarObjetivo();
    if (origen !== 'remoto') enviar(a);
  }

  slider.addEventListener('pointerdown', () => arrastrando = true);
  slider.addEventListener('touchstart', () => arrastrando = true, {passive: true});
  const soltar = () => { if (arrastrando) { arrastrando = false; enviar(objetivo, true); } };
  window.addEventListener('pointerup', soltar);
  window.addEventListener('touchend', soltar);
  slider.addEventListener('input', () => {
    slider.style.setProperty('--p', (slider.value / 180 * 100) + '%');
    fijar(+slider.value, 'slider');
  });

  presets.forEach(b => b.addEventListener('click', () => fijar(+b.dataset.a, 'boton')));

  $('formLibre').addEventListener('submit', e => {
    e.preventDefault();
    const v = txt.value.trim();
    if (v === '' || isNaN(v) || +v < 0 || +v > 180) {
      txt.classList.remove('error'); void txt.offsetWidth; txt.classList.add('error');
      return;
    }
    fijar(+v, 'texto-ok');
    txt.blur();
  });

  // ---------- WebSocket ----------
  const estado = $('estado'), estadoTxt = $('estadoTxt');
  let ws = null, ultimoEnvio = 0, pendiente = null, temporizador = null, mensajes = 0;
  const DEMO = !location.hostname;   // abierto como archivo: sin ESP32

  function enviar(a, forzar) {
    if (!ws || ws.readyState !== 1) return;
    const ahora = performance.now();
    // Máximo un mensaje cada 15 ms al arrastrar; el último siempre se manda.
    if (forzar || ahora - ultimoEnvio >= 15) {
      ws.send('a' + a); ultimoEnvio = ahora; mensajes++; pendiente = null;
    } else {
      pendiente = a;
      clearTimeout(temporizador);
      temporizador = setTimeout(() => pendiente !== null && enviar(pendiente, true), 15);
    }
  }

  function conectar() {
    ws = new WebSocket(`ws://${location.hostname}:81/`);
    ws.onopen = () => { estado.className = 'estado ok'; estadoTxt.textContent = 'Conectado'; };
    ws.onclose = () => {
      estado.className = 'estado'; estadoTxt.textContent = 'Reconectando…';
      setTimeout(conectar, 1000);
    };
    ws.onmessage = e => {
      const d = e.data, tipo = d[0], valor = d.slice(1);
      if (tipo === 't') {                     // otro celular (o el arranque) movió el servo
        if (!arrastrando) fijar(+valor, 'remoto');
      } else if (tipo === 'P') {              // eco del ping
        $('lat').textContent = Math.round(performance.now() - +valor) + ' ms';
      }
    };
  }

  setInterval(() => {
    if (ws && ws.readyState === 1) ws.send('p' + performance.now().toFixed(1));
    $('mps').textContent = mensajes; mensajes = 0;
  }, 1000);

  if (DEMO) { estado.className = 'estado demo'; estadoTxt.textContent = 'Modo demo'; }
  else conectar();

  dibujar(mostrado); dibujarObjetivo();
  requestAnimationFrame(cuadro);
})();
</script>
</body>
</html>
)rawliteral";

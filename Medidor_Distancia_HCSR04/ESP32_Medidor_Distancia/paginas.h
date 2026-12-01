/*
 * ============================================================
 *  PAGINAS - el HTML que ve el navegador
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Van guardadas en la memoria de programa (PROGMEM) para no
 *  gastar RAM. Son dos:
 *
 *    PAGINA_PORTAL    elegir el WiFi y escribir la clave
 *    PAGINA_MEDIDOR   la distancia en vivo, por WebSocket
 *
 *  No cargan nada de internet (ni fuentes ni librerias): asi
 *  funcionan igual dentro del portal, donde no hay salida.
 * ============================================================
 */

#pragma once
#include <Arduino.h>

// ------------------ estilo comun ------------------
#define ESTILO_COMUN \
  "*{box-sizing:border-box}" \
  "body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#EFE9D9;color:#0F0F0F}" \
  "header{background:#0F0F0F;color:#FFF8EA;padding:14px 18px;display:flex;justify-content:space-between;align-items:center}" \
  ".marca{font-weight:900;letter-spacing:2px}.modelo{font-size:12px;letter-spacing:1px;color:#F5C518}" \
  "main{max-width:520px;margin:0 auto;padding:18px}" \
  "h1{font-size:24px;margin:8px 0 4px}h2{font-size:16px;margin:0}" \
  ".sub{margin:0 0 16px;color:#444}" \
  ".tarjeta{background:#FFF8EA;border:3px solid #0F0F0F;box-shadow:6px 6px 0 #0F0F0F;padding:18px;margin:14px 0}" \
  "button{font:inherit;font-weight:800;background:#F5C518;color:#0F0F0F;border:3px solid #0F0F0F;box-shadow:4px 4px 0 #0F0F0F;padding:12px 18px;width:100%;cursor:pointer}" \
  "button.sec{width:auto;background:#FFF8EA;box-shadow:none;padding:6px 12px;font-size:13px}" \
  "button:disabled{opacity:.5}" \
  ".centro{text-align:center}.chico{font-size:13px;color:#444}" \
  "footer{text-align:center;font-size:12px;color:#444;padding:18px}" \
  "a{color:#C8417F;font-weight:700}"

// ------------------ EL PORTAL (elegir el WiFi) ------------------
const char PAGINA_PORTAL[] PROGMEM = R"HTML(<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Medidor Tostatronic - WiFi</title>
<style>)HTML" ESTILO_COMUN R"HTML(
.aviso{background:#E5384F;color:#fff;border:3px solid #0F0F0F;padding:10px 14px;margin:12px 0;font-weight:700}
.fila{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
ul{list-style:none;margin:0;padding:0}
li{background:#FFF8EA;border:3px solid #0F0F0F;margin:8px 0;padding:12px 14px;display:flex;align-items:center;gap:10px;cursor:pointer}
li:active{background:#FBE38A}
.ssid{flex:1;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.marcaRed{font-size:11px;border:2px solid #0F0F0F;padding:1px 6px}
.barras{display:flex;align-items:flex-end;gap:2px;height:16px}
.barras i{width:4px;background:#B9BFCC}.barras i.on{background:#0F0F0F}
.barras i:nth-child(1){height:4px}.barras i:nth-child(2){height:8px}.barras i:nth-child(3){height:12px}.barras i:nth-child(4){height:16px}
label{display:block;font-weight:700;margin:12px 0 6px}
input[type=password],input[type=text]{font:inherit;width:100%;padding:12px;border:3px solid #0F0F0F;background:#fff}
.ver{display:flex;gap:8px;align-items:center;margin:10px 0 16px;font-size:14px}
.elegida{font-size:20px;font-weight:900;margin:6px 0}
.giro{width:44px;height:44px;border:6px solid #B9BFCC;border-top-color:#E85A1F;border-radius:50%;margin:6px auto 14px;animation:g 1s linear infinite}
@keyframes g{to{transform:rotate(360deg)}}
.ok{font-size:44px;margin:0;color:#3FAE5A;font-weight:900}
.ip{display:inline-block;font:900 22px ui-monospace,Consolas,monospace;background:#F5C518;border:3px solid #0F0F0F;padding:8px 12px;margin:8px 0}
</style>
</head>
<body>
<header><span class="marca">TOSTATRONIC</span><span class="modelo">MEDIDOR DE DISTANCIA</span></header>
<main>
  <h1>Conecta tu medidor al WiFi</h1>
  <p class="sub">Elige tu red, escribe la clave y listo. El sensor sigue midiendo mientras tanto.</p>

  <div id="aviso" class="aviso" hidden></div>

  <section id="vistaRedes">
    <div class="fila"><h2>Redes disponibles</h2><button id="btnBuscar" class="sec">Buscar de nuevo</button></div>
    <ul id="lista"></ul>
    <p id="nota" class="chico">Buscando redes…</p>
  </section>

  <section id="vistaClave" class="tarjeta" hidden>
    <h2>Red elegida</h2>
    <p id="elegida" class="elegida"></p>
    <div id="bloqueClave">
      <label for="clave">Clave del WiFi</label>
      <input id="clave" type="password" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="64">
      <div class="ver"><input id="verClave" type="checkbox"><span>Mostrar clave</span></div>
    </div>
    <button id="btnConectar">Conectar</button>
    <p class="centro"><button id="btnVolver" class="sec">Elegir otra red</button></p>
  </section>

  <section id="vistaEspera" class="tarjeta centro" hidden>
    <div class="giro"></div>
    <p>Conectando a <b id="esperaSsid"></b>…</p>
    <p class="chico">Puede tardar hasta 20 segundos.</p>
  </section>

  <section id="vistaLista" class="tarjeta centro" hidden>
    <p class="ok">✓</p>
    <p><b>¡Medidor conectado!</b></p>
    <span id="ip" class="ip"></span>
    <p class="chico">Conéctate a tu WiFi y abre esa dirección en el navegador.
    También funciona <b id="mdns"></b>.</p>
    <p class="chico">Para cambiar de red más adelante, toca «Olvidar este WiFi» en la página del medidor.</p>
  </section>
</main>
<footer>
  <p><a href="/medidor">Ver la distancia sin conectarlo al WiFi</a></p>
  <p>Desarrollado por <b>Tostatronic</b> — Ing. Jorge Alvarado</p>
</footer>
<script>
const $=id=>document.getElementById(id);
const vistas=['vistaRedes','vistaClave','vistaEspera','vistaLista'];
let red=null, sondeoRedes=null, sondeoEstado=null;

function ver(v){vistas.forEach(x=>$(x).hidden=(x!==v));}
function aviso(t){$('aviso').textContent=t||'';$('aviso').hidden=!t;}
function barras(rssi){
  const n=rssi>-55?4:rssi>-67?3:rssi>-78?2:1, d=document.createElement('span');
  d.className='barras';
  for(let i=1;i<=4;i++){const b=document.createElement('i');if(i<=n)b.className='on';d.appendChild(b);}
  return d;
}

function pintar(redes){
  // Un mismo nombre puede venir repetido (varios repetidores): se deja
  // solo el de mejor senal.
  const mejor={};
  redes.forEach(r=>{if(r.ssid&&(!mejor[r.ssid]||r.rssi>mejor[r.ssid].rssi))mejor[r.ssid]=r;});
  const orden=Object.values(mejor).sort((a,b)=>b.rssi-a.rssi);
  const ul=$('lista');ul.innerHTML='';
  orden.forEach(r=>{
    const li=document.createElement('li'), s=document.createElement('span');
    s.className='ssid';s.textContent=r.ssid;li.appendChild(s);
    if(r.segura){const c=document.createElement('span');c.className='marcaRed';c.textContent='clave';li.appendChild(c);}
    li.appendChild(barras(r.rssi));
    li.onclick=()=>elegir(r);
    ul.appendChild(li);
  });
  $('nota').hidden=orden.length>0;
  $('nota').textContent='No se encontraron redes. Intenta de nuevo.';
}

function buscar(nuevo){
  clearTimeout(sondeoRedes);
  $('btnBuscar').disabled=true;
  if(nuevo){$('lista').innerHTML='';$('nota').hidden=false;$('nota').textContent='Buscando redes…';}
  fetch('/redes'+(nuevo?'?nuevo=1':'')).then(r=>r.json()).then(j=>{
    if(j.estado==='listo'){pintar(j.redes);$('btnBuscar').disabled=false;}
    else sondeoRedes=setTimeout(()=>buscar(false),1200);
  }).catch(()=>{sondeoRedes=setTimeout(()=>buscar(false),2000);});
}

function elegir(r){
  red=r;aviso('');
  $('elegida').textContent=r.ssid;
  $('bloqueClave').hidden=!r.segura;
  $('clave').value='';
  ver('vistaClave');
  if(r.segura)$('clave').focus();
}

function conectar(){
  const clave=red.segura?$('clave').value:'';
  if(red.segura&&clave.length<8){aviso('La clave debe tener al menos 8 caracteres.');return;}
  aviso('');
  $('esperaSsid').textContent=red.ssid;
  ver('vistaEspera');
  const datos=new URLSearchParams({ssid:red.ssid,clave:clave});
  fetch('/conectar',{method:'POST',body:datos}).then(r=>{
    if(!r.ok)throw 0;
    sondeoEstado=setTimeout(estado,1500);
  }).catch(()=>{aviso('No se pudo enviar la clave. Intenta de nuevo.');ver('vistaClave');});
}

function conectada(j){
  $('ip').textContent='http://'+j.ip;
  $('mdns').textContent='http://'+j.mdns+'.local';
  ver('vistaLista');
}

function estado(){
  // Al enlazarse, la placa puede mover su red al canal del router y el
  // telefono se suelta un instante: por eso los errores solo reintentan.
  fetch('/estado').then(r=>r.json()).then(j=>{
    if(j.red==='conectada')conectada(j);
    else if(j.fallo){
      aviso('No se pudo conectar a "'+j.ssid+'". Revisa la clave e intenta de nuevo.');
      ver(red?'vistaClave':'vistaRedes');
    }else sondeoEstado=setTimeout(estado,1000);
  }).catch(()=>{sondeoEstado=setTimeout(estado,1500);});
}

$('btnBuscar').onclick=()=>buscar(true);
$('btnConectar').onclick=conectar;
$('btnVolver').onclick=()=>{aviso('');ver('vistaRedes');};
$('verClave').onchange=e=>{$('clave').type=e.target.checked?'text':'password';};
$('clave').onkeydown=e=>{if(e.key==='Enter')conectar();};

// Si la red guardada no respondio, o ya hay un intento en curso, se avisa de entrada.
fetch('/estado').then(r=>r.json()).then(j=>{
  if(j.red==='conectada')conectada(j);
  else if(j.red==='conectando'){$('esperaSsid').textContent=j.ssid;ver('vistaEspera');estado();}
  else if(j.fallo)aviso('No se pudo conectar a "'+j.ssid+'". Elige la red otra vez.');
}).catch(()=>{});
buscar(false);
</script>
</body>
</html>
)HTML";

// ------------------ EL MEDIDOR (distancia en vivo) ------------------
const char PAGINA_MEDIDOR[] PROGMEM = R"HTML(<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Medidor de distancia - Tostatronic</title>
<style>)HTML" ESTILO_COMUN R"HTML(
.estado{display:inline-block;font-size:12px;font-weight:800;letter-spacing:1px;border:3px solid #0F0F0F;padding:3px 10px;background:#B9BFCC}
.estado.vivo{background:#3FAE5A;color:#fff}
.num{font:900 96px/1 ui-monospace,Consolas,monospace;margin:14px 0 0;letter-spacing:-2px}
.uni{font-size:28px;font-weight:900;margin-left:6px}
.metros{font:700 18px ui-monospace,Consolas,monospace;color:#444;margin:6px 0 16px}
.riel{position:relative;height:34px;border:3px solid #0F0F0F;background:#fff}
.barra{height:100%;width:0;background:#E85A1F;transition:width .09s linear}
.regla{display:flex;justify-content:space-between;font:700 12px ui-monospace,Consolas,monospace;margin-top:4px}
.fuera .num{color:#B9BFCC}.fuera .barra{background:#B9BFCC}
.datos{display:flex;gap:10px;margin-top:16px}
.dato{flex:1;border:3px solid #0F0F0F;background:#FBE38A;padding:8px;text-align:center}
.dato b{display:block;font:900 20px ui-monospace,Consolas,monospace}
.dato span{font-size:11px;letter-spacing:1px}
.wifi{box-shadow:3px 3px 0 #0F0F0F;padding:12px 14px}
.wifi h2{font-size:13px;letter-spacing:1px;margin-bottom:6px}
.wifi p{margin:6px 0}
.botones{display:flex;gap:8px;justify-content:center;flex-wrap:wrap}
button.peligro{background:#E5384F;color:#fff}
</style>
</head>
<body>
<header><span class="marca">TOSTATRONIC</span><span class="modelo">MEDIDOR DE DISTANCIA</span></header>
<main>
  <div id="tarjeta" class="tarjeta centro fuera">
    <span id="estado" class="estado">CONECTANDO…</span>
    <p class="num"><span id="cm">--</span><span class="uni">cm</span></p>
    <p id="metros" class="metros">esperando al sensor</p>
    <div class="riel"><div id="barra" class="barra"></div></div>
    <div class="regla"><span>0</span><span>1 m</span><span>2 m</span><span>3 m</span><span>4 m</span></div>
    <div class="datos">
      <div class="dato"><b id="min">--</b><span>MÍNIMA cm</span></div>
      <div class="dato"><b id="max">--</b><span>MÁXIMA cm</span></div>
      <div class="dato"><b id="porSeg">0</b><span>LECTURAS / s</span></div>
    </div>
    <p class="centro" style="margin:16px 0 0"><button id="btnReiniciar" class="sec">Reiniciar mínima y máxima</button></p>
  </div>
  <p class="chico centro">Sensor ultrasónico HC-SR04 · mide de 2 cm a 4 m · la distancia llega por WebSocket.</p>

  <section id="wifi" class="tarjeta wifi centro" hidden>
    <h2>WIFI</h2>
    <p id="wifiInfo" class="chico"></p>
    <div id="bloqueOlvidar" hidden>
      <p><button id="btnOlvidar" class="sec">Olvidar este WiFi</button></p>
      <div id="confirmar" hidden>
        <p class="chico">La placa borrará esta red y abrirá su propia red <b id="apNombre"></b> para que elijas otra. ¿Seguro?</p>
        <div class="botones"><button id="btnSi" class="sec peligro">Sí, olvidar</button><button id="btnNo" class="sec">Cancelar</button></div>
      </div>
    </div>
    <p id="elegirWifi" hidden><a href="/">Elegir un WiFi</a></p>
    <p id="wifiAviso" class="chico" hidden></p>
  </section>
</main>
<footer>
  <p>Desarrollado por <b>Tostatronic</b> — Ing. Jorge Alvarado</p>
</footer>
<script>
const $=id=>document.getElementById(id);
const MAXIMO=400;              // cm que caben en la barra
let minimo=null, maximo=null, cuenta=0;

function pintar(cm){
  const fuera=cm<0;
  $('tarjeta').classList.toggle('fuera',fuera);
  if(fuera){
    $('cm').textContent='--';
    $('metros').textContent='fuera de rango';
    $('barra').style.width='0';
    return;
  }
  $('cm').textContent=cm.toFixed(1);
  $('metros').textContent=(cm/100).toFixed(2)+' m';
  $('barra').style.width=Math.min(100,cm/MAXIMO*100)+'%';
  if(minimo===null||cm<minimo){minimo=cm;$('min').textContent=cm.toFixed(1);}
  if(maximo===null||cm>maximo){maximo=cm;$('max').textContent=cm.toFixed(1);}
}

let olvidado=false, abiertoAntes=false;

function conectar(){
  // El WebSocket vive en el puerto 81 de la misma placa.
  const ws=new WebSocket('ws://'+location.hostname+':81/');
  ws.onopen=()=>{
    $('estado').textContent='EN VIVO';$('estado').classList.add('vivo');
    if(abiertoAntes)wifi();      // se habia cortado: la red pudo cambiar
    abiertoAntes=true;
  };
  ws.onmessage=e=>{cuenta++;pintar(parseFloat(e.data));};   // cada mensaje es una distancia
  ws.onclose=()=>{
    $('estado').classList.remove('vivo');
    if(olvidado){$('estado').textContent='SIN WIFI';return;}   // ya no hay a donde volver
    $('estado').textContent='RECONECTANDO…';
    setTimeout(conectar,1500);   // si se corta, se vuelve a intentar sola
  };
  ws.onerror=()=>ws.close();
}

// ---- WiFi: a que red esta la placa y boton para olvidarla ----
// "Olvidar" solo se ofrece entrando por tu WiFi. Entrando por la red de la
// placa (portal) se ofrece "Elegir un WiFi": ahi la direccion / es el portal.
let ap='Tostatronic-Medidor';

function wifiAviso(t){$('wifiAviso').textContent=t||'';$('wifiAviso').hidden=!t;}

function wifi(){
  fetch('/estado').then(r=>r.json()).then(j=>{
    if(olvidado)return;
    if(j.ap)ap=j.ap;
    let t;
    if(j.red==='conectada')t='Conectada a «'+j.ssid+'» · IP '+j.ip;
    else if(j.red==='conectando')t='Conectando a «'+j.ssid+'»…';
    else t='Sin WiFi: estás en la red propia de la placa, «'+ap+'».';
    $('wifiInfo').textContent=t;
    $('bloqueOlvidar').hidden=!(j.red==='conectada'&&!j.desdePortal);
    $('elegirWifi').hidden=!(j.desdePortal&&j.red!=='conectada');
    $('wifi').hidden=false;
  }).catch(()=>{});
}

function pedirConfirmacion(si){
  $('btnOlvidar').hidden=si;
  $('confirmar').hidden=!si;
  $('apNombre').textContent='«'+ap+'»';
  wifiAviso('');
}

function olvidar(){
  $('btnSi').disabled=$('btnNo').disabled=true;
  fetch('/olvidar',{method:'POST'}).then(r=>{
    if(!r.ok)throw 0;
    olvidado=true;
    $('bloqueOlvidar').hidden=true;
    $('wifiInfo').textContent='Listo: la placa borró la red y abrió su propia red «'+ap+'».';
    wifiAviso('Conéctate a «'+ap+'» con tu teléfono o tu compu para elegir otro WiFi. '+
              'Si la página no se abre sola, entra a http://192.168.4.1');
  }).catch(()=>{
    wifiAviso('No se pudo enviar la orden. Intenta de nuevo.');
  }).finally(()=>{$('btnSi').disabled=$('btnNo').disabled=false;});
}

setInterval(()=>{$('porSeg').textContent=cuenta;cuenta=0;},1000);
$('btnReiniciar').onclick=()=>{minimo=maximo=null;$('min').textContent=$('max').textContent='--';};
$('btnOlvidar').onclick=()=>pedirConfirmacion(true);
$('btnNo').onclick=()=>pedirConfirmacion(false);
$('btnSi').onclick=olvidar;
conectar();
wifi();
</script>
</body>
</html>
)HTML";

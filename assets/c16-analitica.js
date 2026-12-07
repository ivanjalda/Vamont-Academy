/* Analítica propia con consentimiento · Community16 LLC
   - Sin cookies, sin IP guardada, sin terceros de publicidad, sin datos personales.
   - Solo si la persona pulsa Aceptar se envían eventos anónimos de ESTA web.
   - Mientras no haya dirección de recogida (window.C16_ANALITICA_URL vacío) funciona EN SECO: no envía nada.
   - Marcar elementos: data-evento="registro" (formulario/botón de alta), data-evento="premium" (botón Premium). Pago: <body data-evento-pagina="pago">. */
(function () {
  var ENDPOINT = (window.C16_ANALITICA_URL || "");
  var CLAVE = "c16_consentimiento";
  var es = !/^\/en(\/|$)/.test(location.pathname) && !/^en/i.test(document.documentElement.lang || "es");
  var T = es ? { t: "Usamos estadísticas anónimas de esta web, solo si aceptas. Sin cookies ni datos personales.", a: "Aceptar", r: "Rechazar" }
             : { t: "We use anonymous statistics of this site, only if you accept. No cookies, no personal data.", a: "Accept", r: "Reject" };
  var estado = null; try { estado = localStorage.getItem(CLAVE); } catch (e) {}
  var sesion = Math.random().toString(36).slice(2) + Date.now().toString(36);
  var maxScroll = 0, t0 = Date.now(), enviado = false;
  function enviar(tipo, extra) {
    if (estado !== "si" || !ENDPOINT) return;
    var d = { tipo: tipo, ruta: location.pathname, idioma: es ? "es" : "en", sesion: sesion, t: Math.round((Date.now() - t0) / 1000) };
    if (extra) for (var k in extra) d[k] = extra[k];
    try { navigator.sendBeacon(ENDPOINT, new Blob([JSON.stringify(d)], { type: "text/plain" })); } catch (e) {}
  }
  function arrancar() {
    enviar("pagina_vista");
    if ((document.body.getAttribute("data-evento-pagina") || "") === "pago") enviar("pago");
    document.addEventListener("click", function (e) {
      var el = e.target.closest && e.target.closest("[data-evento]");
      if (el) enviar("clic_" + el.getAttribute("data-evento"));
    }, true);
    document.addEventListener("submit", function (e) {
      var el = e.target && e.target.getAttribute && e.target.getAttribute("data-evento");
      if (el) enviar(el);
    }, true);
    window.addEventListener("scroll", function () {
      var h = document.documentElement; var p = Math.round(100 * (h.scrollTop + innerHeight) / Math.max(h.scrollHeight, 1));
      if (p > maxScroll) maxScroll = p;
    }, { passive: true });
    window.addEventListener("pagehide", function () { if (!enviado) { enviado = true; enviar("salida", { scroll: maxScroll }); } });
  }
  function guardar(v) { try { localStorage.setItem(CLAVE, v); } catch (e) {} estado = v; var b = document.getElementById("c16-aviso"); if (b) b.remove(); if (v === "si") arrancar(); }
  function banner() {
    var b = document.createElement("div"); b.id = "c16-aviso"; b.setAttribute("role", "dialog"); b.setAttribute("aria-label", T.t);
    b.style.cssText = "position:fixed;left:0;right:0;bottom:0;z-index:2147483000;background:#111;color:#fff;font:14px/1.4 system-ui,sans-serif;padding:12px 16px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;justify-content:center;box-shadow:0 -2px 12px rgba(0,0,0,.35)";
    var s = "padding:9px 20px;border-radius:6px;border:2px solid #fff;font:600 14px system-ui,sans-serif;cursor:pointer;background:#fff;color:#111";
    b.innerHTML = '<span style="max-width:720px">' + T.t + '</span><button type="button" id="c16-no" style="' + s + '">' + T.r + '</button><button type="button" id="c16-si" style="' + s + '">' + T.a + '</button>';
    document.body.appendChild(b);
    document.getElementById("c16-si").onclick = function () { guardar("si"); };
    document.getElementById("c16-no").onclick = function () { guardar("no"); };
  }
  function listo() { if (estado === "si") arrancar(); else if (estado !== "no") banner(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", listo); else listo();
})();

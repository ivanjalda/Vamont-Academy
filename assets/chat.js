/* Valmont & Co. — asistente de atención al cliente (ES/EN). Sin servidor: responde con las preguntas
   frecuentes y el catálogo real de la web; lo que no sabe lo pasa a una persona por WhatsApp o correo. */
(function () {
  "use strict";
  var WA = "https://wa.me/15054375675", MAIL = "info@valmontco.com";
  var CAT = [];
  function lang() { return (document.documentElement.lang || "es").slice(0, 2) === "en" ? "en" : "es"; }
  var TX = {
    es: {
      open: "¿Dudas? Te ayudamos", title: "Atención al cliente · Valmont & Co.",
      hello: "Hola 👋 Soy el asistente de Valmont & Co. Elige una pregunta o escríbeme la tuya.",
      ph: "Escribe tu pregunta…", send: "Enviar", human: "Hablar con una persona",
      humanT: "Te atendemos en persona por WhatsApp o por correo (" + MAIL + "). Respondemos lo antes posible.",
      wa: "Escribir por WhatsApp", mail: "Escribir un correo", found: "Esto puede interesarte:",
      none: "No tengo esa respuesta exacta. Te paso con una persona del equipo:",
      q: [
        ["¿Cómo recibo mi libro o curso?", "Justo después de pagar te aparece el botón de descarga en la página de pago de Stripe, y además te llega el recibo con el enlace a tu correo. La entrega es inmediata, a cualquier hora."],
        ["¿Es seguro el pago?", "Sí. El pago lo procesa Stripe, una de las pasarelas más seguras del mundo. Nosotros nunca vemos ni guardamos los datos de tu tarjeta."],
        ["¿En qué idiomas están?", "Los libros y guías tienen edición en español y en inglés (cambia la edición con los botones «Español / Inglés»). Los cursos en vídeo están en español."],
        ["¿Puedo devolverlo?", "Al ser contenido digital la entrega es inmediata. Si el archivo no funciona o no lo recibes, escríbenos en 14 días y lo solucionamos o te devolvemos el dinero."],
        ["¿Lo tenéis en papel?", "Algunos libros también se venden en papel en Amazon: lo verás como botón «En papel en Amazon» en la ficha del libro."],
        ["¿Hay algo gratis?", "Sí: introducciones, prólogos y capítulos completos gratis, un artículo nuevo cada día y la Escuela de Mercados. Entra en «Gratis» del menú."],
        ["¿Qué son las suscripciones?", "Son informes mensuales de mercado por correo. Empieza con el plan gratis y pasa a Premium cuando quieras: lo tienes en «Suscripciones»."],
        ["¿Es asesoramiento financiero?", "No. Es contenido educativo para aprender a invertir con método. No damos recomendaciones personalizadas y toda inversión tiene riesgo."]
      ]
    },
    en: {
      open: "Questions? We can help", title: "Customer care · Valmont & Co.",
      hello: "Hi 👋 I'm the Valmont & Co. assistant. Pick a question or type your own.",
      ph: "Type your question…", send: "Send", human: "Talk to a person",
      humanT: "We help you personally on WhatsApp or by email (" + MAIL + "). We reply as soon as possible.",
      wa: "Message us on WhatsApp", mail: "Send an email", found: "You may be interested in:",
      none: "I don't have that exact answer. Let me connect you with a person on our team:",
      q: [
        ["How do I receive my book or course?", "Right after paying you get the download button on the Stripe payment page, and the receipt with the link arrives in your email. Delivery is instant, any time of day."],
        ["Is the payment secure?", "Yes. Payments are processed by Stripe, one of the most secure gateways in the world. We never see or store your card details."],
        ["Which languages?", "Books and guides come in English and Spanish editions (switch with the “English / Spanish” buttons). Video courses are in Spanish."],
        ["Can I get a refund?", "As digital content, delivery is instant. If the file doesn't work or you don't receive it, contact us within 14 days and we'll fix it or refund you."],
        ["Is it available in print?", "Some books are also sold in print on Amazon: look for the “Paperback on Amazon” button on the book page."],
        ["Is anything free?", "Yes: free introductions, prologues and full chapters, a new article every day and the Markets School. Open “Free” in the menu."],
        ["What are the subscriptions?", "Monthly market reports by email. Start with the free plan and upgrade to Premium whenever you like, under “Subscriptions”."],
        ["Is this financial advice?", "No. It's educational content to learn to invest with a method. We give no personal recommendations and all investing carries risk."]
      ]
    }
  };
  var KEYS = [
    [/descarg|recib|entreg|download|receive|deliver|enlace|link/i, 0], [/pago|pagar|tarjeta|segur|stripe|pay|card|secure/i, 1],
    [/idioma|ingl|espa|language|english|spanish/i, 2], [/devol|reembol|refund|return|garant/i, 3],
    [/papel|amazon|impres|print|paper/i, 4], [/grat|free|regal/i, 5], [/suscrip|subscri|mensual|monthly|premium|informe|report/i, 6],
    [/asesor|consej|recomend|advice|advis|riesgo|risk/i, 7]
  ];
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function css() {
    var st = document.createElement("style");
    st.textContent = "@media(max-width:700px){#vm-chat-b{padding:13px 15px!important;font-size:20px!important}#vm-chat-b .vmt{display:none}}#vm-chat-b{position:fixed;right:18px;bottom:18px;z-index:9999;background:#c9a45c;color:#0b1220;border:0;border-radius:999px;padding:14px 20px;font:600 15px/1 system-ui,sans-serif;box-shadow:0 8px 28px rgba(0,0,0,.35);cursor:pointer}" +
      "#vm-chat{position:fixed;right:18px;bottom:78px;z-index:9999;width:min(380px,calc(100vw - 36px));max-height:min(600px,calc(100vh - 110px));display:none;flex-direction:column;background:#0b1220;color:#f3efe6;border:1px solid #c9a45c;border-radius:16px;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.5);font:14px/1.45 system-ui,sans-serif}" +
      "#vm-chat.on{display:flex}#vm-chat header{display:flex;align-items:center;gap:10px;padding:12px 14px;background:#111b30;border-bottom:1px solid rgba(201,164,92,.35)}#vm-chat header img{width:30px;height:30px;border-radius:50%}#vm-chat header b{flex:1;font-family:Georgia,serif;color:#c9a45c}#vm-chat header button{background:none;border:0;color:#f3efe6;font-size:20px;cursor:pointer}" +
      "#vm-log{flex:1;overflow:auto;padding:12px}.vm-m{margin:0 0 10px;padding:10px 12px;border-radius:12px;max-width:88%}.vm-bot{background:#16223b}.vm-me{background:#c9a45c;color:#0b1220;margin-left:auto}.vm-m a{color:#c9a45c}.vm-me a{color:#0b1220}" +
      ".vm-q{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}.vm-q button,.vm-act a{background:transparent;border:1px solid rgba(201,164,92,.6);color:#f3efe6;border-radius:999px;padding:6px 10px;font-size:12.5px;cursor:pointer;text-decoration:none}.vm-act{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}" +
      "#vm-f{display:flex;gap:6px;padding:10px;border-top:1px solid rgba(201,164,92,.25)}#vm-f input{flex:1;border-radius:10px;border:1px solid #2a3a5c;background:#0f1930;color:#fff;padding:10px}#vm-f button{background:#c9a45c;color:#0b1220;border:0;border-radius:10px;padding:0 14px;font-weight:700;cursor:pointer}";
    document.head.appendChild(st);
  }
  function add(html, me) { var d = document.createElement("div"); d.className = "vm-m " + (me ? "vm-me" : "vm-bot"); d.innerHTML = html; $log.appendChild(d); $log.scrollTop = $log.scrollHeight; }
  function humanHtml(x) { return esc(x.humanT) + '<div class="vm-act"><a target="_blank" rel="noopener" href="' + WA + '">' + esc(x.wa) + '</a><a href="mailto:' + MAIL + '">' + esc(x.mail) + '</a></div>'; }
  function products(text) {
    var stop = /^(the|and|for|del|los|las|con|por|una|uno|que|como|libro|book|curso|course|quiero|want|precio|price)$/;
    var w = text.toLowerCase().split(/[^a-záéíóúñü0-9]+/).filter(function (x) { return x.length > 2 && !stop.test(x); });
    if (!w.length) return [];
    return CAT.filter(function (p) {
      var hay = (p.title + " " + (p.title_en || "") + " " + (p.title_es || "") + " " + p.id).toLowerCase();
      return w.some(function (x) { return hay.indexOf(x) >= 0; });
    }).slice(0, 3);
  }
  function answer(text) {
    var x = TX[lang()], hit = null;
    for (var i = 0; i < KEYS.length; i++) if (KEYS[i][0].test(text)) { hit = KEYS[i][1]; break; }
    var ps = products(text), out = "";
    if (hit !== null) out += esc(x.q[hit][1]);
    if (ps.length) out += (out ? "<br><br>" : "") + esc(x.found) + "<br>" + ps.map(function (p) {
      return '• <a href="/#/p/' + encodeURIComponent(p.id) + '">' + esc(String((lang() === "en" && p.title_en) || (lang() === "es" && p.title_es) || p.title).replace(/^"|"$/g, "")) + "</a>" + (p.price_usd > 0 ? " — $" + p.price_usd : "");
    }).join("<br>");
    if (!out) out = esc(x.none) + "<br>" + humanHtml(x);
    else out += '<div class="vm-act"><a href="#" data-vm-human="1">' + esc(x.human) + "</a></div>";
    add(out, false);
  }
  var $log, $box, started = false;
  var GUIDE = {
    es: { btn: "🧭 ¿Qué me conviene?", q1: "Para recomendarte bien: ¿cuál es tu punto de partida?",
      a1: [["zero", "Empiezo de cero"], ["more", "Ya invierto y quiero más"], ["trading", "Quiero hacer trading"], ["realty", "Inmuebles sin hipoteca"], ["inflation", "Proteger mis ahorros"]],
      q2: "¿Cómo prefieres aprender?", a2: [["read", "Leyendo (libro o guía)"], ["video", "Viendo vídeos (curso)"], ["free", "Empezar gratis"]],
      rec: "Mi recomendación para ti:", buy: "Comprar", see: "Ver ficha", get: "Descargar gratis",
      vid: "(curso en español)", subs: "¿Quieres seguir aprendiendo cada mes? Mira las suscripciones →", again: "Empezar de nuevo" },
    en: { btn: "🧭 What's right for me?", q1: "To recommend the right thing: where are you starting from?",
      a1: [["zero", "Starting from zero"], ["more", "I already invest and want more"], ["trading", "I want to trade"], ["realty", "Real estate without a mortgage"], ["inflation", "Protect my savings"]],
      q2: "How do you prefer to learn?", a2: [["read", "Reading (book or guide)"], ["video", "Watching videos (course)"], ["free", "Start free"]],
      rec: "My recommendation for you:", buy: "Buy", see: "See details", get: "Free download",
      vid: "(course taught in Spanish)", subs: "Want to keep learning every month? See the subscriptions →", again: "Start again" }
  };
  var PICK = {
    zero: { read: ["the-abcs-of-the-digital-stock-market-english-version", "el-abc-de-la-bolsa"], video: ["learn-about-the-stock-market-course-in-spanish"], free: ["the-gateway-to-valmont-global-market-entry-protocol-digital-edition-in-english-free-introduction", "the-valmont-gateway-global-market-entry-protocol-digital-edition-in-spanish-free-introduction"] },
    more: { read: ["beyond-the-abcs-advanced-strategies-to-multiply-your-capital-english-version", "beyond-the-abcs-advanced-strategies-to-multiply-your-capital-spanish-version"], video: ["learn-about-the-stock-market-course-in-spanish"], free: ["the-gateway-to-valmont-global-market-entry-protocol-digital-edition-in-english-free-introduction", "the-valmont-gateway-global-market-entry-protocol-digital-edition-in-spanish-free-introduction"] },
    trading: { read: ["complete-trading-guide-english-version-digital", "complete-trading-guide-spanish-version"], video: ["trading-course-in-spanish"], free: ["the-valmont-vantage-elite-trading-protocol-free-intro-edition-english-version", "the-valmont-vantage-elite-trading-protocol-free-intro-edition-spanish-version"] },
    realty: { read: ["real-estate-guide-to-the-stock-market-english-version-digital", "guide-to-real-estate-on-the-stock-market"], video: ["real-estate-courses-on-the-stock-market-in-spanish"], free: ["the-gateway-to-valmont-global-market-entry-protocol-digital-edition-in-english-free-introduction", "the-valmont-gateway-global-market-entry-protocol-digital-edition-in-spanish-free-introduction"] },
    inflation: { read: ["protect-yourself-from-inflation-english-version-digital-guide", "protect-yourself-against-inflation-spanish-version"], video: ["learn-about-the-stock-market-course-in-spanish"], free: ["the-gateway-to-valmont-global-market-entry-protocol-digital-edition-in-english-free-introduction", "the-valmont-gateway-global-market-entry-protocol-digital-edition-in-spanish-free-introduction"] }
  };
  var goal = null;
  function opts(list, attr) { return '<div class="vm-q">' + list.map(function (o) { return '<button ' + attr + '="' + o[0] + '">' + esc(o[1]) + "</button>"; }).join("") + "</div>"; }
  function titleOf(p) { return String((lang() === "en" && p.title_en) || (lang() === "es" && p.title_es) || p.title).replace(/^"|"$/g, ""); }
  function recommend(fmt) {
    var g = GUIDE[lang()], ids = (PICK[goal] || PICK.zero)[fmt] || [];
    var byId = {}; CAT.forEach(function (p) { byId[p.id] = p; });
    var cands = ids.map(function (i) { return byId[i]; }).filter(Boolean);
    var p = cands.filter(function (c) { return (c.lang || "es") === lang() || fmt === "video"; })[0] || cands[0];
    if (!p) { add(esc(TX[lang()].none) + humanHtml(TX[lang()]), false); return; }
    var h = esc(g.rec) + "<br><b>" + esc(titleOf(p)) + "</b>" + (fmt === "video" && lang() === "en" && !/spanish/i.test(titleOf(p)) ? " " + esc(g.vid) : "") +
      (p.price_usd > 0 ? " — $" + (+p.price_usd).toFixed(2) : "") + '<div class="vm-act">';
    if (p.price_usd > 0 && p.pay_url) h += '<a target="_blank" rel="noopener" href="' + esc(p.pay_url) + '">' + esc(g.buy) + " · $" + (+p.price_usd).toFixed(2) + "</a>";
    if (!(p.price_usd > 0) && p.free_url) h += '<a target="_blank" rel="noopener" href="' + esc(p.free_url) + '">' + esc(g.get) + "</a>";
    h += '<a href="/#/p/' + encodeURIComponent(p.id) + '">' + esc(g.see) + "</a></div>" +
      '<div class="vm-act"><a href="/#/s/subs">' + esc(g.subs) + '</a><a href="#" data-vm-guide="1">' + esc(g.again) + "</a></div>";
    add(h, false);
  }
  function guideStart() { var g = GUIDE[lang()]; goal = null; add(esc(g.btn), true); add(esc(g.q1) + opts(g.a1, "data-vm-g1"), false); }
  function start() {
    var x = TX[lang()];
    $log.innerHTML = "";
    add(esc(x.hello), false);
    var q = document.createElement("div"); q.className = "vm-q";
    q.innerHTML = '<button data-vm-guide="1">' + esc(GUIDE[lang()].btn) + "</button>" + x.q.map(function (it, i) { return '<button data-vm-q="' + i + '">' + esc(it[0]) + "</button>"; }).join("") + '<button data-vm-human="1">' + esc(x.human) + "</button>";
    $log.appendChild(q);
    document.getElementById("vm-in").placeholder = x.ph;
    document.getElementById("vm-send").textContent = x.send;
    document.querySelector("#vm-chat header b").textContent = x.title;
    started = true;
  }
  function init() {
    css();
    var b = document.createElement("button"); b.id = "vm-chat-b"; b.type = "button"; b.innerHTML = "💬<span class=\"vmt\"> " + TX[lang()].open + "</span>"; b.setAttribute("aria-label", TX[lang()].open);
    $box = document.createElement("div"); $box.id = "vm-chat"; $box.setAttribute("role", "dialog");
    $box.innerHTML = '<header><img src="/assets/brand/vc-seal-96.png" alt="V&amp;C"><b></b><button type="button" aria-label="' + (lang() === "en" ? "Close" : "Cerrar") + '" data-vm-close="1">×</button></header><div id="vm-log"></div>' +
      '<form id="vm-f"><input id="vm-in" autocomplete="off" maxlength="300" aria-label="' + TX[lang()].ph + '"><button id="vm-send" type="submit">' + TX[lang()].send + '</button></form>';
    document.body.appendChild(b); document.body.appendChild($box);
    $log = document.getElementById("vm-log");
    b.addEventListener("click", function () { $box.classList.toggle("on"); if (!started || $box.getAttribute("data-l") !== lang()) { $box.setAttribute("data-l", lang()); start(); } });
    $box.addEventListener("click", function (e) {
      var t = e.target, x = TX[lang()];
      if (t.getAttribute("data-vm-close")) { $box.classList.remove("on"); return; }
      if (t.getAttribute("data-vm-human")) { e.preventDefault(); add(esc(x.human), true); add(humanHtml(x), false); return; }
      if (t.getAttribute("data-vm-guide")) { e.preventDefault(); guideStart(); return; }
      var g1 = t.getAttribute("data-vm-g1"), g2 = t.getAttribute("data-vm-g2"), G = GUIDE[lang()];
      if (g1) { goal = g1; add(esc(t.textContent), true); add(esc(G.q2) + opts(G.a2, "data-vm-g2"), false); return; }
      if (g2) { add(esc(t.textContent), true); recommend(g2); return; }
      var qi = t.getAttribute("data-vm-q");
      if (qi !== null) { add(esc(x.q[+qi][0]), true); add(esc(x.q[+qi][1]) + '<div class="vm-act"><a href="#" data-vm-human="1">' + esc(x.human) + "</a></div>", false); }
      if (t.tagName === "A" && /^#\//.test(t.getAttribute("href") || "")) $box.classList.remove("on");
    });
    document.getElementById("vm-f").addEventListener("submit", function (e) {
      e.preventDefault(); var i = document.getElementById("vm-in"), v = i.value.trim(); if (!v) return;
      add(esc(v), true); i.value = ""; answer(v);
    });
    new MutationObserver(function () { b.innerHTML = "💬<span class=\"vmt\"> " + TX[lang()].open + "</span>"; b.setAttribute("aria-label", TX[lang()].open); var sd = document.getElementById("vm-send"), vi = document.getElementById("vm-in"), cl = $box.querySelector("[data-vm-close]"); if (sd) sd.textContent = TX[lang()].send; if (vi) { vi.setAttribute("aria-label", TX[lang()].ph); vi.setAttribute("placeholder", TX[lang()].ph); } if (cl) cl.setAttribute("aria-label", lang() === "en" ? "Close" : "Cerrar"); if (started && $box.getAttribute("data-l") !== lang()) { $box.setAttribute("data-l", lang()); start(); } })
      .observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
    fetch("/data/catalog.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (c) { CAT = (c && c.products) || []; }).catch(function () {});
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();

/* Valmont & Co. — tienda de la academia (sin librerías, sin servidor). */
(function () {
  "use strict";
  var T = {
    es: {
      nav: [["#/", "Inicio"], ["#/s/free", "Gratis"], ["#/s/book", "Libros"], ["#/s/guide", "Guías"], ["#/s/course", "Cursos"], ["#/mercados", "Escuela de Mercados"], ["#/articulos", "Artículos"], ["#/s/subs", "Suscripciones"], ["/esparta/", "Zona Esparta"]],
      hero: "Aprende a invertir en bolsa con método",
      heroSub: "Libros digitales, guías ilustradas y cursos en vídeo sobre el mercado de valores. Descarga inmediata tras el pago.",
      cta: "Empieza gratis", ctaB: "Ver libros",
      free: "Empieza gratis", book: "Libros digitales", guide: "Guías", course: "Cursos en vídeo", subs: "Suscripciones",
      freeSub: "Introducciones y prólogos gratuitos para conocer el método Valmont.",
      bookSub: "Ediciones digitales en español e inglés. ¿Lo prefieres en papel? También en Amazon.",
      guideSub: "Guías paso a paso con imágenes, en español e inglés.",
      courseSub: "Masterclasses en vídeo (en español; versión en inglés con subtítulos próximamente).",
      subsSub: "Información diaria de mercado en tu correo y en Telegram.",
      buy: "Comprar", get: "Descargar gratis", soon: "Muy pronto", amazon: "En papel en Amazon",
      edition: "Edición", only: "Ver solo", all: "Todas", esEd: "Español", enEd: "Inglés",
      instant: "Descarga inmediata · Pago seguro con Stripe", back: "← Volver",
      nexusT: "Nexus Terminal Pro", nexusTag: "Trading · Señales y pronósticos del mercado",
      nexusD: "Predice el mercado y te envía señales de trading: dónde entrar y dónde no, con pronósticos diarios calculados sobre miles de acciones, criptomonedas y divisas, y un historial público de aciertos.",
      nexusL: ["Señales de trading y pronósticos de cada sesión", "Avisos diarios por correo y Telegram", "Zonas Pro de la web: escáner completo y herramientas", "Histórico público de aciertos para comprobarlo todo"],
      nexusC: "Suscribirme a Nexus Pro", nexusP: "Plan Pro · 5 €/mes", nexusF: "También tiene versión gratis",
      equityT: "Equity Intrinsic Premium", equityTag: "Inversión · Predicción de acciones y valor intrínseco",
      equityD: "Predice qué acciones tienen recorrido y calcula cuánto vale de verdad cada empresa con datos oficiales: tres métodos de valoración, margen de seguridad y salud financiera.",
      equityL: ["Acciones por debajo de su valor real, cada día", "Resumen diario por correo en tu idioma", "Canal de Telegram con nuevas oportunidades", "Valoración con tres métodos y 10 años de cuentas"],
      equityC: "Ver planes de Equity Intrinsic", equityP: "Plan Premium · 5 €/mes", equityF: "También tiene versión gratis",
      promoT: "Pon en práctica lo aprendido", promoD: "Tus libros y cursos te dan el método. Nuestras plataformas te dan los datos de cada día.",
      join: "Unirme", none: "Pronto habrá productos aquí.",
      thanks: "¡Gracias por tu compra!", thanksD: "Tu enlace de descarga aparece en la página de pago y en el correo de Stripe. Si tienes cualquier problema, escríbenos.",
      legal: "Aviso legal", privacy: "Privacidad", terms: "Condiciones", refunds: "Devoluciones",
      fFmt: "Formato", fLang: "Idioma", fDel: "Entrega", fPay: "Pago", fGuar: "Garantía", fBook: "Libro digital", fGuide: "Guía digital", fCourse: "Curso en vídeo", fFree: "Descarga gratis", fEs: "Español", fEn: "Inglés", fNow: "Inmediata, al terminar el pago", fStripe: "Seguro con Stripe", fG: "Si el archivo no funciona o no te llega, en 14 días te lo solucionamos o te devolvemos el dinero", fEdu: "Contenido educativo: sin promesas de rentabilidad",
      w1: "Español e inglés", w2: "Descarga inmediata", w3: "Pago seguro con Stripe", w4: "Garantía de 14 días", w5: "Sin promesas falsas",
      disc: "Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida.",
      libT: "Biblioteca gratuita Valmont", libD: "Descarga nuestras introducciones y lee gratis capítulos completos de los libros y guías. Sin registro, sin tarjeta.",
      readT: "Lee gratis el primer capítulo", readD: "Fragmentos reales de nuestros libros y guías, para que conozcas el método antes de comprar.",
      read: "Leer gratis", readFrag: "Leer un fragmento gratis", sample: "Fragmento gratuito", fullT: "¿Te ha gustado? Consigue la obra completa",
      fullD: "Continúa donde lo has dejado con la edición digital completa. Descarga inmediata tras el pago.", getFull: "Conseguir la obra completa",
      courseFree: "Empieza gratis con la guía de este tema", downloads: "Descargas gratuitas",
      schoolT: "Escuela de Mercados Valmont", schoolD: "El mercado de valores explicado con el rigor de las grandes escuelas de negocio: cómo funciona, quién lo mueve y cómo empezar con método.",
      schoolCta: "Entrar en la Escuela de Mercados",
      waT: "¿Dudas? Escríbenos por WhatsApp",
      artsT: "Artículos de inversión y bolsa", artsD: "Un artículo nuevo cada día para aprender a invertir con método. En español y en inglés.",
      artDay: "Artículo del día", featDay: "Destacado del día", readArt: "Leer el artículo", seeAll: "Ver todos los artículos",
      artNone: "Muy pronto publicaremos el primer artículo.", artEnd: "Sigue aprendiendo gratis", artEndD: "Introducciones y capítulos completos de nuestros libros, sin registro y sin tarjeta.",
      seeProd: "Ver producto",
      from: "Desde", trust: "Pago seguro con Stripe · Descarga inmediata · Español e inglés", buyNow: "Comprar",
      planFreeT: "Plan Gratis", planFreeP: "0 $ · para siempre", planFreeL: ["Biblioteca gratuita: introducciones y prólogos", "Capítulos completos para leer en la web", "Un artículo nuevo de inversión cada día", "Escuela de Mercados: bolsas del mundo, rutas y calculadora"],
      planFreeC: "Empezar gratis", planFreeM: "Recibir el artículo del día por correo", perMonth: "/mes", planPaidTag: "Premium · suscripción mensual por correo",
      subsSoon: "Muy pronto · Avísame", subsFree: "Gratis y Premium: empieza gratis hoy y pasa a Premium cuando quieras."
    },
    en: {
      nav: [["#/", "Home"], ["#/s/free", "Free"], ["#/s/book", "Books"], ["#/s/guide", "Guides"], ["#/s/course", "Courses"], ["#/mercados", "Markets School"], ["#/articulos", "Articles"], ["#/s/subs", "Subscriptions"], ["/esparta/en/", "Sparta Zone"]],
      hero: "Learn to invest in the stock market with a method",
      heroSub: "Digital books, illustrated guides and video courses on the stock market. Instant download after payment.",
      cta: "Start free", ctaB: "See books",
      free: "Start free", book: "Digital books", guide: "Guides", course: "Video courses", subs: "Subscriptions",
      freeSub: "Free introductions and prologues to discover the Valmont method.",
      bookSub: "Digital editions in English and Spanish. Prefer paper? Also on Amazon.",
      guideSub: "Step-by-step illustrated guides, in English and Spanish.",
      courseSub: "Video masterclasses (in Spanish; English-subtitled version coming soon).",
      subsSub: "Daily market insight in your inbox and on Telegram.",
      buy: "Buy", get: "Free download", soon: "Coming soon", amazon: "Paperback on Amazon",
      edition: "Edition", only: "Show only", all: "All", esEd: "Spanish", enEd: "English",
      instant: "Instant download · Secure payment with Stripe", back: "← Back",
      nexusT: "Nexus Terminal Pro", nexusTag: "Trading · Market signals and forecasts",
      nexusD: "Predicts the market and sends you trading signals: where to enter and where not to, with daily forecasts across thousands of stocks, cryptocurrencies and forex pairs, plus a public track record.",
      nexusL: ["Trading signals and forecasts for every session", "Daily alerts by email and Telegram", "Pro areas of the site: full scanner and tools", "Public track record so you can check everything"],
      nexusC: "Subscribe to Nexus Pro", nexusP: "Pro plan · €5/month", nexusF: "Also has a free version",
      equityT: "Equity Intrinsic Premium", equityTag: "Investing · Stock predictions and intrinsic value",
      equityD: "Predicts which stocks have room to run and calculates what every company is really worth using official data: three valuation methods, margin of safety and financial health.",
      equityL: ["Stocks below their real value, every day", "Daily email summary in your language", "Telegram channel with new opportunities", "Three valuation methods and 10 years of financials"],
      equityC: "See Equity Intrinsic plans", equityP: "Premium plan · €5/month", equityF: "Also has a free version",
      promoT: "Put what you learn into practice", promoD: "Our books and courses give you the method. Our platforms give you the data every day.",
      join: "Join", none: "Products coming soon.",
      thanks: "Thank you for your purchase!", thanksD: "Your download link is shown on the payment page and in the Stripe email. If anything goes wrong, write to us.",
      legal: "Legal notice", privacy: "Privacy", terms: "Terms", refunds: "Refunds",
      fFmt: "Format", fLang: "Language", fDel: "Delivery", fPay: "Payment", fGuar: "Guarantee", fBook: "eBook", fGuide: "Digital guide", fCourse: "Video course", fFree: "Free download", fEs: "Spanish", fEn: "English", fNow: "Instant, right after payment", fStripe: "Secure with Stripe", fG: "If the file doesn't work or doesn't arrive, contact us within 14 days and we'll fix it or refund you", fEdu: "Educational content: no profit promises",
      w1: "English & Spanish", w2: "Instant download", w3: "Secure payment with Stripe", w4: "14-day guarantee", w5: "No false promises",
      disc: "Educational content. Not personalised financial advice. Investing involves risk of loss.",
      libT: "The Valmont free library", libD: "Download our introductions and read full chapters of our books and guides for free. No sign-up, no card.",
      readT: "Read the first chapter free", readD: "Real excerpts from our books and guides, so you can get to know the method before you buy.",
      read: "Read free", readFrag: "Read a free excerpt", sample: "Free excerpt", fullT: "Enjoyed it? Get the complete edition",
      fullD: "Pick up where you left off with the full digital edition. Instant download after payment.", getFull: "Get the complete edition",
      courseFree: "Start free with the guide on this topic", downloads: "Free downloads",
      schoolT: "Valmont Markets School", schoolD: "The stock market explained with the rigour of the great business schools: how it works, who moves it and how to start with a method.",
      schoolCta: "Enter the Markets School",
      waT: "Questions? Message us on WhatsApp",
      artsT: "Investing and stock market articles", artsD: "A new article every day to learn to invest with a method. In English and Spanish.",
      artDay: "Article of the day", featDay: "Featured today", readArt: "Read the article", seeAll: "See all articles",
      artNone: "Our first article is coming very soon.", artEnd: "Keep learning for free", artEndD: "Introductions and full chapters of our books, with no sign-up and no card.",
      seeProd: "View product",
      from: "From", trust: "Secure payment with Stripe · Instant download · English and Spanish", buyNow: "Buy",
      planFreeT: "Free plan", planFreeP: "$0 · forever", planFreeL: ["Free library: introductions and prologues", "Full chapters to read on the site", "A new investing article every day", "Markets School: world exchanges, learning path and calculator"],
      planFreeC: "Start free", planFreeM: "Get the article of the day by email", perMonth: "/month", planPaidTag: "Premium · monthly email subscription",
      subsSoon: "Coming soon · Notify me", subsFree: "Free and Premium: start free today and upgrade whenever you like."
    }
  };
  var L = "es", CAT = { products: [], links: {} }, ED = "auto", MU = {}, ART = [], DEST = {};
  /* cursos en vídeo -> guía gratuita del mismo tema */
  var COURSE_GUIDE = { "trading-course-in-spanish": "complete-trading-guide-spanish-version", "learn-about-the-stock-market-course-in-spanish": "get-to-know-the-stock-market-spanish-version", "real-estate-courses-on-the-stock-market-in-spanish": "guide-to-real-estate-on-the-stock-market", "real-estate-guide-to-the-stock-market-english-version-digital": "real-estate-guide-to-the-stock-market-english-version-digital" };
  try { L = localStorage.getItem("vl_lang") || ((navigator.language || "es").slice(0, 2) === "es" ? "es" : "en"); } catch (e) {}
  var QL = (location.search.match(/[?&]lang=(en|es)\b/) || [])[1];
  if (QL) { L = QL; try { localStorage.setItem("vl_lang", L); } catch (e) {} var cn = document.querySelector('link[rel="canonical"]'); if (cn && location.pathname === "/") cn.href = "https://valmontco.com/?lang=" + L; }
  function t(k) { return T[L][k]; }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function $(id) { return document.getElementById(id); }
  function money(v) { return "$" + (Math.round(v * 100) / 100).toFixed(2).replace(/\.00$/, ""); }

  function card(p) {
    var img = p.images && p.images[0] ? '<img loading="lazy" src="' + esc(p.images[0]) + '" alt="' + esc(p.title) + '">' : '<div class="ph">V</div>';
    var flag = p.kind === "course" ? "ES" : (p.lang || "es").toUpperCase();
    return '<a class="card" href="#/p/' + esc(p.id) + '">' + img + '<span class="flag">' + flag + '</span>' +
      '<h3>' + esc(p.title) + '</h3><div class="price">' + (p.price_usd > 0 ? (p.compare_usd ? '<s>' + money(p.compare_usd) + '</s> ' : '') + money(p.price_usd) : t("get")) + '</div>' +
      (p.pay_url && p.price_usd > 0 ? '<span class="buy-mini">' + t("buyNow") + ' →</span>' : '') + '</a>';
  }
  function kindOf(p) { return p.kind === "book" && /(^|-)guide(-|$)/.test(p.id) ? "guide" : p.kind; }
  function minPrice() {
    var v = CAT.products.filter(function (p) { return p.pay_url && p.price_usd > 0; }).map(function (p) { return +p.price_usd; });
    return v.length ? Math.min.apply(null, v) : 0;
  }
  function list(kind) {
    return CAT.products.filter(function (p) {
      if (kindOf(p) !== kind) return false;
      if (kind === "course" || ED === "all") return true;
      var want = ED === "auto" ? L : ED;
      return p.lang === want;
    });
  }
  function section(kind, limit) {
    var items = list(kind); if (limit) items = items.slice(0, limit);
    if (!items.length && limit) return "";
    return '<section class="sec"><div class="sec-h"><h2>' + t(kind) + '</h2><p>' + t(kind + "Sub") + '</p></div>' +
      (items.length ? '<div class="grid">' + items.map(card).join("") + '</div>' : '<p class="muted">' + t("none") + '</p>') + '</section>';
  }
  function edBar() {
    var o = [["auto", (L === "es" ? t("esEd") : t("enEd"))], ["es", t("esEd")], ["en", t("enEd")], ["all", t("all")]];
    return '<div class="edbar">' + t("edition") + ': ' + o.slice(1).map(function (x) {
      var on = (ED === x[0]) || (ED === "auto" && x[0] === L);
      return '<button class="' + (on ? "on" : "") + '" data-ed="' + x[0] + '">' + x[1] + '</button>';
    }).join("") + '</div>';
  }
  var UTM = "utm_source=valmont&utm_medium=web&utm_campaign=";
  function plat(key, full) {
    var l = CAT.links || {};
    var nexus = key === "nexus";
    var base = nexus ? (l.nexus || "https://nexusterminalalerts.com/") : (l.equity || "https://equityintrinsic.com/");
    var href = base + (base.indexOf("?") < 0 ? "?" : "&") + UTM + (full ? "suscripciones" : "promo") + (nexus ? "#pro" : "#planes");
    var logo = nexus ? "https://nexusterminalalerts.com/logo.png" : "https://equityintrinsic.com/logo-completo.png";
    var feats = full ? '<ul class="feat">' + (T[L][key + "L"] || []).map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>" : "";
    return '<a class="sub plat ' + key + '" target="_blank" rel="noopener" href="' + esc(href) + '">' +
      '<div class="plat-h"><img class="plat-logo" src="' + logo + '" alt="' + esc(t(key + "T")) + '" loading="lazy" onerror="this.style.display=\'none\'">' +
      '<div><span class="tag">' + esc(t(key + "Tag")) + '</span><h3>' + esc(t(key + "T")) + '</h3></div></div>' +
      '<p>' + esc(t(key + "D")) + '</p>' + feats +
      '<p class="free-note">' + esc(t(key + "F")) + '</p>' +
      '<div class="plat-f"><span class="pp">' + esc(t(key + "P")) + '</span><span class="btn">' + esc(t(key + "C")) + ' →</span></div></a>';
  }
  function planFree() {
    return '<div class="sub plan plan-free"><span class="tag">' + t("planFreeT") + '</span><h3>Valmont &amp; Co. · ' + t("planFreeT") + '</h3><div class="pp">' + t("planFreeP") + '</div>' +
      '<ul>' + t("planFreeL").map(function (x) { return '<li>' + x + '</li>'; }).join("") + '</ul>' +
      '<div class="plat-f"><a class="btn" href="#/s/free">' + t("planFreeC") + ' →</a> <a class="btn ghost" href="mailto:info@valmontco.com?subject=' + encodeURIComponent(L === "es" ? "Alta gratis: artículo del día" : "Free sign-up: article of the day") + '">' + t("planFreeM") + '</a></div></div>';
  }
  function planPaid(p) {
    var txt = String(p.body || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim().slice(0, 220);
    var act = p.pay_url ? '<a class="btn" href="' + esc(p.pay_url) + '">' + t("buyNow") + ' · ' + money(p.price_usd) + t("perMonth") + '</a>'
      : '<a class="btn off" href="mailto:info@valmontco.com?subject=' + encodeURIComponent(p.title.replace(/"/g, "")) + '">' + t("subsSoon") + '</a>';
    return '<div class="sub plan plan-paid">' + (p.images && p.images[0] ? '<img loading="lazy" src="' + esc(p.images[0]) + '" alt="' + esc(p.title) + '">' : '') +
      '<span class="tag">' + t("planPaidTag") + '</span><h3>' + esc(p.title.replace(/^"|"$/g, "")) + '</h3><div class="pp">' + (p.compare_usd ? '<s>' + money(p.compare_usd) + '</s> ' : '') + money(p.price_usd) + t("perMonth") + '</div>' +
      '<p>' + esc(txt) + '…</p><div class="plat-f">' + act + ' <a class="btn ghost" href="#/p/' + esc(p.id) + '">' + t("seeProd") + '</a></div></div>';
  }
  function subs() {
    var paid = CAT.products.filter(function (p) { return p.kind === "subscription"; });
    return '<section class="sec" id="suscripciones"><div class="sec-h"><h2>' + t("subs") + '</h2><p>' + t("subsFree") + '</p></div><div class="subs">' +
      planFree() + paid.map(planPaid).join("") + '</div></section>';
  }
  function promo() { return ""; }  /* Valmont solo muestra sus propios productos (regla de no mezclar negocios) */
  function byId(id) { return CAT.products.filter(function (x) { return x.id === id; })[0]; }
  function readCard(p) {
    var img = p.images && p.images[0] ? '<img loading="lazy" src="' + esc(p.images[0]) + '" alt="' + esc(p.title) + '">' : '<div class="ph">V</div>';
    return '<a class="card rc" href="#/m/' + esc(p.id) + '">' + img + '<span class="flag">' + (p.lang || "es").toUpperCase() + '</span><span class="ribbon">' + t("sample") + '</span>' +
      '<h3>' + esc(p.title) + '</h3><div class="price">' + t("read") + ' →</div></a>';
  }
  function readList() {
    return CAT.products.filter(function (p) {
      if (!MU[p.id]) return false;
      if (ED === "all") return true;
      return p.lang === (ED === "auto" ? L : ED);
    });
  }
  function readSection(limit) {
    var items = readList(); if (limit) items = items.slice(0, limit);
    if (!items.length) return "";
    return '<section class="sec"><div class="sec-h"><h2>' + t("readT") + '</h2><p>' + t("readD") + '</p></div><div class="grid">' + items.map(readCard).join("") + '</div></section>';
  }
  function freePage() {
    return '<section class="lib-hero"><img src="assets/brand/vc-seal.png" alt="Valmont &amp; Co." class="lib-seal"><div><span class="tag">Valmont &amp; Co.</span><h1>' + t("libT") + '</h1><p>' + t("libD") + '</p></div></section>' +
      edBar() + readSection() + section("free") + schoolTeaser();
  }
  function sample(id) {
    var p = byId(id);
    if (!p || !MU[id]) return freePage();
    var img = p.images && p.images[0] ? '<img src="' + esc(p.images[0]) + '" alt="' + esc(p.title) + '">' : '<div class="ph big">V</div>';
    var buy = p.pay_url ? '<a class="btn" href="' + esc(p.pay_url) + '">' + t("getFull") + ' · ' + money(p.price_usd) + '</a>' : '<a class="btn" href="#/p/' + esc(p.id) + '">' + t("getFull") + '</a>';
    return '<a class="back" href="#/s/free">' + t("back") + '</a><article class="reader"><aside class="r-side"><div class="r-cover">' + img + '</div>' +
      '<span class="flag">' + (p.lang || "es").toUpperCase() + '</span><h1>' + esc(p.title) + '</h1>' + buy + '<p class="muted small">' + t("instant") + '</p></aside>' +
      '<div class="r-main"><div class="r-head"><img src="assets/brand/vc-seal-96.png" alt="V&amp;C"><span>' + t("sample") + ' · Valmont &amp; Co.</span></div>' +
      '<div class="r-text">' + MU[id] + '</div>' +
      '<div class="r-end"><img src="assets/brand/vc-seal-96.png" alt="V&amp;C"><h2>' + t("fullT") + '</h2><p>' + t("fullD") + '</p>' + buy + '</div>' +
      '<p class="muted small">' + t("disc") + '</p></div></article>' + promo();
  }
  function schoolTeaser() {
    return '<section class="school-t"><div><span class="tag">' + (L === "es" ? "Nuevo" : "New") + '</span><h2>' + t("schoolT") + '</h2><p>' + t("schoolD") + '</p><a class="btn" href="#/mercados">' + t("schoolCta") + ' →</a></div>' +
      '<div class="school-clock" id="mini-clock"></div></section>';
  }
  /* Artículo del día y producto destacado (data/articulos.json y data/destacado.json, los crea web_diaria.py) */
  function artV(a) { return a[L] || a.es || a.en; }
  function artCard(a) {
    var v = artV(a);
    return '<a class="card art-c" href="#/a/' + esc(a.slug) + '"><span class="tag">' + esc(a.date) + ' · ' + L.toUpperCase() + '</span>' +
      '<h3>' + esc(v.title) + '</h3><p class="muted">' + esc(v.summary) + '</p><div class="price">' + t("readArt") + ' →</div></a>';
  }
  function articles() {
    return '<section class="lib-hero"><img src="assets/brand/vc-seal.png" alt="Valmont &amp; Co." class="lib-seal"><div><span class="tag">Valmont &amp; Co.</span><h1>' + t("artsT") + '</h1><p>' + t("artsD") + '</p></div></section>' +
      '<section class="sec">' + (ART.length ? '<div class="art-grid">' + ART.map(artCard).join("") + '</div>' : '<p class="muted">' + t("artNone") + '</p>') + '</section>' + promo();
  }
  function article(sl) {
    var a = ART.filter(function (x) { return x.slug === sl; })[0];
    if (!a) return articles();
    var v = artV(a);
    return '<a class="back" href="#/articulos">' + t("back") + '</a><article class="reader"><aside class="r-side"><div class="r-cover"><img src="assets/brand/vc-seal.png" alt="Valmont &amp; Co."></div>' +
      '<span class="flag">' + L.toUpperCase() + '</span><h1>' + esc(v.title) + '</h1><p class="muted small">' + esc(a.date) + '</p><a class="btn" href="#/s/free">' + t("cta") + '</a></aside>' +
      '<div class="r-main"><div class="r-head"><img src="assets/brand/vc-seal-96.png" alt="V&amp;C"><span>' + t("artDay") + ' · Valmont &amp; Co.</span></div>' +
      '<p class="art-lead">' + esc(v.summary) + '</p><div class="r-text">' + (v.html || "") + '</div>' +
      '<div class="r-end"><img src="assets/brand/vc-seal-96.png" alt="V&amp;C"><h2>' + t("artEnd") + '</h2><p>' + t("artEndD") + '</p><a class="btn" href="#/s/free">' + t("cta") + ' →</a> <a class="btn ghost" href="#/articulos">' + t("seeAll") + '</a></div>' +
      '<p class="muted small">' + t("disc") + '</p></div></article>' + promo();
  }
  function dayStrip() {
    var a = ART[0], p = DEST.id ? byId(DEST.id) : null, out = "";
    /* El destacado sale en la edición del visitante (o la elegida en «Edición»): si es de otro idioma y tiene pareja, se enseña la pareja */
    var wantEd = ED === "auto" ? L : ED;
    if (p && wantEd !== "all" && p.kind !== "course" && p.lang !== wantEd && p.pair) { var tw = byId(p.pair); if (tw && tw.pay_url && tw.price_usd > 0) p = tw; }
    if (a) { var v = artV(a); out += '<a class="day-box" href="#/a/' + esc(a.slug) + '"><span class="tag">' + t("artDay") + '</span><h3>' + esc(v.title) + '</h3><p>' + esc(v.summary) + '</p><span class="price">' + t("readArt") + ' →</span></a>'; }
    if (p) out += '<a class="day-box day-p" href="#/p/' + esc(p.id) + '">' + (p.images && p.images[0] ? '<img loading="lazy" src="' + esc(p.images[0]) + '" alt="' + esc(p.title) + '">' : '') +
      '<div><span class="tag">' + t("featDay") + '</span><h3>' + esc(p.title) + '</h3><span class="price">' + (p.price_usd > 0 ? money(p.price_usd) + ' · ' : '') + t("seeProd") + ' →</span></div></a>';
    return out ? '<section class="day-strip">' + out + '</section>' : "";
  }
  function home() {
    return '<section class="hero hero-lux"><img class="hero-logo" src="assets/brand/valmont-shield.jpg" alt="Valmont &amp; Co. — Investment &amp; Trading Academy" width="688" height="560"><h1>' + t("hero") + '</h1><p>' + t("heroSub") + '</p>' +
      (minPrice() ? '<p class="hero-price"><b>' + t("from") + ' ' + money(minPrice()) + '</b> · ' + t("trust") + '</p>' : '') +
      '<div><a class="btn" href="#/s/book">' + t("ctaB") + '</a> <a class="btn ghost" href="#/s/free">' + t("cta") + '</a></div></section>' +
      '<ul class="why">' + ["w1", "w2", "w3", "w4", "w5"].map(function (k) { return '<li>✓ ' + t(k) + '</li>'; }).join("") + '</ul>' +
      dayStrip() + edBar() + section("free", 4) + readSection(4) + section("book", 8) + promo() + schoolTeaser() + section("guide", 8) + section("course", 6) + subs();
  }
  function product(id) {
    var p = CAT.products.filter(function (x) { return x.id === id; })[0];
    if (!p) return home();
    var gal = (p.images || []).map(function (s) { return '<img src="' + esc(s) + '" alt="' + esc(p.title) + '">'; }).join("");
    var act;
    if (p.kind === "subscription") {
      return '<a class="back" href="#/s/subs">' + t("back") + '</a><section class="sec"><div class="sec-h"><h2>' + esc(p.title.replace(/^"|"$/g, "")) + '</h2><p>' + t("subsFree") + '</p></div><div class="subs">' + planPaid(p) + planFree() + '</div>' +
        '<div class="body">' + (p.body || "") + '</div><p class="muted small">' + t("disc") + '</p></section>';
    }
    if (p.kind === "free" && p.free_url) act = '<a class="btn" target="_blank" rel="noopener" href="' + esc(p.free_url) + '">' + t("get") + '</a>';
    else if (p.pay_url) act = '<a class="btn" href="' + esc(p.pay_url) + '">' + t("buy") + ' · ' + money(p.price_usd) + '</a><p class="muted small">' + t("instant") + '</p>';
    else act = '<span class="btn off">' + t("soon") + '</span>';
    if (MU[p.id]) act += ' <a class="btn ghost" href="#/m/' + esc(p.id) + '">' + t("readFrag") + '</a>';
    else if (COURSE_GUIDE[p.id] && MU[COURSE_GUIDE[p.id]]) act += ' <a class="btn ghost" href="#/m/' + esc(COURSE_GUIDE[p.id]) + '">' + t("courseFree") + '</a>';
    if (p.amazon_url || (CAT.amazon && p.kind === "book")) act += ' <a class="btn ghost" target="_blank" rel="noopener" href="' + esc(p.amazon_url || CAT.amazon) + '">' + t("amazon") + '</a>';
    var fk = p.kind === "free" ? "fFree" : (p.kind === "course" ? "fCourse" : (kindOf(p) === "guide" ? "fGuide" : "fBook"));
    act += '<ul class="facts"><li><b>' + t("fFmt") + ':</b> ' + t(fk) + '</li><li><b>' + t("fLang") + ':</b> ' + t((p.kind === "course" || (p.lang || "es") === "es") ? "fEs" : "fEn") + '</li>' +
      (p.price_usd > 0 ? '<li><b>' + t("fDel") + ':</b> ' + t("fNow") + '</li><li><b>' + t("fPay") + ':</b> ' + t("fStripe") + '</li><li><b>' + t("fGuar") + ':</b> ' + t("fG") + '</li>' : '') +
      '<li>' + t("fEdu") + '</li></ul>';
    if (p.pair) act += '<p class="small"><a href="#/p/' + esc(p.pair) + '">' + (p.lang === "en" ? (L === "es" ? "Edición en español →" : "Spanish edition →") : (L === "es" ? "Edición en inglés →" : "English edition →")) + '</a></p>';
    return '<a class="back" href="#/">' + t("back") + '</a><article class="prod"><div class="gal">' + (gal || '<div class="ph big">V</div>') + '</div><div class="info">' +
      '<span class="flag">' + (p.kind === "course" ? "ES" : (p.lang || "es").toUpperCase()) + '</span><h1>' + esc(p.title) + '</h1>' +
      '<div class="price big">' + (p.price_usd > 0 ? money(p.price_usd) : t("get")) + '</div>' + act +
      '<div class="body">' + (p.body || "") + '</div>' + nextStep(p) + '<p class="muted small">' + t("disc") + '</p></div></article>' + promo();
  }
  /* «Tu siguiente paso»: el mismo camino de 3 libros de «Empieza aquí» (portada), en cada ficha del camino.
     Solo enlaza a fichas que ya existen, con su precio real del catálogo. */
  var CAMINO = {
    en: ["the-abcs-of-the-digital-stock-market-english-version", "beyond-the-abcs-advanced-strategies-to-multiply-your-capital-english-version", "complete-trading-guide-english-version-digital"],
    es: ["el-abc-de-la-bolsa", "beyond-the-abcs-advanced-strategies-to-multiply-your-capital-spanish-version", "complete-trading-guide-spanish-version"]
  };
  function nextStep(p) {
    var ed = CAMINO.en.indexOf(p.id) >= 0 ? "en" : (CAMINO.es.indexOf(p.id) >= 0 ? "es" : null);
    if (!ed) return "";
    var i = CAMINO[ed].indexOf(p.id), last = i === CAMINO[ed].length - 1, q = byId(CAMINO[ed][last ? 0 : i + 1]);
    if (!q || !(q.price_usd > 0)) return "";
    var en = L === "en";
    var lab = (en ? "Step " : "Paso ") + (i + 1) + (en ? " of 3 in the Valmont method" : " de 3 del método Valmont");
    var hd = last ? (en ? "New to the stock market? Start with step 1" : "¿Empiezas de cero? Empieza por el paso 1") : (en ? "Your next step" : "Tu siguiente paso");
    var img = q.images && q.images[0] ? '<img loading="lazy" src="' + esc(q.images[0]) + '" alt="">' : "";
    return '<aside class="next-step"><span class="ns-l">' + lab + '</span><b class="ns-h">' + hd + '</b>' +
      '<a class="ns-c" href="#/p/' + esc(q.id) + '">' + img + '<span><span class="ns-t">' + esc(q.title) + '</span><span class="ns-p">' + money(q.price_usd) + ' · ' + (en ? "View →" : "Ver →") + '</span></span></a></aside>';
  }
  function legal(k) {
    var c = 'Valmont &amp; Co. — Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · info@valmontco.com';
    var txt = {
      es: { legal: "Valmont &amp; Co. es una marca de Community16 LLC (Nuevo México, EE. UU.). " + c,
            privacy: "Solo tratamos los datos necesarios para cobrar y entregar tu compra. Los pagos los procesa Stripe; no guardamos datos de tarjetas. Puedes pedir la eliminación de tus datos escribiendo a info@valmontco.com.",
            terms: "Los productos son contenido digital para uso personal. Queda prohibida su redistribución. El contenido es educativo y no constituye asesoramiento financiero.",
            refunds: "Al ser contenido digital de descarga inmediata, al comprar aceptas que la entrega empiece en el acto. Si el archivo no funciona o no lo recibes, escríbenos en 14 días y lo solucionamos o te devolvemos el dinero." },
      en: { legal: "Valmont &amp; Co. is a brand of Community16 LLC (New Mexico, USA). " + c,
            privacy: "We only process the data needed to charge and deliver your purchase. Payments are processed by Stripe; we never store card data. To request deletion of your data, write to info@valmontco.com.",
            terms: "Products are digital content for personal use. Redistribution is prohibited. Content is educational and not financial advice.",
            refunds: "As instantly downloadable digital content, by buying you agree that delivery starts immediately. If the file doesn't work or you don't receive it, contact us within 14 days and we'll fix it or refund you." }
    };
    return '<a class="back" href="#/">' + t("back") + '</a><article class="legal"><h1>' + t(k) + '</h1><p>' + txt[L][k] + '</p></article>';
  }
  function localize() {
    (CAT.products || []).forEach(function (p) {
      if (p._t === undefined) { p._t = p.title; p._b = p.body; if (p.images_web && p.images_web.length === (p.images || []).length) p.images = p.images_web; }
      if (L === "en" && p.title_en) { p.title = p.title_en; p.body = p.body_en || p._b; }
      else { p.title = (L === "es" && p.title_es) ? p.title_es : p._t; p.body = p._b; }
    });
  }

  function render() {
    localize();
    var h = location.hash || "#/", m;
    var html;
    if ((m = h.match(/^#\/p\/(.+)$/))) html = product(decodeURIComponent(m[1]));
    else if ((m = h.match(/^#\/m\/(.+)$/))) html = sample(decodeURIComponent(m[1]));
    else if (h === "#/mercados") html = window.VMSchool ? window.VMSchool.page(L) : home();
    else if (h === "#/articulos") html = articles();
    else if ((m = h.match(/^#\/a\/(.+)$/))) html = article(decodeURIComponent(m[1]));
    else if ((m = h.match(/^#\/s\/(\w+)$/))) html = m[1] === "subs" ? subs() : m[1] === "free" ? freePage() : edBar() + section(m[1]) + promo();
    else if ((m = h.match(/^#\/l\/(\w+)$/))) html = legal(m[1]);
    else if (h === "#/gracias") html = '<section class="hero"><h1>' + t("thanks") + '</h1><p>' + t("thanksD") + '</p></section>';
    else html = home();
    $("app").innerHTML = html;
    if (window.VMSchool) window.VMSchool.mount(L);
    $("nav").innerHTML = t("nav").map(function (n) { return '<a href="' + n[0] + '">' + n[1] + '</a>'; }).join("");
    $("foot").innerHTML = '<div>' + ["legal", "privacy", "terms", "refunds"].map(function (k) { return '<a href="' + (L === "en" ? "/legal/en/#" : "/legal/#") + k + '">' + t(k) + '</a>'; }).join(" · ") +
      '</div><p><a class="wa" target="_blank" rel="noopener" href="https://wa.me/15054375675">' + t("waT") + '</a></p><p><a href="https://www.instagram.com/valmont.investments/" target="_blank" rel="noopener">Instagram @valmont.investments</a> · <a href="https://www.tiktok.com/@elmetodovalmont" target="_blank" rel="noopener">TikTok @elmetodovalmont</a></p><p>' + t("disc") + '</p><p>Community16 LLC · 500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA · info@valmontco.com · +1 505 437 5675</p><p>© ' + new Date().getFullYear() + ' Valmont &amp; Co. · Community16 LLC</p>';
    document.documentElement.lang = L;
    (function pageMeta() {  // pestaña y descripción en el idioma del visitante y con el nombre de lo que está viendo
      var home = L === "en" ? "Valmont & Co. — Stock market & investing academy" : "Valmont & Co. — Academia de bolsa e inversión";
      var desc = L === "en" ? "Digital books, illustrated guides and video courses on the stock market, in English and Spanish. Free excerpts before you buy, secure payment with Stripe and instant download."
        : "Libros digitales, guías ilustradas y cursos en vídeo sobre bolsa e inversión, en español e inglés. Fragmentos gratis antes de comprar, pago seguro con Stripe y descarga inmediata.";
      var h1 = h === "#/" ? null : (document.querySelector("#app h1") || document.querySelector("#app h2"));
      var name = h1 ? String(h1.textContent || "").replace(/\s+/g, " ").trim() : "";
      if (name.length > 70) name = name.replace(/\s*\([^()]*\)$/, "");
      document.title = name ? name.slice(0, 90) + " · Valmont & Co." : home;
      var md = document.querySelector('meta[name="description"]'); if (md) md.setAttribute("content", desc);
      var ot = document.querySelector('meta[property="og:title"]'); if (ot) ot.setAttribute("content", document.title);
      var od = document.querySelector('meta[property="og:description"]'); if (od) od.setAttribute("content", desc);
    })();
    [].forEach.call(document.querySelectorAll(".lang button"), function (b) { b.className = b.getAttribute("data-l") === L ? "on" : ""; });
    window.scrollTo(0, 0);
  }
  (function brandLook() {  // sello V&C en la cabecera y como icono de la pestaña
    try {
      var mk = document.querySelector(".brand .mark");
      if (mk && !mk.querySelector("img")) { mk.className = "mark mark-seal"; mk.innerHTML = '<img src="assets/brand/vc-seal-96.png" alt="V&amp;C">'; }
      var ic = document.createElement("link"); ic.rel = "icon"; ic.type = "image/png"; ic.href = "assets/brand/vc-seal-96.png";
      document.head.appendChild(ic);
      var ap = document.createElement("link"); ap.rel = "apple-touch-icon"; ap.href = "assets/apple-touch-icon.png";
      document.head.appendChild(ap);
    } catch (x) {}
  })();
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-l]");
    if (b) { L = b.getAttribute("data-l"); ED = "auto"; try { localStorage.setItem("vl_lang", L); } catch (x) {} render(); return; }
    var d = e.target.closest("[data-ed]");
    if (d) { ED = d.getAttribute("data-ed"); render(); }
  });
  window.addEventListener("hashchange", render);
  var muP = fetch("data/muestras.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (m) { MU = m || {}; }).catch(function () {});
  var artP = fetch("data/articulos.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (a) { ART = (a && a.articulos) || []; }).catch(function () {});
  var destP = fetch("data/destacado.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (d) { DEST = d || {}; }).catch(function () {});
  fetch("data/catalog.json", { cache: "no-cache" }).then(function (r) { return r.json(); })
    .then(function (c) { CAT = c; return Promise.all([muP, artP, destP]); }).then(render).catch(function () { render(); });
})();

/* Valmont & Co. — Escuela de Mercados (todo se calcula en el navegador, sin servicios externos). */
(function () {
  "use strict";
  var EX = [ // bolsa, ciudad, zona horaria, apertura, cierre, pausa de mediodía [inicio, fin]
    ["NYSE · Nasdaq", "Nueva York", "New York", "America/New_York", "09:30", "16:00"],
    ["TSX", "Toronto", "Toronto", "America/Toronto", "09:30", "16:00"],
    ["B3", "São Paulo", "São Paulo", "America/Sao_Paulo", "10:00", "17:00"],
    ["LSE", "Londres", "London", "Europe/London", "08:00", "16:30"],
    ["Euronext", "París", "Paris", "Europe/Paris", "09:00", "17:30"],
    ["Xetra", "Fráncfort", "Frankfurt", "Europe/Berlin", "09:00", "17:30"],
    ["BME", "Madrid", "Madrid", "Europe/Madrid", "09:00", "17:30"],
    ["SIX", "Zúrich", "Zurich", "Europe/Zurich", "09:00", "17:30"],
    ["NSE", "Bombay", "Mumbai", "Asia/Kolkata", "09:15", "15:30"],
    ["SSE", "Shanghái", "Shanghai", "Asia/Shanghai", "09:30", "15:00", ["11:30", "13:00"]],
    ["HKEX", "Hong Kong", "Hong Kong", "Asia/Hong_Kong", "09:30", "16:00", ["12:00", "13:00"]],
    ["TSE", "Tokio", "Tokyo", "Asia/Tokyo", "09:00", "15:30", ["11:30", "12:30"]],
    ["ASX", "Sídney", "Sydney", "Australia/Sydney", "10:00", "16:00"]
  ];
  function mins(s) { var a = s.split(":"); return +a[0] * 60 + +a[1]; }
  function local(tz) {
    var f = new Intl.DateTimeFormat("en-GB", { timeZone: tz, weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false });
    var parts = {}; f.formatToParts(new Date()).forEach(function (x) { parts[x.type] = x.value; });
    return { wd: parts.weekday, m: (+parts.hour % 24) * 60 + +parts.minute, txt: parts.hour + ":" + parts.minute };
  }
  function state(e) {
    var n = local(e[3]), o = mins(e[4]), c = mins(e[5]);
    if (n.wd === "Sat" || n.wd === "Sun") return [n, "closed"];
    if (e[6] && n.m >= mins(e[6][0]) && n.m < mins(e[6][1])) return [n, "lunch"];
    if (n.m >= o && n.m < c) return [n, "open"];
    if (n.m < o && o - n.m <= 60) return [n, "soon"];
    return [n, "closed"];
  }
  var LBL = { es: { open: "Abierta", closed: "Cerrada", lunch: "Pausa de mediodía", soon: "Abre pronto" },
              en: { open: "Open", closed: "Closed", lunch: "Lunch break", soon: "Opening soon" } };

  var TX = {
    es: {
      kicker: "Valmont & Co. · Escuela de Mercados",
      h1: "El mercado de valores, explicado con método",
      sub: "Inspirada en los programas de finanzas de las escuelas de negocio más prestigiosas: fundamentos sólidos, los principios de los grandes inversores y herramientas para practicar. Gratis y en tu idioma.",
      clockT: "Las bolsas del mundo, ahora mismo", clockD: "Horario local de cada mercado en sesión ordinaria. No incluye días festivos.",
      pathT: "Tu ruta de aprendizaje", pathD: "Cuatro niveles, del primer concepto a la práctica diaria. Empieza gratis en cada uno.",
      levels: [
        ["Nivel 1", "Fundamentos", "Qué es invertir, cómo funciona la bolsa, acciones, bonos, fondos y ETF.", "#/m/el-abc-de-la-bolsa", "Leer gratis el capítulo 1"],
        ["Nivel 2", "Análisis", "Ratios, estados financieros, valor intrínseco y cómo analizar cada sector.", "#/m/beyond-the-abcs-advanced-strategies-to-multiply-your-capital-spanish-version", "Leer gratis el prólogo"],
        ["Nivel 3", "Estrategia", "Trading con método, inmuebles desde la bolsa y protección frente a la inflación.", "#/m/complete-trading-guide-spanish-version", "Leer gratis la guía de trading"],
        ["Nivel 4", "Práctica diaria", "Señales y valoraciones cada día para aplicar lo aprendido con datos reales.", "#/s/subs", "Ver las plataformas"]
      ],
      mastersT: "Los principios de los grandes inversores", mastersD: "Lo que enseñan las aulas de finanzas más exigentes, resumido en una idea por maestro.",
      masters: [
        ["Benjamin Graham", "Margen de seguridad", "Compra solo cuando el precio esté claramente por debajo de lo que vale el negocio. El margen te protege de tus propios errores."],
        ["Warren Buffett", "Valor intrínseco", "Piensa como dueño de la empresa, no como especulador: negocios excelentes, a buen precio y durante muchos años."],
        ["Charlie Munger", "Paciencia y sencillez", "Pocas decisiones, muy bien pensadas. Evitar los grandes errores vale más que buscar genialidades."],
        ["Peter Lynch", "Invierte en lo que entiendes", "Las mejores ideas suelen estar a tu alrededor: empresas cuyos productos conoces y cuyo negocio sabes explicar."],
        ["John Bogle", "Costes bajos", "Cada comisión resta rentabilidad compuesta. Los fondos indexados baratos ganan a la mayoría a largo plazo."],
        ["Ray Dalio", "Diversificación real", "Combina activos que se comporten distinto en cada entorno económico para que ninguna sorpresa te hunda."]
      ],
      calcT: "Calculadora de interés compuesto", calcD: "La fuerza que más riqueza crea a largo plazo. Prueba con tus propias cifras.",
      cIni: "Capital inicial", cMon: "Aportación mensual", cRate: "Rentabilidad anual estimada (%)", cYears: "Años",
      cRes: "Capital final estimado", cPut: "Total aportado", cGain: "Intereses generados",
      cNote: "Simulación educativa con rentabilidad constante. Los mercados reales suben y bajan; las rentabilidades pasadas no garantizan las futuras.",
      idxT: "Los índices que mueven el mundo", idxD: "Un índice resume en un solo número cómo va un grupo de empresas. Estos son los que siguen los profesionales.",
      idx: [
        ["S&P 500", "EE. UU.", "Las 500 mayores empresas estadounidenses. El termómetro principal de la bolsa mundial."],
        ["Nasdaq 100", "EE. UU.", "Las 100 mayores empresas no financieras del Nasdaq, con gran peso tecnológico."],
        ["Dow Jones", "EE. UU.", "30 grandes empresas históricas de Estados Unidos. El índice más antiguo que se sigue hoy."],
        ["Euro Stoxx 50", "Zona euro", "Las 50 mayores empresas de la zona euro."],
        ["IBEX 35", "España", "Las 35 empresas más negociadas de la bolsa española."],
        ["FTSE 100", "Reino Unido", "Las 100 mayores empresas de la Bolsa de Londres."],
        ["DAX 40", "Alemania", "Las 40 mayores empresas alemanas de la bolsa de Fráncfort."],
        ["Nikkei 225", "Japón", "225 grandes empresas de la Bolsa de Tokio."]
      ],
      stepsT: "Cómo empezar a invertir en 5 pasos", steps: [
        ["Ordena tus finanzas", "Fondo de emergencia de 3 a 6 meses de gastos y sin deudas caras antes de invertir."],
        ["Define tu objetivo", "Para qué inviertes, en cuánto tiempo y cuánto riesgo puedes soportar sin perder el sueño."],
        ["Aprende lo esencial", "Conceptos, tipos de activos y cómo leer una empresa. Empieza por la biblioteca gratuita."],
        ["Elige un bróker regulado", "Comprueba la regulación, las comisiones y la protección del inversor de tu país."],
        ["Empieza poco a poco y con constancia", "Aportaciones periódicas, diversificación y revisión de la cartera, sin dejarte llevar por las emociones."]
      ],
      gloT: "Glosario esencial", glo: [
        ["Acción", "Una parte de la propiedad de una empresa."], ["Bono", "Un préstamo a una empresa o a un Estado a cambio de intereses."],
        ["ETF", "Un fondo que cotiza en bolsa y replica un índice o una cesta de activos."], ["Dividendo", "La parte del beneficio que la empresa reparte a sus accionistas."],
        ["PER", "Precio de la acción dividido entre su beneficio por acción."], ["Valor intrínseco", "Lo que vale realmente un negocio según sus fundamentos."],
        ["Volatilidad", "Cuánto sube y baja el precio de un activo."], ["Liquidez", "Facilidad para comprar o vender sin mover el precio."],
        ["Mercado alcista", "Periodo en el que los precios suben de forma sostenida."], ["Mercado bajista", "Periodo en el que los precios caen de forma sostenida."],
        ["Diversificación", "Repartir el dinero entre activos distintos para reducir el riesgo."], ["Interés compuesto", "Ganar rentabilidad también sobre la rentabilidad ya obtenida."]
      ],
      ctaT: "Da el siguiente paso", ctaD: "Lee gratis los primeros capítulos y, cuando quieras profundizar, sigue con los libros, guías y cursos completos.",
      ctaA: "Ir a la biblioteca gratuita", ctaB: "Ver los cursos", disc: "Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida."
    },
    en: {
      kicker: "Valmont & Co. · Markets School",
      h1: "The stock market, explained with a method",
      sub: "Inspired by the finance programmes of the most prestigious business schools: solid foundations, the principles of the great investors and tools to practise. Free and in your language.",
      clockT: "The world's stock exchanges, right now", clockD: "Local regular-session hours for each market. Public holidays are not included.",
      pathT: "Your learning path", pathD: "Four levels, from the first concept to daily practice. Start free at every level.",
      levels: [
        ["Level 1", "Foundations", "What investing is, how the market works, stocks, bonds, funds and ETFs.", "#/m/the-abcs-of-the-digital-stock-market-english-version", "Read chapter 1 free"],
        ["Level 2", "Analysis", "Ratios, financial statements, intrinsic value and how to analyse every sector.", "#/m/beyond-the-abcs-advanced-strategies-to-multiply-your-capital-english-version", "Read the prologue free"],
        ["Level 3", "Strategy", "Trading with a method, real estate through the market and protection against inflation.", "#/m/complete-trading-guide-english-version-digital", "Read the trading guide free"],
        ["Level 4", "Daily practice", "Signals and valuations every day to apply what you learn with real data.", "#/s/subs", "See the platforms"]
      ],
      mastersT: "The principles of the great investors", mastersD: "What the most demanding finance classrooms teach, summed up in one idea per master.",
      masters: [
        ["Benjamin Graham", "Margin of safety", "Only buy when the price is clearly below what the business is worth. The margin protects you from your own mistakes."],
        ["Warren Buffett", "Intrinsic value", "Think like an owner, not a speculator: excellent businesses, at a fair price, for many years."],
        ["Charlie Munger", "Patience and simplicity", "Few decisions, very well thought through. Avoiding big mistakes is worth more than chasing brilliance."],
        ["Peter Lynch", "Invest in what you understand", "The best ideas are often around you: companies whose products you know and whose business you can explain."],
        ["John Bogle", "Low costs", "Every fee eats into compound returns. Cheap index funds beat most investors over the long run."],
        ["Ray Dalio", "True diversification", "Combine assets that behave differently in each economic environment so no surprise can sink you."]
      ],
      calcT: "Compound interest calculator", calcD: "The force that creates the most wealth over time. Try it with your own numbers.",
      cIni: "Initial capital", cMon: "Monthly contribution", cRate: "Estimated annual return (%)", cYears: "Years",
      cRes: "Estimated final capital", cPut: "Total contributed", cGain: "Interest earned",
      cNote: "Educational simulation with a constant return. Real markets rise and fall; past returns do not guarantee future results.",
      idxT: "The indices that move the world", idxD: "An index sums up how a group of companies is doing in a single number. These are the ones professionals follow.",
      idx: [
        ["S&P 500", "USA", "The 500 largest US companies. The main thermometer of the global stock market."],
        ["Nasdaq 100", "USA", "The 100 largest non-financial Nasdaq companies, heavily weighted to technology."],
        ["Dow Jones", "USA", "30 major, long-established US companies. The oldest index still followed today."],
        ["Euro Stoxx 50", "Eurozone", "The 50 largest companies in the eurozone."],
        ["IBEX 35", "Spain", "The 35 most traded companies on the Spanish stock exchange."],
        ["FTSE 100", "United Kingdom", "The 100 largest companies on the London Stock Exchange."],
        ["DAX 40", "Germany", "The 40 largest German companies on the Frankfurt exchange."],
        ["Nikkei 225", "Japan", "225 major companies on the Tokyo Stock Exchange."]
      ],
      stepsT: "How to start investing in 5 steps", steps: [
        ["Sort out your finances", "An emergency fund of 3 to 6 months of expenses and no expensive debt before you invest."],
        ["Define your goal", "Why you invest, over what time frame and how much risk you can take without losing sleep."],
        ["Learn the essentials", "Concepts, asset types and how to read a company. Start with the free library."],
        ["Choose a regulated broker", "Check regulation, fees and investor protection in your country."],
        ["Start small and stay consistent", "Regular contributions, diversification and portfolio reviews, without letting emotions drive you."]
      ],
      gloT: "Essential glossary", glo: [
        ["Stock", "A piece of ownership in a company."], ["Bond", "A loan to a company or government in exchange for interest."],
        ["ETF", "A fund traded on the stock market that tracks an index or basket of assets."], ["Dividend", "The share of profits a company pays to its shareholders."],
        ["P/E ratio", "Share price divided by earnings per share."], ["Intrinsic value", "What a business is really worth based on its fundamentals."],
        ["Volatility", "How much an asset's price moves up and down."], ["Liquidity", "How easily you can buy or sell without moving the price."],
        ["Bull market", "A period of sustained rising prices."], ["Bear market", "A period of sustained falling prices."],
        ["Diversification", "Spreading money across different assets to reduce risk."], ["Compound interest", "Earning returns on your previous returns too."]
      ],
      ctaT: "Take the next step", ctaD: "Read the first chapters for free and, when you want to go deeper, continue with the complete books, guides and courses.",
      ctaA: "Go to the free library", ctaB: "See the courses", disc: "Educational content. Not personalised financial advice. Investing involves risk of loss."
    }
  };
  function e(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function page(L) {
    var x = TX[L] || TX.es;
    return '<section class="sch-hero"><img src="assets/brand/vc-seal.png" alt="Valmont &amp; Co." class="lib-seal"><span class="tag">' + e(x.kicker) + '</span><h1>' + e(x.h1) + '</h1><p>' + e(x.sub) + '</p></section>' +
      '<section class="sec"><div class="sec-h"><h2>' + e(x.clockT) + '</h2><p>' + e(x.clockD) + '</p></div><div class="clock-grid" id="vm-clock"></div></section>' +
      '<section class="sec"><div class="sec-h"><h2>' + e(x.pathT) + '</h2><p>' + e(x.pathD) + '</p></div><div class="path">' +
      x.levels.map(function (l, i) { return '<a class="lvl" href="' + l[3] + '"><span class="lvl-n">' + (i + 1) + '</span><span class="tag">' + e(l[0]) + '</span><h3>' + e(l[1]) + '</h3><p>' + e(l[2]) + '</p><span class="lvl-go">' + e(l[4]) + ' →</span></a>'; }).join("") + '</div></section>' +
      '<section class="sec"><div class="sec-h"><h2>' + e(x.mastersT) + '</h2><p>' + e(x.mastersD) + '</p></div><div class="masters">' +
      x.masters.map(function (m) { return '<div class="mst"><span class="mst-i">' + e(m[0].split(" ").map(function (w) { return w[0]; }).join("")) + '</span><div><h3>' + e(m[0]) + '</h3><span class="tag">' + e(m[1]) + '</span><p>' + e(m[2]) + '</p></div></div>'; }).join("") + '</div></section>' +
      '<section class="sec calc-wrap"><div class="sec-h"><h2>' + e(x.calcT) + '</h2><p>' + e(x.calcD) + '</p></div><div class="calc"><form id="vm-calc">' +
      '<label>' + e(x.cIni) + '<input type="number" min="0" step="100" name="a" value="1000"></label>' +
      '<label>' + e(x.cMon) + '<input type="number" min="0" step="10" name="b" value="100"></label>' +
      '<label>' + e(x.cRate) + '<input type="number" min="0" max="30" step="0.5" name="r" value="7"></label>' +
      '<label>' + e(x.cYears) + '<input type="number" min="1" max="60" step="1" name="y" value="20"></label></form>' +
      '<div class="calc-out"><div><span>' + e(x.cRes) + '</span><strong id="vm-c1"></strong></div><div><span>' + e(x.cPut) + '</span><b id="vm-c2"></b></div><div><span>' + e(x.cGain) + '</span><b id="vm-c3"></b></div><canvas id="vm-chart" height="160"></canvas></div></div><p class="muted small">' + e(x.cNote) + '</p></section>' +
      '<section class="sec"><div class="sec-h"><h2>' + e(x.idxT) + '</h2><p>' + e(x.idxD) + '</p></div><div class="idx">' +
      x.idx.map(function (i) { return '<div class="ix"><h3>' + e(i[0]) + '</h3><span class="tag">' + e(i[1]) + '</span><p>' + e(i[2]) + '</p></div>'; }).join("") + '</div></section>' +
      '<section class="sec two"><div><h2 class="h2s">' + e(x.stepsT) + '</h2><ol class="steps">' + x.steps.map(function (s) { return '<li><b>' + e(s[0]) + '</b><span>' + e(s[1]) + '</span></li>'; }).join("") + '</ol></div>' +
      '<div><h2 class="h2s">' + e(x.gloT) + '</h2><dl class="glo">' + x.glo.map(function (g) { return '<dt>' + e(g[0]) + '</dt><dd>' + e(g[1]) + '</dd>'; }).join("") + '</dl></div></section>' +
      '<section class="r-end sch-cta"><img src="assets/brand/vc-seal-96.png" alt="V&amp;C"><h2>' + e(x.ctaT) + '</h2><p>' + e(x.ctaD) + '</p><a class="btn" href="#/s/free">' + e(x.ctaA) + '</a> <a class="btn ghost" href="#/s/course">' + e(x.ctaB) + '</a></section>' +
      '<p class="muted small" style="text-align:center">' + e(x.disc) + '</p>';
  }

  var timer = null;
  function drawClock(L, full) {
    var box = document.getElementById(full ? "vm-clock" : "mini-clock");
    if (!box) return false;
    var lb = LBL[L] || LBL.es, list = full ? EX : EX.filter(function (x) { return /NYSE|LSE|BME|Xetra|TSE|HKEX/.test(x[0]); });
    box.innerHTML = list.map(function (x) {
      var s = state(x);
      return '<div class="ex ' + s[1] + '"><div><b>' + e(L === "es" ? x[1] : x[2]) + '</b><small>' + e(x[0]) + '</small></div><div class="ex-r"><span class="t">' + s[0].txt + '</span><span class="st"><i></i>' + lb[s[1]] + '</span>' +
        (full ? '<small>' + x[4] + '–' + x[5] + '</small>' : '') + '</div></div>';
    }).join("");
    return true;
  }
  function calc() {
    var f = document.getElementById("vm-calc"); if (!f) return;
    function run() {
      var a = +f.a.value || 0, b = +f.b.value || 0, r = (+f.r.value || 0) / 100, y = Math.min(60, Math.max(1, +f.y.value || 1));
      var m = Math.pow(1 + r, 1 / 12) - 1, v = a, put = a, pts = [a], putPts = [a];
      for (var i = 1; i <= y * 12; i++) { v = v * (1 + m) + b; put += b; if (i % 12 === 0) { pts.push(v); putPts.push(put); } }
      var fmt = new Intl.NumberFormat(document.documentElement.lang === "en" ? "en-US" : "es-ES", { maximumFractionDigits: 0 });
      document.getElementById("vm-c1").textContent = fmt.format(v);
      document.getElementById("vm-c2").textContent = fmt.format(put);
      document.getElementById("vm-c3").textContent = fmt.format(v - put);
      var c = document.getElementById("vm-chart"), w = c.clientWidth || 400, h = 160, dpr = window.devicePixelRatio || 1;
      c.width = w * dpr; c.height = h * dpr; var g = c.getContext("2d"); g.scale(dpr, dpr); g.clearRect(0, 0, w, h);
      var mx = Math.max.apply(null, pts) || 1;
      function line(arr, col, fill) {
        g.beginPath(); arr.forEach(function (p, i) { var X = 6 + i * (w - 12) / (arr.length - 1), Y = h - 8 - p / mx * (h - 20); i ? g.lineTo(X, Y) : g.moveTo(X, Y); });
        if (fill) { g.lineTo(w - 6, h - 8); g.lineTo(6, h - 8); g.closePath(); g.fillStyle = fill; g.fill(); } else { g.strokeStyle = col; g.lineWidth = 2; g.stroke(); }
      }
      line(pts, null, "rgba(201,164,92,.18)"); line(pts, "#e6c98a"); line(putPts, "#6f7f9e");
    }
    f.addEventListener("input", run); run();
  }
  function mount(L) {
    if (timer) { clearInterval(timer); timer = null; }
    var full = drawClock(L, true), mini = drawClock(L, false);
    if (full || mini) timer = setInterval(function () { drawClock(L, true); drawClock(L, false); }, 30000);
    calc();
  }
  window.VMSchool = { page: page, mount: mount };
})();

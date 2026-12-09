/* Valmont & Co. — «Empieza aquí»: camino por nivel en la portada (mejora nº 3 de competencia).
   Se coloca solo debajo de la franja de confianza (.why) y respeta el idioma elegido (ES/EN).
   No toca precios ni pagos: solo enlaza a las fichas y a las muestras gratis que ya existen. */
(function () {
  var TX = {
    es: {
      t: "Empieza aquí", d: "Elige tu nivel y te decimos por dónde empezar. Antes de pagar, lee gratis un fragmento de cada libro.",
      lv: [
        ["🌱", "Empiezo de cero", "No sé qué es una acción ni cómo se compra.", "el-abc-de-la-bolsa", "Empieza por «El ABC del mercado de valores»"],
        ["📈", "Ya invierto algo", "Tengo nociones y quiero hacer crecer mi capital.", "beyond-the-abcs-advanced-strategies-to-multiply-your-capital-spanish-version", "Sigue con «Más allá del ABC»"],
        ["⚡", "Quiero hacer trading", "Busco un método claro de entradas, salidas y riesgo.", "complete-trading-guide-spanish-version", "Ve a «La Ventaja Valmont»"]
      ],
      free: "Mira antes de pagar: introducciones y fragmentos gratis →",
      disc: "Contenido educativo. No es asesoramiento financiero personalizado. Invertir conlleva riesgo de pérdida."
    },
    en: {
      t: "Start here", d: "Pick your level and we'll show you where to begin. Before paying, read a free excerpt of every book.",
      lv: [
        ["🌱", "Complete beginner", "I don't know what a stock is or how to buy one.", "the-abcs-of-the-digital-stock-market-english-version", "Start with «The ABCs of the Stock Market»"],
        ["📈", "I already invest", "I know the basics and want to grow my capital.", "beyond-the-abcs-advanced-strategies-to-multiply-your-capital-english-version", "Continue with «Beyond the ABCs»"],
        ["⚡", "I want to trade", "I want a clear method for entries, exits and risk.", "complete-trading-guide-english-version-digital", "Go to «The Valmont Vantage»"]
      ],
      free: "Look before you pay: free intros and excerpts →",
      disc: "Educational content. Not personalised financial advice. Investing involves risk of loss."
    }
  };
  var CSS = ".start-here{padding:34px 4vw 10px;text-align:center}.start-here h2{margin:0 0 6px}.start-here>p{margin:0 auto 18px;max-width:760px;opacity:.85}" +
    ".sh-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;width:100%}" +
    ".sh-card{display:block;text-align:left;padding:20px;border:1px solid rgba(201,164,92,.35);border-radius:14px;background:rgba(201,164,92,.06);color:inherit;text-decoration:none;transition:transform .15s,border-color .15s}" +
    ".sh-card:hover{transform:translateY(-2px);border-color:#e2c27d}.sh-card .ic{font-size:26px}.sh-card h3{margin:8px 0 4px}.sh-card p{margin:0 0 10px;opacity:.8}.sh-card b{color:#e2c27d}" +
    ".sh-free{display:inline-block;margin:18px 0 6px;color:#e2c27d;font-weight:600}.sh-disc{margin:6px auto 0;font-size:.85em;opacity:.75}";
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function build() {
    var L = (document.documentElement.lang || "es").slice(0, 2) === "en" ? "en" : "es", x = TX[L];
    var s = document.createElement("section");
    s.className = "start-here"; s.setAttribute("data-l", L);
    s.innerHTML = "<h2>" + x.t + "</h2><p>" + x.d + "</p><div class=\"sh-grid\">" + x.lv.map(function (v) {
      return "<a class=\"sh-card\" href=\"#/p/" + esc(v[3]) + "\"><span class=\"ic\">" + v[0] + "</span><h3>" + esc(v[1]) + "</h3><p>" + esc(v[2]) + "</p><b>" + esc(v[4]) + " →</b></a>";
    }).join("") + "</div><a class=\"sh-free\" href=\"#/s/free\">" + x.free + "</a><p class=\"sh-disc\">" + x.disc + "</p>";
    return s;
  }
  function place() {
    var app = document.getElementById("app"); if (!app) return;
    var why = app.querySelector(".why"), cur = app.querySelector(".start-here");
    var L = (document.documentElement.lang || "es").slice(0, 2) === "en" ? "en" : "es";
    if (!why) return;
    if (cur && cur.getAttribute("data-l") === L) return;
    if (cur) cur.remove();
    why.parentNode.insertBefore(build(), why.nextSibling);
  }
  function init() {
    var st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
    var app = document.getElementById("app");
    if (app && window.MutationObserver) new MutationObserver(place).observe(app, { childList: true });
    if (window.MutationObserver) new MutationObserver(place).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
    place();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();

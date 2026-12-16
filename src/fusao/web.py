"""Página do ARA 978: anel de tokamak com plasma laranja circulando.

Objeto único: o vaso toroidal de aço escovado com bobinas de cobre
ao redor, o plasma como um anel luminoso que gira dentro do tubo e,
à direita, a console de chapa rebitada com medidores verticais.
Sem CDN, sem fonte externa, sem gradiente roxo.
"""

PAGINA_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 978 — Fusão Nuclear · tokamak de brinquedo</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; background:#0d1117; color:#e8eef4;
         font-family: Georgia, "Times New Roman", serif; }
  header { padding:18px 28px 4px; display:flex; align-items:baseline; gap:16px;
           flex-wrap:wrap; }
  h1 { margin:0; font-size:30px; letter-spacing:.04em; color:#f4c27a;
       font-variant: small-caps; }
  .slogan { font-style:italic; color:#9fb2c3; }
  .aviso { margin:10px 28px 0; border:1px dashed #ff8c3b; color:#ffd9a0;
           padding:9px 14px; font-family:ui-monospace, Menlo, monospace;
           font-size:13px; background:#1a130b; }
  main { display:flex; gap:26px; padding:20px 28px 30px; flex-wrap:wrap;
         align-items:flex-start; }
  .vaso { flex:0 1 560px; }
  .console { flex:1 1 380px; min-width:320px; }
  .placa { background:#161d27; border:2px solid #33415400; border:2px solid #334154;
           border-radius:10px; padding:16px 18px; margin-bottom:18px;
           box-shadow: inset 0 0 0 2px #0d1117, 0 6px 18px rgba(0,0,0,.45);
           position:relative; }
  .placa::before, .placa::after { content:""; position:absolute; width:9px;
           height:9px; border-radius:50%; background:#5b6b7d;
           box-shadow: inset 0 -2px 3px rgba(0,0,0,.6); top:8px; }
  .placa::before { left:8px; } .placa::after { right:8px; }
  .placa h2 { margin:2px 0 12px; font-size:15px; letter-spacing:.22em;
              text-transform:uppercase; color:#f4c27a; text-align:center;
              font-family:ui-monospace, Menlo, monospace; font-weight:normal; }
  label { display:flex; justify-content:space-between; gap:12px;
          font-family:ui-monospace, Menlo, monospace; font-size:13px;
          margin:10px 0 2px; color:#c7d3df; }
  label output { color:#ffb066; }
  input[type=range] { width:100%; accent-color:#ff8c3b; }
  button { width:100%; margin-top:14px; padding:13px; font-size:16px;
           letter-spacing:.18em; text-transform:uppercase; cursor:pointer;
           background:#8a3c0e; color:#ffe7c4; border:2px solid #ff8c3b;
           border-radius:8px; font-family:ui-monospace, Menlo, monospace; }
  button:hover { background:#a84a12; }
  .medidores { display:flex; gap:14px; justify-content:space-between; }
  .medidor { flex:1; text-align:center; font-family:ui-monospace, Menlo, monospace; }
  .tubo { height:150px; width:34px; margin:0 auto; border:2px solid #5b6b7d;
          border-radius:17px; background:#0d1117; position:relative;
          overflow:hidden; }
  .nivel { position:absolute; bottom:0; left:0; right:0; height:0%;
           background:#ff8c3b; transition:height .6s ease; }
  .nivel.verde { background:#7fd4a8; } .nivel.azul { background:#6db3d8; }
  .medidor .valor { font-size:17px; color:#ffd9a0; margin-top:7px; }
  .medidor .rotulo { font-size:11px; color:#9fb2c3; letter-spacing:.08em;
                     text-transform:uppercase; }
  #veredito { font-size:17px; line-height:1.5; }
  #veredito b { color:#f4c27a; }
  table { width:100%; border-collapse:collapse;
          font-family:ui-monospace, Menlo, monospace; font-size:13px; }
  td { padding:4px 2px; border-bottom:1px dotted #334154; }
  td:last-child { text-align:right; color:#ffd9a0; }
  footer { padding:0 28px 22px; color:#71859a; font-size:13px; font-style:italic; }
  .plasma { animation: girar 7s linear infinite; transform-origin: 280px 280px; }
  .plasma2 { animation: girar 11s linear infinite reverse;
             transform-origin: 280px 280px; }
  @keyframes girar { to { transform: rotate(360deg); } }
  .pulso { animation: pulsar 2.6s ease-in-out infinite; }
  @keyframes pulsar { 0%,100% { opacity:.75; } 50% { opacity:1; } }
</style>
</head>
<body>
<header>
  <h1>ARA 978 — Fusão Nuclear</h1>
  <span class="slogan">a energia das estrelas, dominada em laboratório — de brinquedo</span>
</header>
<p class="aviso">⚠ SIMULAÇÃO DE BRINQUEDO ROTULADA: tokamak simplificado para
aprender ordens de grandeza. Não é projeto de reator, não prevê desempenho
real e não dimensiona equipamento algum.</p>

<main>
  <section class="vaso" aria-label="Anel do tokamak">
    <svg viewBox="0 0 560 560" width="100%" role="img"
         aria-label="Tokamak visto de cima: anel de aço com bobinas de cobre e plasma laranja circulando">
      <circle cx="280" cy="280" r="262" fill="#131a23" stroke="#334154" stroke-width="3"/>
      <!-- bobinas de campo toroidal (cobre) -->
      <g fill="#b06a2c" stroke="#6e3f14" stroke-width="2">
        <g id="bobina"><rect x="262" y="26" width="36" height="92" rx="9"/></g>
        <use href="#bobina" transform="rotate(30 280 280)"/>
        <use href="#bobina" transform="rotate(60 280 280)"/>
        <use href="#bobina" transform="rotate(90 280 280)"/>
        <use href="#bobina" transform="rotate(120 280 280)"/>
        <use href="#bobina" transform="rotate(150 280 280)"/>
        <use href="#bobina" transform="rotate(180 280 280)"/>
        <use href="#bobina" transform="rotate(210 280 280)"/>
        <use href="#bobina" transform="rotate(240 280 280)"/>
        <use href="#bobina" transform="rotate(270 280 280)"/>
        <use href="#bobina" transform="rotate(300 280 280)"/>
        <use href="#bobina" transform="rotate(330 280 280)"/>
      </g>
      <!-- vaso toroidal de aço -->
      <circle cx="280" cy="280" r="196" fill="none" stroke="#46586c" stroke-width="76"/>
      <circle cx="280" cy="280" r="196" fill="none" stroke="#5b7189" stroke-width="76"
              stroke-dasharray="3 26" opacity=".55"/>
      <circle cx="280" cy="280" r="234" fill="none" stroke="#2a3646" stroke-width="4"/>
      <circle cx="280" cy="280" r="158" fill="none" stroke="#2a3646" stroke-width="4"/>
      <!-- plasma circulando -->
      <g class="pulso">
        <circle class="plasma" cx="280" cy="280" r="196" fill="none"
                stroke="#ff8c3b" stroke-width="34" stroke-linecap="round"
                stroke-dasharray="120 70 46 90" opacity=".92"/>
        <circle class="plasma2" cx="280" cy="280" r="196" fill="none"
                stroke="#ffd9a0" stroke-width="12" stroke-linecap="round"
                stroke-dasharray="34 150 18 220" opacity=".95"/>
      </g>
      <!-- coluna central -->
      <circle cx="280" cy="280" r="104" fill="#161d27" stroke="#334154" stroke-width="3"/>
      <circle cx="280" cy="280" r="62" fill="#0d1117" stroke="#b06a2c" stroke-width="6"/>
      <text x="280" y="272" text-anchor="middle" fill="#f4c27a"
            font-family="monospace" font-size="15">SOLENOIDE</text>
      <text x="280" y="294" text-anchor="middle" fill="#9fb2c3"
            font-family="monospace" font-size="12">central</text>
      <text x="280" y="542" text-anchor="middle" fill="#71859a"
            font-family="monospace" font-size="12">vaso toroidal · 12 bobinas de cobre · plasma D-T de brinquedo</text>
    </svg>
  </section>

  <section class="console">
    <div class="placa">
      <h2>Console do pulso</h2>
      <label>Temperatura <output id="o-temp">12 keV</output></label>
      <input type="range" id="temp" min="1" max="30" step="0.5" value="12">
      <label>Densidade <output id="o-dens">1,1 ×10²⁰ m⁻³</output></label>
      <input type="range" id="dens" min="0.1" max="3" step="0.1" value="1.1">
      <label>Confinamento τ <output id="o-tau">2,5 s</output></label>
      <input type="range" id="tau" min="0.1" max="8" step="0.1" value="2.5">
      <label>Volume do plasma <output id="o-vol">120 m³</output></label>
      <input type="range" id="vol" min="10" max="800" step="10" value="120">
      <label>Potência auxiliar <output id="o-aux">40 MW</output></label>
      <input type="range" id="aux" min="0" max="150" step="5" value="40">
      <button id="disparar" type="button">Disparar pulso</button>
    </div>

    <div class="placa">
      <h2>Medidores</h2>
      <div class="medidores">
        <div class="medidor"><div class="tubo"><div class="nivel" id="n-q"></div></div>
          <div class="valor" id="v-q">—</div><div class="rotulo">Q estimado</div></div>
        <div class="medidor"><div class="tubo"><div class="nivel verde" id="n-lawson"></div></div>
          <div class="valor" id="v-lawson">—</div><div class="rotulo">n·T·τ / Lawson</div></div>
        <div class="medidor"><div class="tubo"><div class="nivel azul" id="n-fusao"></div></div>
          <div class="valor" id="v-fusao">—</div><div class="rotulo">P fusão (MW)</div></div>
      </div>
    </div>

    <div class="placa">
      <h2>Balanço do pulso</h2>
      <p id="veredito">Ajuste as alavancas e dispare o pulso.</p>
      <table id="balanco"></table>
    </div>
  </section>
</main>
<footer>ARA 978 · família 9xx Inteligência &amp; Pesquisa · roda só em
127.0.0.1:9780, sem rede, sem telemetria. Reatividade, Lawson e perdas são
aproximações rotuladas — veja o README para as fórmulas do brinquedo.</footer>

<script>
const $ = id => document.getElementById(id);
const fmt = (v, c=2) => v === null || v === undefined ? "—" :
  v.toLocaleString("pt-BR", {minimumFractionDigits:c, maximumFractionDigits:c});
function rotulos() {
  $("o-temp").textContent = fmt(+$("temp").value,1) + " keV";
  $("o-dens").textContent = fmt(+$("dens").value,1) + " ×10²⁰ m⁻³";
  $("o-tau").textContent  = fmt(+$("tau").value,1) + " s";
  $("o-vol").textContent  = $("vol").value + " m³";
  $("o-aux").textContent  = $("aux").value + " MW";
}
["temp","dens","tau","vol","aux"].forEach(id => $(id).addEventListener("input", rotulos));
async function disparar() {
  const corpo = {
    temperatura_kev: +$("temp").value,
    densidade_1e20_m3: +$("dens").value,
    tau_s: +$("tau").value,
    volume_m3: +$("vol").value,
    potencia_auxiliar_mw: +$("aux").value
  };
  const resp = await fetch("/api/simular", {method:"POST",
    headers:{"Content-Type":"application/json"}, body:JSON.stringify(corpo)});
  const r = await resp.json();
  if (!resp.ok) { $("veredito").textContent = "Erro: " + (r.erro || resp.status); return; }
  const p = r.potencias_mw;
  $("v-q").textContent = fmt(r.q_estimado);
  $("n-q").style.height = Math.min(100, (r.q_estimado || 0) / 10 * 100) + "%";
  $("v-lawson").textContent = fmt(r.lawson.razao_para_referencia) + "×";
  $("n-lawson").style.height = Math.min(100, r.lawson.razao_para_referencia / 2 * 100) + "%";
  $("v-fusao").textContent = fmt(p.fusao, 1);
  $("n-fusao").style.height = Math.min(100, p.fusao / 600 * 100) + "%";
  const nomes = {ignicao_de_brinquedo:"Ignição de brinquedo",
                 perto_do_lawson:"Perto do Lawson",
                 abaixo_do_lawson:"Abaixo do Lawson"};
  $("veredito").innerHTML = "<b>" + nomes[r.veredito] + ".</b> " + r.veredito_texto;
  const linhas = [
    ["Temperatura", fmt(r.parametros.temperatura_kev,1) + " keV ≈ " +
                    fmt(r.temperatura_milhoes_k,0) + " milhões de K"],
    ["Produto triplo n·T·τ", fmt(r.lawson.produto_triplo_n_t_tau,1) +
                    " (referência " + r.lawson.referencia_simplificada + ")"],
    ["P fusão total", fmt(p.fusao,1) + " MW"],
    ["P alfa (1/5, aquece)", fmt(p.alfa_aquecimento,1) + " MW"],
    ["P nêutron (sai)", fmt(p.neutron_sai_do_plasma,1) + " MW"],
    ["Perda por confinamento", fmt(p.perda_confinamento,1) + " MW"],
    ["Perda bremsstrahlung", fmt(p.perda_bremsstrahlung,2) + " MW"],
    ["Aquecimento − perdas", fmt(p.balanco_aquecimento_menos_perdas,1) + " MW"],
    ["Energia armazenada", fmt(r.energia_armazenada_mj,1) + " MJ"]
  ];
  $("balanco").innerHTML = linhas.map(
    l => "<tr><td>" + l[0] + "</td><td>" + l[1] + "</td></tr>").join("");
}
$("disparar").addEventListener("click", disparar);
rotulos(); disparar();
</script>
</body>
</html>
"""

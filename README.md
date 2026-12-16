<p align="center">
  <img src="assets/demo.gif" width="820" alt="Anel de tokamak com plasma laranja circulando enquanto os medidores de Q e do produto triplo sobem até a ignição de brinquedo">
</p>

<p align="center">
  <img src="assets/logo.svg" width="96" alt="Anel de tokamak com bobinas de cobre e plasma laranja, com o número 978 no solenoide central">
</p>

<h1 align="center">ARA 978 — Fusão Nuclear</h1>

<p align="center"><em>A energia das estrelas, dominada em laboratório — de brinquedo.</em></p>

<p align="center">
  <img src="assets/print.png" width="820" alt="Tokamak visto de cima ao lado da console com medidores de Q, produto triplo de Lawson e potência de fusão da demo">
</p>

O **Fusão Nuclear** é um **tokamak de brinquedo simulado e rotulado**:
você gira as alavancas de **temperatura**, **densidade**, **tempo de
confinamento (τ)**, **volume do plasma** e **potência auxiliar**, e ele
devolve o **produto triplo de Lawson (n·T·τ)**, a **potência de fusão**,
a fração que aquece o plasma (**alfa, 1/5**), as **perdas**
(confinamento + bremsstrahlung simplificado), o **balanço de potência**,
o **Q estimado** e um veredito: *abaixo do Lawson*, *perto do Lawson*
ou *ignição de brinquedo*. Tudo **100% na sua máquina**, em Python só
com a biblioteca padrão, com o plasma laranja circulando no anel.

> **Ressalva explícita — simulação de brinquedo:** isto **não é projeto
> de reator**, **não prevê desempenho real** de nenhum equipamento e
> **não dimensiona nada**. Plasma uniforme, mistura D-T 50/50, sem
> perfis, sem impurezas, sem instabilidades, sem parede, sem ímãs de
> verdade; reatividade por uma parábola aproximada. O valor dele é
> enxergar **ordens de grandeza** e entender por que o critério de
> Lawson é tão difícil de cumprir no mundo real.

É o agente **978** da família ARA (9xx — Inteligência & Pesquisa).

## A demonstração

`./bin/ara978 demo` dispara um pulso fictício fixo (T = 12 keV,
n = 1,1×10²⁰ m⁻³, τ = 2,5 s, V = 120 m³, P_aux = 40 MW), sempre com
os mesmos valores. Saída real:

```text
ARA 978 — Fusão Nuclear (anel de tokamak)
SIMULAÇÃO DE BRINQUEDO ROTULADA: tokamak simplificado para aprender ordens de grandeza. Não é projeto de reator, não prevê desempenho real e não dimensiona equipamento algum.

parametros: T=12,0 keV (≈139 milhoes de K) n=1,1e20/m3 tau=2,5 s V=120 m3 P_aux=40 MW
produto_triplo_n_t_tau: 33,0 (referencia simplificada 30; razao 1,10x)
reatividade_dt_m3_s: 1.728e-22 [<σv> ≈ 1,2e-24 · T_keV² (parábola de brinquedo)]
potencia_fusao_mw: 176,9
potencia_alfa_mw: 35,4 (fracao 1/5)
potencia_neutron_mw: 141,5
perda_confinamento_mw: 30,5
perda_bremsstrahlung_mw: 2,69
perdas_totais_mw: 33,1
aquecimento_total_mw: 75,4 (auxiliar + alfa)
balanco_mw: 42,2 (aquecimento - perdas)
energia_armazenada_mj: 76,1
q_estimado: 4,42
veredito: ignicao_de_brinquedo
```

Ou seja: no brinquedo, o aquecimento alfa (35,4 MW) já cobre as perdas
(33,1 MW) e o produto triplo passou da referência — *ignição de
brinquedo*. Num plasma real, mil coisas que este modelo ignora
entrariam na conta.

<p align="center">
  <img src="assets/grafico.svg" width="820" alt="Gráfico de Q estimado versus temperatura de 2 a 30 keV, com a linha Q igual a 1 e o ponto da demo em 12 keV">
</p>

O gráfico (`./bin/ara978 grafico`) mostra o **Q × temperatura** com os
demais parâmetros da demo: como a reatividade do brinquedo cresce com
T², o Q dispara — é a parábola falando, não uma promessa de reator.

## Como o brinquedo calcula

Todas as aproximações, nomeadas:

1. **Produto triplo de Lawson:** `n·T·τ`, com n em 10²⁰ m⁻³, T em keV
   e τ em s, comparado à **referência simplificada 30**
   (= 3×10²¹ m⁻³·keV·s).
2. **Reatividade D-T simplificada e rotulada:**
   `⟨σv⟩ ≈ 1,2×10⁻²⁴ · T_keV²  m³/s` — perto dos valores tabelados
   entre ~5 e ~25 keV, errada fora dessa faixa.
3. **Potência de fusão:** `P = (n²/4) · ⟨σv⟩ · E_fus · V`, com
   mistura D-T 50/50 (n_D = n_T = n/2) e E_fus = 17,6 MeV por reação.
4. **Fração alfa = 1/5:** 3,5 MeV de 17,6 MeV ficam no plasma como
   aquecimento; os outros 4/5 saem com o nêutron.
5. **Perdas:** energia armazenada `W = 3·n·T·V` (íons + elétrons),
   perda por confinamento `W/τ`, mais **bremsstrahlung simplificado**
   `5,35×10⁻³⁷ · n² · √T_keV` W/m³ (Z_eff = 1, nenhum outro canal).
6. **Q estimado:** `Q = P_fusão / P_auxiliar` (indefinido se a
   potência auxiliar for zero — e o programa diz isso em vez de
   inventar um número).
7. **Veredito:** *ignição de brinquedo* se o aquecimento alfa cobre as
   perdas **e** o produto triplo passou da referência; *perto do
   Lawson* se a razão para a referência é ≥ 0,5 ou Q ≥ 1; senão,
   *abaixo do Lawson*.

## Como rodar

Pré-requisito: Python 3.12+ (só a biblioteca padrão, nada para baixar).

```bash
./bin/ara978 demo                          # pulso fictício da demo
./bin/ara978 simular exemplo/pulso.json    # parâmetros de um JSON
./bin/ara978 simular --temperatura-kev 8 --tau-s 1.5   # ou por flags
./bin/ara978 grafico assets/grafico.svg    # Q × temperatura (SVG)
./bin/ara978 serve                         # anel web em 127.0.0.1:9780
./bin/ara978 --version
```

O exemplo em `exemplo/pulso.json` (10 keV, n = 1,0×10²⁰ m⁻³, τ = 2 s,
V = 100 m³, P_aux = 50 MW) cai em *perto do Lawson*: produto triplo
20,0 (0,67× a referência), P_fusão = 84,6 MW, Q ≈ 1,69 — mas o
aquecimento alfa (16,9 MW) ainda não cobre as perdas (25,7 MW).

Na página web, o **anel do tokamak** mostra o vaso toroidal de aço com
**12 bobinas de cobre** e o **plasma laranja circulando** ao redor do
solenoide central; à direita, a **console de chapa rebitada** tem as
alavancas do pulso, os **medidores verticais** de Q, n·T·τ/Lawson e
P_fusão, e a placa do balanço. Sem CDN, sem fonte externa.

## API local

Servidor só em `127.0.0.1:9780`:

| Rota | O que devolve |
|---|---|
| `GET /` | a página do anel de tokamak |
| `GET /api/health` | `{"ok": true, "agente": "ara978", "porta": 9780, ...}` |
| `GET /api/demo` | o pulso da demo em JSON |
| `POST /api/simular` | simula com os parâmetros do corpo JSON |

```bash
curl -s http://127.0.0.1:9780/api/health
curl -s -X POST http://127.0.0.1:9780/api/simular \
  -H 'Content-Type: application/json' \
  -d '{"temperatura_kev": 15, "tau_s": 3}'
```

Parâmetros aceitos (todos opcionais; o que faltar vem da demo):
`temperatura_kev` (0,1–100), `densidade_1e20_m3` (0,01–10),
`tau_s` (0,01–100), `volume_m3` (0,1–10000) e
`potencia_auxiliar_mw` (0–1000). Fora da faixa ou campo desconhecido
→ erro 400 com a explicação. Toda resposta carrega
`"simulacao_de_brinquedo": true` e o aviso completo.

## Testes

```bash
make test    # unittest: núcleo, vereditos, gráfico, servidor
make check   # testes + grafico byte a byte + demo + exemplo
```

Os testes cobrem os valores fixos da demo, a fração alfa de 1/5,
Q = P_fusão/P_auxiliar (e o Q indefinido sem potência auxiliar), o
fechamento do balanço, as leis de escala do brinquedo (fusão ∝ n²,
perda ∝ 1/τ, reatividade ∝ T²), os três vereditos, a validação de
faixas, o gráfico determinístico e o servidor (health/demo/POST/
página/400/404).

## Privacidade

Local e privado de verdade: o servidor escuta **só em 127.0.0.1**,
não faz nenhuma chamada de rede, não tem telemetria, não guarda nada
em disco e não pede credencial alguma. Os parâmetros que você digita
nunca saem da sua máquina.

## Estrutura

```text
bin/ara978            lançador (Python, stdlib)
src/fusao/core.py     núcleo: Lawson, reatividade, potências, Q, gráfico
src/fusao/cli.py      demo / simular / grafico / serve / --version
src/fusao/server.py   API JSON em 127.0.0.1:9780
src/fusao/web.py      anel de tokamak + console (HTML/CSS/JS embutidos)
exemplo/pulso.json    pulso de exemplo (perto do Lawson)
tests/test_fusao.py   testes do núcleo e do servidor
tools/make_assets.py  gera logo.svg, print.png e demo.gif (PIL)
assets/               logo, print, demo.gif e grafico.svg
```

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).

"""Núcleo do ARA 978 — tokamak de brinquedo, rotulado como tal.

Modelo deliberadamente simplificado (todas as aproximações estão
nomeadas no resultado e no README):

* mistura D-T 50/50, plasma uniforme, sem perfis, sem impurezas,
  sem instabilidades, sem parede, sem ímãs de verdade;
* reatividade D-T aproximada por uma parábola de brinquedo
  ``<σv> ≈ 1,2e-24 · T_keV²  m³/s`` (perto dos valores tabelados
  entre ~5 e ~25 keV, errada fora dessa faixa);
* produto triplo de Lawson ``n·T·τ`` comparado à referência
  simplificada de 30 (em unidades de 10²⁰ m⁻³ · keV · s,
  ou seja 3e21 m⁻³·keV·s);
* potência de fusão ``P = (n²/4)·<σv>·E_fus·V`` com E_fus = 17,6 MeV;
* fração alfa = 1/5 da potência de fusão (3,5 MeV de 17,6 MeV ≈ 0,2),
  o resto sai com o nêutron;
* energia armazenada ``W = 3·n·T·V`` (íons + elétrons) e perda por
  confinamento ``W/τ``;
* bremsstrahlung simplificado ``5,35e-37 · n² · √T_keV`` W/m³
  (Z_eff = 1, sem outros canais de radiação);
* ``Q = P_fusão / P_auxiliar``.

Isto NÃO é projeto de reator, NÃO prevê desempenho real de nenhum
equipamento e NÃO deve ser usado para dimensionar nada. É um brinquedo
para enxergar ordens de grandeza e por que Lawson é difícil.
"""

from __future__ import annotations

import math

AVISO = (
    "SIMULAÇÃO DE BRINQUEDO ROTULADA: tokamak simplificado para "
    "aprender ordens de grandeza. Não é projeto de reator, não prevê "
    "desempenho real e não dimensiona equipamento algum."
)

# Constantes do brinquedo (valores físicos arredondados, declarados).
E_FUS_J = 17.6e6 * 1.602e-19          # 17,6 MeV por reação D-T, em joules
FRACAO_ALFA = 0.2                     # 1/5: 3,5 MeV (alfa) de 17,6 MeV
KEV_EM_J = 1.0e3 * 1.602e-19          # 1 keV em joules
LAWSON_REFERENCIA = 30.0              # n·T·τ em 1e20 m^-3 · keV · s
COEF_REATIVIDADE = 1.2e-24            # <σv> ≈ coef · T_keV² (m³/s)
COEF_BREMSSTRAHLUNG = 5.35e-37        # W/m³ por n²·√T_keV (Z_eff=1)

PARAMETROS_DEMO = {
    "temperatura_kev": 12.0,
    "densidade_1e20_m3": 1.1,
    "tau_s": 2.5,
    "volume_m3": 120.0,
    "potencia_auxiliar_mw": 40.0,
}

# campo -> (mínimo, máximo, unidade) — faixas do brinquedo, não de reator.
FAIXAS = {
    "temperatura_kev": (0.1, 100.0, "keV"),
    "densidade_1e20_m3": (0.01, 10.0, "10^20 m^-3"),
    "tau_s": (0.01, 100.0, "s"),
    "volume_m3": (0.1, 10000.0, "m^3"),
    "potencia_auxiliar_mw": (0.0, 1000.0, "MW"),
}


def validar(parametros: dict | None = None) -> dict:
    """Completa com a demo e valida tipos/faixas. Levanta ValueError."""
    if parametros is None:
        parametros = {}
    if not isinstance(parametros, dict):
        raise ValueError("parâmetros precisam ser um objeto JSON")
    desconhecidos = sorted(set(parametros) - set(FAIXAS))
    if desconhecidos:
        raise ValueError(
            "campo(s) desconhecido(s): " + ", ".join(desconhecidos)
            + " (aceitos: " + ", ".join(sorted(FAIXAS)) + ")"
        )
    resultado = {}
    for campo, (minimo, maximo, unidade) in FAIXAS.items():
        bruto = parametros.get(campo, PARAMETROS_DEMO[campo])
        if isinstance(bruto, bool) or not isinstance(bruto, (int, float)):
            raise ValueError(f"{campo} precisa ser um número ({unidade})")
        valor = float(bruto)
        if not math.isfinite(valor):
            raise ValueError(f"{campo} precisa ser finito")
        if not minimo <= valor <= maximo:
            raise ValueError(
                f"{campo}={valor} fora da faixa do brinquedo "
                f"[{minimo}, {maximo}] {unidade}"
            )
        resultado[campo] = valor
    return resultado


def reatividade_dt(temperatura_kev: float) -> float:
    """<σv> D-T de brinquedo: parábola rotulada, em m³/s."""
    return COEF_REATIVIDADE * temperatura_kev ** 2


def simular(parametros: dict | None = None) -> dict:
    """Roda o tokamak de brinquedo e devolve o balanço completo."""
    p = validar(parametros)
    t_kev = p["temperatura_kev"]
    n = p["densidade_1e20_m3"] * 1e20       # íons/m³ (D+T)
    tau = p["tau_s"]
    volume = p["volume_m3"]
    p_aux = p["potencia_auxiliar_mw"]

    produto_triplo = p["densidade_1e20_m3"] * t_kev * tau
    razao_lawson = produto_triplo / LAWSON_REFERENCIA

    sigma_v = reatividade_dt(t_kev)
    reacoes_por_m3_s = (n * n / 4.0) * sigma_v     # n_D = n_T = n/2
    p_fusao_mw = reacoes_por_m3_s * E_FUS_J * volume / 1e6
    p_alfa_mw = FRACAO_ALFA * p_fusao_mw
    p_neutron_mw = p_fusao_mw - p_alfa_mw

    energia_mj = 3.0 * n * (t_kev * KEV_EM_J) * volume / 1e6
    p_confinamento_mw = energia_mj / tau
    p_brems_mw = (
        COEF_BREMSSTRAHLUNG * n * n * math.sqrt(t_kev) * volume / 1e6
    )
    p_perdas_mw = p_confinamento_mw + p_brems_mw
    p_aquecimento_mw = p_aux + p_alfa_mw
    balanco_mw = p_aquecimento_mw - p_perdas_mw
    margem_alfa_mw = p_alfa_mw - p_perdas_mw

    q = (p_fusao_mw / p_aux) if p_aux > 0 else None

    if margem_alfa_mw >= 0 and razao_lawson >= 1.0:
        veredito = "ignicao_de_brinquedo"
        veredito_texto = (
            "Ignição de brinquedo: no modelo simplificado, o aquecimento "
            "alfa sozinho cobre as perdas e o produto triplo passou da "
            "referência de Lawson. Num plasma real, mil coisas que este "
            "brinquedo ignora entrariam na conta."
        )
    elif razao_lawson >= 0.5 or (q is not None and q >= 1.0):
        veredito = "perto_do_lawson"
        veredito_texto = (
            "Perto do Lawson: o produto triplo já é uma fração respeitável "
            "da referência (ou o Q passou de 1), mas o aquecimento alfa "
            "ainda não sustenta o plasma sozinho neste brinquedo."
        )
    else:
        veredito = "abaixo_do_lawson"
        veredito_texto = (
            "Abaixo do Lawson: falta temperatura, densidade ou tempo de "
            "confinamento — o produto triplo está longe da referência e "
            "as perdas vencem o aquecimento alfa com folga."
        )

    def r(valor: float, casas: int = 4) -> float:
        return round(float(valor), casas)

    return {
        "agente": "ara978",
        "nome": "Fusão Nuclear",
        "simulacao_de_brinquedo": True,
        "aviso": AVISO,
        "parametros": p,
        "temperatura_milhoes_k": r(t_kev * 11.6045, 2),
        "lawson": {
            "produto_triplo_n_t_tau": r(produto_triplo),
            "unidade": "1e20 m^-3 · keV · s",
            "referencia_simplificada": LAWSON_REFERENCIA,
            "razao_para_referencia": r(razao_lawson),
        },
        "reatividade_dt_m3_s": sigma_v,
        "reatividade_rotulo": "<σv> ≈ 1,2e-24 · T_keV² (parábola de brinquedo)",
        "potencias_mw": {
            "fusao": r(p_fusao_mw),
            "alfa_aquecimento": r(p_alfa_mw),
            "neutron_sai_do_plasma": r(p_neutron_mw),
            "auxiliar_externa": r(p_aux),
            "perda_confinamento": r(p_confinamento_mw),
            "perda_bremsstrahlung": r(p_brems_mw),
            "perdas_totais": r(p_perdas_mw),
            "aquecimento_total": r(p_aquecimento_mw),
            "balanco_aquecimento_menos_perdas": r(balanco_mw),
            "margem_alfa_menos_perdas": r(margem_alfa_mw),
        },
        "fracao_alfa": FRACAO_ALFA,
        "energia_armazenada_mj": r(energia_mj),
        "q_estimado": (r(q) if q is not None else None),
        "q_rotulo": (
            "Q = P_fusão / P_auxiliar (estimativa do brinquedo)"
            if q is not None
            else "Q indefinido: potência auxiliar zero"
        ),
        "veredito": veredito,
        "veredito_texto": veredito_texto,
    }


def curva_q(temperatura_max_kev: float = 30.0, pontos: int = 57) -> list[dict]:
    """Q × temperatura com os demais parâmetros da demo (p/ gráfico)."""
    curva = []
    for i in range(pontos):
        t = 2.0 + (temperatura_max_kev - 2.0) * i / (pontos - 1)
        r = simular({**PARAMETROS_DEMO, "temperatura_kev": round(t, 6)})
        curva.append({"temperatura_kev": round(t, 4), "q": r["q_estimado"]})
    return curva


def grafico_svg() -> str:
    """SVG determinístico: Q × temperatura do tokamak de brinquedo."""
    largura, altura = 880, 520
    margem_e, margem_d, margem_t, margem_b = 84, 36, 64, 72
    x0, x1 = margem_e, largura - margem_d
    y0, y1 = margem_t, altura - margem_b
    curva = curva_q()
    q_max = max(c["q"] for c in curva) * 1.08
    t_min, t_max = curva[0]["temperatura_kev"], curva[-1]["temperatura_kev"]

    def px(t: float) -> float:
        return x0 + (t - t_min) / (t_max - t_min) * (x1 - x0)

    def py(q: float) -> float:
        return y1 - q / q_max * (y1 - y0)

    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        "<title>ARA 978 — Q estimado × temperatura (simulação de brinquedo)</title>",
        f'<rect width="{largura}" height="{altura}" fill="#10151c"/>',
        f'<text x="{largura/2:.1f}" y="34" text-anchor="middle" '
        'font-family="monospace" font-size="20" fill="#f4c27a">'
        "ARA 978 · Q estimado × temperatura</text>",
        f'<text x="{largura/2:.1f}" y="54" text-anchor="middle" '
        'font-family="monospace" font-size="12" fill="#9fb2c3">'
        "simulação de brinquedo rotulada — não é projeto de reator</text>",
    ]
    # grade horizontal + rótulos de Q
    for fracao in (0.0, 0.25, 0.5, 0.75, 1.0):
        q = q_max * fracao
        y = py(q)
        partes.append(
            f'<line x1="{x0}" y1="{y:.2f}" x2="{x1}" y2="{y:.2f}" '
            'stroke="#26313f" stroke-width="1"/>'
        )
        partes.append(
            f'<text x="{x0-10}" y="{y+4:.2f}" text-anchor="end" '
            f'font-family="monospace" font-size="12" fill="#9fb2c3">{q:.1f}</text>'
        )
    # linha Q = 1 (break-even científico, no brinquedo)
    partes.append(
        f'<line x1="{x0}" y1="{py(1.0):.2f}" x2="{x1}" y2="{py(1.0):.2f}" '
        'stroke="#7fd4a8" stroke-width="1.5" stroke-dasharray="7 5"/>'
    )
    partes.append(
        f'<text x="{x1-6}" y="{py(1.0)-8:.2f}" text-anchor="end" '
        'font-family="monospace" font-size="12" fill="#7fd4a8">Q = 1</text>'
    )
    # eixo de temperatura
    for t in (2, 6, 10, 14, 18, 22, 26, 30):
        partes.append(
            f'<line x1="{px(t):.2f}" y1="{y1}" x2="{px(t):.2f}" y2="{y1+6}" '
            'stroke="#9fb2c3" stroke-width="1"/>'
        )
        partes.append(
            f'<text x="{px(t):.2f}" y="{y1+24}" text-anchor="middle" '
            f'font-family="monospace" font-size="12" fill="#9fb2c3">{t}</text>'
        )
    partes.append(
        f'<text x="{(x0+x1)/2:.1f}" y="{altura-16}" text-anchor="middle" '
        'font-family="monospace" font-size="13" fill="#f4c27a">'
        "temperatura do plasma (keV) — demais parâmetros da demo</text>"
    )
    partes.append(
        f'<text x="24" y="{(y0+y1)/2:.1f}" text-anchor="middle" '
        f'transform="rotate(-90 24 {(y0+y1)/2:.1f})" '
        'font-family="monospace" font-size="13" fill="#f4c27a">'
        "Q = P_fusão / P_auxiliar</text>"
    )
    pontos_svg = " ".join(
        f"{px(c['temperatura_kev']):.2f},{py(c['q']):.2f}" for c in curva
    )
    partes.append(
        f'<polyline points="{pontos_svg}" fill="none" stroke="#ff8c3b" '
        'stroke-width="3" stroke-linejoin="round"/>'
    )
    demo = simular()
    dx, dy = px(demo["parametros"]["temperatura_kev"]), py(demo["q_estimado"])
    partes.append(
        f'<circle cx="{dx:.2f}" cy="{dy:.2f}" r="7" fill="#ffd9a0" '
        'stroke="#ff8c3b" stroke-width="3"/>'
    )
    partes.append(
        f'<text x="{dx+14:.2f}" y="{dy-10:.2f}" font-family="monospace" '
        'font-size="13" fill="#ffd9a0">'
        f"demo: {demo['parametros']['temperatura_kev']:.0f} keV · "
        f"Q ≈ {demo['q_estimado']:.2f}</text>".replace(".", ",")
    )
    partes.append("</svg>")
    return "\n".join(partes) + "\n"

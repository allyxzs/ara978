#!/usr/bin/env python3
"""Gera assets/logo.svg, assets/print.png e assets/demo.gif (PIL).

Desenho do objeto: anel de tokamak visto de cima — vaso toroidal de
aço, 12 bobinas de cobre, plasma laranja circulando, solenoide
central — ao lado da console de chapa rebitada com medidores.
Os números vêm do núcleo real (demo), não são inventados aqui.
"""

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from fusao.core import simular  # noqa: E402

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")

FUNDO = (13, 17, 23)
ACO = (70, 88, 108)
ACO_ESCURO = (42, 54, 70)
COBRE = (176, 106, 44)
COBRE_ESCURO = (110, 63, 20)
PLASMA = (255, 140, 59)
PLASMA_CLARO = (255, 217, 160)
TEXTO = (232, 238, 244)
MUTED = (159, 178, 195)
OURO = (244, 194, 122)
VERDE = (127, 212, 168)
PLACA = (22, 29, 39)
BORDA = (51, 65, 84)


def fonte(nome, tamanho):
    return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{nome}",
                              tamanho)


def fmt(valor, casas=1):
    return f"{valor:.{casas}f}".replace(".", ",")


def desenhar_tokamak(d, cx, cy, raio, fase=0.0):
    """Vaso toroidal + bobinas + plasma (fase gira o plasma, em rad)."""
    d.ellipse([cx - raio - 26, cy - raio - 26, cx + raio + 26, cy + raio + 26],
              fill=(19, 26, 35), outline=BORDA, width=3)
    # bobinas de cobre
    for i in range(12):
        ang = math.radians(i * 30)
        bx, by = cx + math.cos(ang) * raio, cy + math.sin(ang) * raio
        comp, larg = raio * 0.52, raio * 0.20
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = -uy, ux
        pontos = [
            (bx + ux * comp / 2 + vx * larg / 2, by + uy * comp / 2 + vy * larg / 2),
            (bx + ux * comp / 2 - vx * larg / 2, by + uy * comp / 2 - vy * larg / 2),
            (bx - ux * comp / 2 - vx * larg / 2, by - uy * comp / 2 - vy * larg / 2),
            (bx - ux * comp / 2 + vx * larg / 2, by - uy * comp / 2 + vy * larg / 2),
        ]
        d.polygon(pontos, fill=COBRE, outline=COBRE_ESCURO, width=2)
    # vaso de aço
    espessura = int(raio * 0.42)
    d.ellipse([cx - raio, cy - raio, cx + raio, cy + raio],
              outline=ACO, width=espessura)
    d.ellipse([cx - raio - espessura // 2, cy - raio - espessura // 2,
               cx + raio + espessura // 2, cy + raio + espessura // 2],
              outline=ACO_ESCURO, width=3)
    d.ellipse([cx - raio + espessura // 2, cy - raio + espessura // 2,
               cx + raio - espessura // 2, cy + raio - espessura // 2],
              outline=ACO_ESCURO, width=3)
    # plasma circulando: arcos laranja + fagulhas claras
    caixa = [cx - raio, cy - raio, cx + raio, cy + raio]
    giro = math.degrees(fase)
    for inicio, varredura in ((0, 62), (96, 24), (168, 46), (252, 30), (318, 22)):
        d.arc(caixa, inicio + giro, inicio + varredura + giro,
              fill=PLASMA, width=int(raio * 0.20))
    for inicio, varredura in ((18, 18), (180, 10), (262, 14)):
        d.arc(caixa, inicio - giro * 0.7, inicio + varredura - giro * 0.7,
              fill=PLASMA_CLARO, width=int(raio * 0.07))
    # solenoide central
    r_sol = raio * 0.34
    d.ellipse([cx - r_sol, cy - r_sol, cx + r_sol, cy + r_sol],
              fill=FUNDO, outline=COBRE, width=5)
    d.text((cx, cy - 9), "SOLENOIDE", font=fonte("DejaVuSansMono.ttf", 13),
           fill=OURO, anchor="mm")
    d.text((cx, cy + 11), "central", font=fonte("DejaVuSansMono.ttf", 11),
           fill=MUTED, anchor="mm")


def placa(d, caixa, titulo):
    d.rounded_rectangle(caixa, radius=10, fill=PLACA, outline=BORDA, width=2)
    for x in (caixa[0] + 12, caixa[2] - 12):
        d.ellipse([x - 4, caixa[1] + 8, x + 4, caixa[1] + 16], fill=(91, 107, 125))
    d.text(((caixa[0] + caixa[2]) / 2, caixa[1] + 26), titulo,
           font=fonte("DejaVuSansMono.ttf", 14), fill=OURO, anchor="mm")


def medidor(d, cx, topo, fracao, cor, valor, rotulo):
    larg, alt = 36, 150
    d.rounded_rectangle([cx - larg // 2, topo, cx + larg // 2, topo + alt],
                        radius=17, fill=FUNDO, outline=(91, 107, 125), width=2)
    nivel = max(0.0, min(1.0, fracao)) * (alt - 8)
    if nivel > 4:
        d.rounded_rectangle([cx - larg // 2 + 4, topo + alt - 4 - nivel,
                             cx + larg // 2 - 4, topo + alt - 4],
                            radius=13, fill=cor)
    d.text((cx, topo + alt + 20), valor,
           font=fonte("DejaVuSansMono-Bold.ttf", 19), fill=PLASMA_CLARO,
           anchor="mm")
    d.text((cx, topo + alt + 44), rotulo,
           font=fonte("DejaVuSansMono.ttf", 11), fill=MUTED, anchor="mm")


def fazer_print(demo):
    img = Image.new("RGB", (1200, 760), FUNDO)
    d = ImageDraw.Draw(img)
    d.text((36, 30), "ARA 978 — Fusão Nuclear",
           font=fonte("DejaVuSerif-Bold.ttf", 36), fill=OURO)
    d.text((38, 78), "a energia das estrelas, dominada em laboratório — de brinquedo",
           font=fonte("DejaVuSerif.ttf", 18), fill=MUTED)
    d.rounded_rectangle([36, 112, 1164, 148], radius=4, outline=PLASMA, width=1)
    d.text((48, 130), "⚠ SIMULAÇÃO DE BRINQUEDO ROTULADA — não é projeto de reator, "
                      "não prevê desempenho real",
           font=fonte("DejaVuSansMono.ttf", 15), fill=PLASMA_CLARO, anchor="lm")

    desenhar_tokamak(d, 330, 455, 205, fase=0.6)
    d.text((330, 720), "vaso toroidal · 12 bobinas de cobre · plasma D-T",
           font=fonte("DejaVuSansMono.ttf", 13), fill=MUTED, anchor="mm")

    pot, lawson = demo["potencias_mw"], demo["lawson"]
    placa(d, [640, 176, 1164, 470], "M E D I D O R E S   D A   D E M O")
    medidor(d, 740, 226, demo["q_estimado"] / 10, PLASMA,
            fmt(demo["q_estimado"], 2), "Q ESTIMADO")
    medidor(d, 902, 226, lawson["razao_para_referencia"] / 2, VERDE,
            fmt(lawson["razao_para_referencia"], 2) + "×", "n·T·τ / LAWSON")
    medidor(d, 1064, 226, pot["fusao"] / 600, (109, 179, 216),
            fmt(pot["fusao"], 1), "P FUSÃO (MW)")

    placa(d, [640, 490, 1164, 716], "B A L A N Ç O   D O   P U L S O")
    linhas = [
        ("temperatura", f"{fmt(demo['parametros']['temperatura_kev'], 0)} keV ≈ "
                        f"{fmt(demo['temperatura_milhoes_k'], 0)} milhões de K"),
        ("produto triplo n·T·τ",
         f"{fmt(lawson['produto_triplo_n_t_tau'], 1)} (referência 30)"),
        ("P alfa (1/5, aquece)", f"{fmt(pot['alfa_aquecimento'], 1)} MW"),
        ("perdas (confin. + brems.)", f"{fmt(pot['perdas_totais'], 1)} MW"),
        ("veredito", "ignição de brinquedo"),
    ]
    y = 540
    for rotulo, valor in linhas:
        d.text((672, y), rotulo, font=fonte("DejaVuSansMono.ttf", 16), fill=TEXTO)
        d.text((1132, y), valor, font=fonte("DejaVuSansMono.ttf", 16),
               fill=PLASMA_CLARO, anchor="ra")
        y += 34
    img.save(os.path.join(ASSETS, "print.png"))


def fazer_gif(demo):
    quadros = []
    total = 28
    for i in range(total):
        img = Image.new("RGB", (820, 460), FUNDO)
        d = ImageDraw.Draw(img)
        d.text((28, 22), "ARA 978 — Fusão Nuclear",
               font=fonte("DejaVuSerif-Bold.ttf", 27), fill=OURO)
        d.text((28, 58), "tokamak de brinquedo · simulação rotulada",
               font=fonte("DejaVuSansMono.ttf", 14), fill=MUTED)
        desenhar_tokamak(d, 215, 275, 140, fase=i * 2 * math.pi / total)
        # Q "subindo" até o valor da demo e segurando no fim
        progresso = min(1.0, i / (total * 0.62))
        q = demo["q_estimado"] * (1 - (1 - progresso) ** 2)
        lawson = demo["lawson"]["razao_para_referencia"] * progresso
        placa(d, [440, 110, 792, 410], "P U L S O   D A   D E M O")
        medidor(d, 525, 155, q / 10, PLASMA, fmt(q, 2), "Q ESTIMADO")
        medidor(d, 640, 155, lawson / 2, VERDE, fmt(lawson, 2) + "×",
                "n·T·τ / LAWSON")
        d.text((616, 382),
               "ignição de brinquedo" if progresso >= 1 else "aquecendo o plasma…",
               font=fonte("DejaVuSansMono.ttf", 15),
               fill=VERDE if progresso >= 1 else MUTED, anchor="mm")
        quadros.append(img)
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=95, loop=0)


def fazer_logo():
    bobinas = "\n".join(
        f'  <rect x="110" y="8" width="20" height="52" rx="6" fill="#b06a2c" '
        f'stroke="#6e3f14" stroke-width="2" '
        f'transform="rotate({i * 30} 120 120)"/>'
        for i in range(12)
    )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
  <title>ARA 978 — Fusão Nuclear: anel de tokamak com plasma laranja</title>
  <circle cx="120" cy="120" r="116" fill="#10151c"/>
{bobinas}
  <circle cx="120" cy="120" r="84" fill="none" stroke="#46586c" stroke-width="34"/>
  <circle cx="120" cy="120" r="84" fill="none" stroke="#ff8c3b" stroke-width="15"
          stroke-linecap="round" stroke-dasharray="90 44 30 64" opacity="0.95"/>
  <circle cx="120" cy="120" r="84" fill="none" stroke="#ffd9a0" stroke-width="5"
          stroke-linecap="round" stroke-dasharray="22 96 12 140"/>
  <circle cx="120" cy="120" r="38" fill="#0d1117" stroke="#b06a2c" stroke-width="5"/>
  <text x="120" y="128" text-anchor="middle" font-family="monospace"
        font-size="17" fill="#f4c27a">978</text>
</svg>
'''
    with open(os.path.join(ASSETS, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def main():
    os.makedirs(ASSETS, exist_ok=True)
    demo = simular()
    fazer_logo()
    fazer_print(demo)
    fazer_gif(demo)
    print("assets gerados: logo.svg, print.png, demo.gif")


if __name__ == "__main__":
    main()

"""CLI do ARA 978: demo, simular, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, grafico_svg, simular
from .server import PORTA_PADRAO, servir

CAMPOS = (
    "temperatura_kev", "densidade_1e20_m3", "tau_s",
    "volume_m3", "potencia_auxiliar_mw",
)


def _fmt(valor: float, casas: int = 2) -> str:
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def imprimir_resultado(r: dict) -> None:
    p, pot, lawson = r["parametros"], r["potencias_mw"], r["lawson"]
    print("ARA 978 — Fusão Nuclear (anel de tokamak)")
    print(AVISO)
    print()
    print(
        f"parametros: T={_fmt(p['temperatura_kev'], 1)} keV "
        f"(≈{_fmt(r['temperatura_milhoes_k'], 0)} milhoes de K) "
        f"n={_fmt(p['densidade_1e20_m3'], 1)}e20/m3 "
        f"tau={_fmt(p['tau_s'], 1)} s "
        f"V={_fmt(p['volume_m3'], 0)} m3 "
        f"P_aux={_fmt(p['potencia_auxiliar_mw'], 0)} MW"
    )
    print(f"produto_triplo_n_t_tau: {_fmt(lawson['produto_triplo_n_t_tau'], 1)} "
          f"(referencia simplificada {lawson['referencia_simplificada']:.0f}; "
          f"razao {_fmt(lawson['razao_para_referencia'])}x)")
    print(f"reatividade_dt_m3_s: {r['reatividade_dt_m3_s']:.3e} "
          f"[{r['reatividade_rotulo']}]")
    print(f"potencia_fusao_mw: {_fmt(pot['fusao'], 1)}")
    print(f"potencia_alfa_mw: {_fmt(pot['alfa_aquecimento'], 1)} (fracao 1/5)")
    print(f"potencia_neutron_mw: {_fmt(pot['neutron_sai_do_plasma'], 1)}")
    print(f"perda_confinamento_mw: {_fmt(pot['perda_confinamento'], 1)}")
    print(f"perda_bremsstrahlung_mw: {_fmt(pot['perda_bremsstrahlung'])}")
    print(f"perdas_totais_mw: {_fmt(pot['perdas_totais'], 1)}")
    print(f"aquecimento_total_mw: {_fmt(pot['aquecimento_total'], 1)} "
          f"(auxiliar + alfa)")
    print(f"balanco_mw: {_fmt(pot['balanco_aquecimento_menos_perdas'], 1)} "
          f"(aquecimento - perdas)")
    print(f"energia_armazenada_mj: {_fmt(r['energia_armazenada_mj'], 1)}")
    if r["q_estimado"] is None:
        print("q_estimado: indefinido (potencia auxiliar zero)")
    else:
        print(f"q_estimado: {_fmt(r['q_estimado'])}")
    print(f"veredito: {r['veredito']}")
    print(r["veredito_texto"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara978",
        description=(
            "ARA 978 — Fusão Nuclear (anel de tokamak). "
            "Simulação de brinquedo rotulada: não é projeto de reator, "
            "não prevê desempenho real, sem rede."
        ),
    )
    parser.add_argument("--version", action="version",
                        version=f"ara978 {__version__}")
    sub = parser.add_subparsers(dest="comando")

    sub.add_parser("demo", help="pulso fictício da demo (12 keV, Q≈4,4)")

    p_sim = sub.add_parser(
        "simular", help="simula com parâmetros de um arquivo JSON e/ou flags")
    p_sim.add_argument("arquivo", nargs="?",
                       help="JSON de parâmetros (veja exemplo/pulso.json)")
    for campo in CAMPOS:
        p_sim.add_argument(f"--{campo.replace('_', '-')}",
                           type=float, default=None)

    p_graf = sub.add_parser("grafico", help="SVG de Q × temperatura (demo)")
    p_graf.add_argument("arquivo", nargs="?",
                        help="arquivo de saída (padrão: stdout)")

    p_serve = sub.add_parser(
        "serve", help=f"tokamak web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando is None:
            parser.print_help()
            return 0
        if args.comando == "demo":
            imprimir_resultado(simular())
        elif args.comando == "simular":
            parametros: dict = {}
            if args.arquivo:
                with open(args.arquivo, encoding="utf-8") as f:
                    parametros = json.load(f)
                if not isinstance(parametros, dict):
                    raise ValueError(
                        "arquivo precisa conter um objeto JSON de parâmetros")
            for campo in CAMPOS:
                valor = getattr(args, campo)
                if valor is not None:
                    parametros[campo] = valor
            imprimir_resultado(simular(parametros))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

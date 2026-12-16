import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from fusao.core import (
    FRACAO_ALFA, LAWSON_REFERENCIA, curva_q, grafico_svg,
    reatividade_dt, simular, validar,
)
from fusao.server import criar_servidor


class TestNucleo(unittest.TestCase):
    def test_demo_valores(self):
        r = simular()
        self.assertTrue(r["simulacao_de_brinquedo"])
        self.assertIn("BRINQUEDO", r["aviso"])
        self.assertEqual(r["lawson"]["produto_triplo_n_t_tau"], 33.0)
        self.assertEqual(r["lawson"]["referencia_simplificada"],
                         LAWSON_REFERENCIA)
        self.assertAlmostEqual(r["lawson"]["razao_para_referencia"], 1.1)
        self.assertAlmostEqual(r["q_estimado"], 4.42, places=2)
        self.assertEqual(r["veredito"], "ignicao_de_brinquedo")
        self.assertAlmostEqual(r["temperatura_milhoes_k"], 139.25, places=2)

    def test_fracao_alfa_um_quinto(self):
        r = simular()
        pot = r["potencias_mw"]
        self.assertEqual(FRACAO_ALFA, 0.2)
        self.assertAlmostEqual(
            pot["alfa_aquecimento"], pot["fusao"] / 5, places=3)
        self.assertAlmostEqual(
            pot["alfa_aquecimento"] + pot["neutron_sai_do_plasma"],
            pot["fusao"], places=3)

    def test_q_eh_fusao_sobre_auxiliar(self):
        r = simular({"potencia_auxiliar_mw": 25.0})
        self.assertAlmostEqual(
            r["q_estimado"], r["potencias_mw"]["fusao"] / 25.0, places=3)

    def test_q_indefinido_sem_auxiliar(self):
        r = simular({"potencia_auxiliar_mw": 0.0})
        self.assertIsNone(r["q_estimado"])
        self.assertIn("indefinido", r["q_rotulo"])

    def test_balanco_fecha(self):
        pot = simular()["potencias_mw"]
        self.assertAlmostEqual(
            pot["perdas_totais"],
            pot["perda_confinamento"] + pot["perda_bremsstrahlung"],
            places=3)
        self.assertAlmostEqual(
            pot["aquecimento_total"],
            pot["auxiliar_externa"] + pot["alfa_aquecimento"], places=3)
        self.assertAlmostEqual(
            pot["balanco_aquecimento_menos_perdas"],
            pot["aquecimento_total"] - pot["perdas_totais"], places=3)

    def test_reatividade_parabola_rotulada(self):
        self.assertAlmostEqual(reatividade_dt(10.0), 1.2e-22)
        self.assertAlmostEqual(reatividade_dt(20.0), 4.8e-22)
        self.assertIn("brinquedo", simular()["reatividade_rotulo"])

    def test_mais_temperatura_mais_fusao(self):
        frio = simular({"temperatura_kev": 5.0})["potencias_mw"]["fusao"]
        quente = simular({"temperatura_kev": 15.0})["potencias_mw"]["fusao"]
        self.assertGreater(quente, frio * 5)  # parábola: (15/5)² = 9×

    def test_densidade_ao_quadrado(self):
        a = simular({"densidade_1e20_m3": 1.0})["potencias_mw"]["fusao"]
        b = simular({"densidade_1e20_m3": 2.0})["potencias_mw"]["fusao"]
        self.assertAlmostEqual(b / a, 4.0, places=3)

    def test_tau_maior_menor_perda(self):
        curta = simular({"tau_s": 1.0})["potencias_mw"]["perda_confinamento"]
        longa = simular({"tau_s": 4.0})["potencias_mw"]["perda_confinamento"]
        self.assertAlmostEqual(curta / longa, 4.0, places=3)

    def test_veredito_abaixo_do_lawson(self):
        r = simular({"temperatura_kev": 2.0, "densidade_1e20_m3": 0.2,
                     "tau_s": 0.5, "potencia_auxiliar_mw": 100.0})
        self.assertEqual(r["veredito"], "abaixo_do_lawson")
        self.assertLess(r["lawson"]["razao_para_referencia"], 0.5)

    def test_veredito_perto_do_lawson(self):
        r = simular({"temperatura_kev": 10.0, "densidade_1e20_m3": 1.0,
                     "tau_s": 2.0, "volume_m3": 100.0,
                     "potencia_auxiliar_mw": 50.0})
        self.assertEqual(r["veredito"], "perto_do_lawson")
        self.assertLess(r["potencias_mw"]["margem_alfa_menos_perdas"], 0)

    def test_deterministico(self):
        self.assertEqual(simular(), simular())
        self.assertEqual(grafico_svg(), grafico_svg())

    def test_curva_q_crescente(self):
        curva = curva_q()
        qs = [c["q"] for c in curva]
        self.assertEqual(qs, sorted(qs))
        self.assertLess(qs[0], 1.0)
        self.assertGreater(qs[-1], 10.0)

    def test_grafico_svg_conteudo(self):
        svg = grafico_svg()
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("brinquedo", svg)
        self.assertIn("Q = 1", svg)
        self.assertIn("polyline", svg)

    def test_validacao(self):
        with self.assertRaises(ValueError):
            validar({"temperatura_kev": 0.0})
        with self.assertRaises(ValueError):
            validar({"temperatura_kev": 500.0})
        with self.assertRaises(ValueError):
            validar({"densidade_1e20_m3": "muita"})
        with self.assertRaises(ValueError):
            validar({"campo_inventado": 1.0})
        with self.assertRaises(ValueError):
            validar({"tau_s": True})
        with self.assertRaises(ValueError):
            validar({"volume_m3": float("inf")})
        with self.assertRaises(ValueError):
            simular([1, 2, 3])

    def test_parcial_completa_com_demo(self):
        p = validar({"temperatura_kev": 20})
        self.assertEqual(p["temperatura_kev"], 20.0)
        self.assertEqual(p["tau_s"], 2.5)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)  # porta efêmera
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                   daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertTrue(dados["ok"])
        self.assertEqual(dados["agente"], "ara978")
        self.assertEqual(dados["porta"], 9780)

    def test_demo(self):
        status, corpo = self._get("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(dados["veredito"], "ignicao_de_brinquedo")
        self.assertTrue(dados["simulacao_de_brinquedo"])

    def test_pagina_tokamak(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("tokamak", corpo.lower())
        self.assertIn("BRINQUEDO", corpo)
        self.assertIn("bobina", corpo.lower())
        self.assertNotIn("http://cdn", corpo)
        self.assertNotIn("https://cdn", corpo)

    def test_post_simular(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/simular",
            data=json.dumps({"temperatura_kev": 3.0}).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(pedido, timeout=5) as resp:
            dados = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(dados["parametros"]["temperatura_kev"], 3.0)
        self.assertEqual(dados["veredito"], "abaixo_do_lawson")

    def test_post_invalido_400(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/simular",
            data=json.dumps({"temperatura_kev": 9999}).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(pedido, timeout=5)
        self.assertEqual(ctx.exception.code, 400)

    def test_rota_desconhecida_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/nada")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()

import json
import os
import sys
import threading
import unittest
import urllib.request
from datetime import date
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from trabalho_automacoes.core import (  # noqa: E402
    FilaAprovacoes, dados_demo, demo_texto, gerar_ata, gerar_followups,
    gerar_relatorio, grafico_svg, mascarar, proximas_execucoes,
    resumo_tarefas)
from trabalho_automacoes.server import Manipulador  # noqa: E402

REF = date(2026, 12, 15)


class TestNucleo(unittest.TestCase):
    def test_resumo(self):
        r = resumo_tarefas(dados_demo()["tarefas"], REF)
        self.assertEqual((r["total"], r["concluidas"], r["atrasadas"],
                          r["vencem_hoje"], r["proximas_7d"]),
                         (6, 2, 1, 1, 1))
        self.assertEqual(r["percentual_concluido"], 33)

    def test_relatorio_contem_atrasada(self):
        texto = gerar_relatorio(dados_demo(), REF)
        self.assertIn("Revisar contrato do fornecedor", texto)
        self.assertIn("33%", texto)

    def test_ata(self):
        texto = gerar_ata(dados_demo()["reunioes"][0])
        self.assertIn("Congelar escopo até janeiro", texto)
        self.assertIn("Paulo", texto)

    def test_followups_so_vencidas_e_proximas(self):
        itens = gerar_followups(dados_demo(), REF)
        self.assertEqual([i["para"] for i in itens], ["Paulo", "Marina"])
        self.assertTrue(all(i["enviado"] is False for i in itens))

    def test_agendamento_simulado(self):
        agenda = proximas_execucoes(dados_demo()["rotinas"], REF, dias=14)
        self.assertEqual(agenda[0]["data"], "2026-12-15")
        self.assertTrue(any(a["rotina"] == "Follow-ups de sexta"
                            and not a["requer_aprovacao"] for a in agenda))
        self.assertTrue(all(a["data"] <= "2026-12-29" for a in agenda))

    def test_fila_aprovacoes(self):
        fila = FilaAprovacoes()
        doc = fila.enfileirar("relatorio", "R", "texto")
        self.assertEqual(len(fila.listar("pendente")), 1)
        self.assertEqual(fila.decidir(doc["id"], True)["status"], "aprovado")
        with self.assertRaises(ValueError):
            fila.decidir(doc["id"], True)
        with self.assertRaises(KeyError):
            fila.decidir(999, True)

    def test_mascarar_segredo(self):
        self.assertNotIn("abc123", mascarar("token=abc123 anotado"))
        self.assertIn("••••••", mascarar("senha: hunter2"))

    def test_demo_e_grafico_deterministicos(self):
        self.assertEqual(demo_texto(), demo_texto())
        self.assertIn("FILA DE APROVAÇÕES", demo_texto())
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertTrue(grafico_svg().startswith("<svg"))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(self.base + caminho, timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        _, corpo = self._get("/api/health")
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara694", "porta": 6940})

    def test_demo_api(self):
        _, corpo = self._get("/api/demo")
        dados = json.loads(corpo)
        self.assertIn("RELATÓRIO", dados["texto"])
        self.assertEqual(len(dados["followups"]), 2)

    def test_pagina_bandejas(self):
        _, corpo = self._get("/")
        self.assertIn("ENTRADA", corpo)
        self.assertIn("SAÍDA", corpo)
        self.assertIn("máquina", corpo.lower())

    def test_post_gerar_e_decidir(self):
        req = urllib.request.Request(
            self.base + "/api/gerar",
            data=json.dumps({"tipo": "ata"}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            doc = json.loads(r.read())
        self.assertEqual(doc["status"], "pendente")
        self.assertIn("ATA", doc["conteudo"])
        req = urllib.request.Request(
            self.base + "/api/decidir",
            data=json.dumps({"id": doc["id"], "aprovado": True}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            self.assertEqual(json.loads(r.read())["status"], "aprovado")


if __name__ == "__main__":
    unittest.main()

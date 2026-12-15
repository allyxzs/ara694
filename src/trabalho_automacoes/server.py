"""Servidor local do ARA 694 — só 127.0.0.1:6940, biblioteca padrão."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import PORTA
from .core import (FilaAprovacoes, dados_demo, demo_texto, gerar_ata,
                   gerar_followups, gerar_relatorio, proximas_execucoes)
from .web import PAGINA

_fila = FilaAprovacoes()


def gerar_documento(tipo, dados=None):
    dados = dados or dados_demo()
    if tipo == "ata":
        reunioes = dados.get("reunioes") or [{}]
        return {"titulo": "Ata — " + reunioes[0].get("titulo", "Reunião"),
                "conteudo": gerar_ata(reunioes[0])}
    if tipo == "followup":
        itens = gerar_followups(dados)
        texto = "\n".join(f"[{f['prazo']}] para {f['para']}: {f['mensagem']}"
                          for f in itens) or "Nenhum follow-up pendente. 🎉"
        return {"titulo": "Follow-ups sugeridos (nada enviado)",
                "conteudo": texto}
    return {"titulo": "Relatório da semana",
            "conteudo": gerar_relatorio(dados)}


class Manipulador(BaseHTTPRequestHandler):
    def _envia(self, codigo, corpo, tipo="application/json; charset=utf-8"):
        bruto = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(bruto)))
        self.end_headers()
        self.wfile.write(bruto)

    def do_GET(self):
        if self.path == "/api/health":
            self._envia(200, json.dumps(
                {"ok": True, "agente": "ara694", "porta": PORTA}))
        elif self.path == "/api/demo":
            dados = dados_demo()
            self._envia(200, json.dumps({
                "texto": demo_texto(),
                "followups": gerar_followups(dados),
                "agenda_simulada": proximas_execucoes(dados["rotinas"]),
            }, ensure_ascii=False))
        elif self.path in ("/", "/index.html"):
            self._envia(200, PAGINA, "text/html; charset=utf-8")
        else:
            self._envia(404, json.dumps({"erro": "não encontrado"}))

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length") or 0)
        try:
            corpo = json.loads(self.rfile.read(tamanho) or b"{}")
        except json.JSONDecodeError:
            return self._envia(400, json.dumps({"erro": "JSON inválido"}))
        if self.path == "/api/gerar":
            doc = gerar_documento(corpo.get("tipo", "relatorio"),
                                  corpo.get("dados"))
            registrado = _fila.enfileirar(corpo.get("tipo", "relatorio"),
                                          doc["titulo"], doc["conteudo"])
            self._envia(200, json.dumps({**doc, "id": registrado["id"],
                                         "status": "pendente"},
                                        ensure_ascii=False))
        elif self.path == "/api/decidir":
            try:
                doc = _fila.decidir(corpo["id"], bool(corpo.get("aprovado")))
            except (KeyError, ValueError) as e:
                return self._envia(409, json.dumps({"erro": str(e)},
                                                    ensure_ascii=False))
            self._envia(200, json.dumps(doc, ensure_ascii=False))
        else:
            self._envia(404, json.dumps({"erro": "não encontrado"}))

    def log_message(self, *args):  # silêncio no terminal
        pass


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 694 em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    servidor.serve_forever()

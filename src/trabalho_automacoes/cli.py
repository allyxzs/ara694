"""CLI do ARA 694: demo | gerar <arquivo.json> [tipo] | grafico | serve."""
import json
import sys

from . import __version__
from .core import demo_texto, grafico_svg
from .server import gerar_documento, servir

AJUDA = """ARA 694 · Automações de Trabalho
uso:
  ara694 demo                          demo determinística offline
  ara694 gerar exemplo/rotinas.json [relatorio|ata|followup]
  ara694 grafico [arquivo.svg]         gráfico determinístico
  ara694 serve                         mesa de escritório em 127.0.0.1:6940
  ara694 --version
"""


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "ajuda"):
        print(AJUDA)
        return 0
    comando = args[0]
    if comando == "--version":
        print(f"ara694 {__version__}")
    elif comando == "demo":
        print(demo_texto())
    elif comando == "gerar":
        if len(args) < 2:
            print("uso: ara694 gerar <arquivo.json> [relatorio|ata|followup]",
                  file=sys.stderr)
            return 2
        with open(args[1], encoding="utf-8") as f:
            dados = json.load(f)
        tipo = args[2] if len(args) > 2 else "relatorio"
        print(gerar_documento(tipo, dados)["conteudo"])
    elif comando == "grafico":
        destino = args[1] if len(args) > 1 else "assets/grafico.svg"
        with open(destino, "w", encoding="utf-8") as f:
            f.write(grafico_svg())
        print(f"gráfico escrito em {destino}")
    elif comando == "serve":
        servir()
    else:
        print(f"comando desconhecido: {comando}\n{AJUDA}", file=sys.stderr)
        return 2
    return 0

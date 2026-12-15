"""Núcleo do ARA 694: gera relatório, ata e follow-ups a partir de dados
locais, simula o agendamento das rotinas e mantém a fila de aprovações.

Nada sai da máquina: nenhum documento é enviado a ninguém. Integrações
externas (se um dia forem ligadas) só com URL/credencial fornecidas pelo
usuário — e segredos aparecem sempre mascarados.
"""
import re
from datetime import date, timedelta

REF_DEMO = date(2026, 12, 15)

_SEGREDO = re.compile(r"(?i)\b(token|senha|password|api[_-]?key|secret)\s*[:=]\s*\S+")


def mascarar(texto):
    """Mascara segredos colados por engano em textos de trabalho."""
    return _SEGREDO.sub(lambda m: m.group(1) + "=••••••", str(texto))


def _d(valor):
    return date.fromisoformat(str(valor)[:10])


def resumo_tarefas(tarefas, ref=REF_DEMO):
    """Conta tarefas por situação em relação à data de referência."""
    r = {"total": len(tarefas), "concluidas": 0, "atrasadas": 0,
         "vencem_hoje": 0, "proximas_7d": 0, "abertas": 0}
    for t in tarefas:
        if str(t.get("status", "")).lower() in ("concluida", "concluída", "feita"):
            r["concluidas"] += 1
            continue
        r["abertas"] += 1
        prazo = _d(t["prazo"]) if t.get("prazo") else None
        if prazo is None:
            continue
        if prazo < ref:
            r["atrasadas"] += 1
        elif prazo == ref:
            r["vencem_hoje"] += 1
        elif prazo <= ref + timedelta(days=7):
            r["proximas_7d"] += 1
    r["percentual_concluido"] = (
        round(100 * r["concluidas"] / r["total"]) if r["total"] else 0)
    return r


def gerar_relatorio(dados, ref=REF_DEMO):
    """Relatório semanal em texto, pronto para revisão humana."""
    tarefas = dados.get("tarefas", [])
    r = resumo_tarefas(tarefas, ref)
    linhas = [
        f"RELATÓRIO DE TRABALHO — semana de {ref.isoformat()}",
        f"Tarefas: {r['total']} no total, {r['concluidas']} concluídas "
        f"({r['percentual_concluido']}%), {r['abertas']} abertas.",
        f"Atenção: {r['atrasadas']} atrasada(s), {r['vencem_hoje']} "
        f"vencendo hoje, {r['proximas_7d']} nos próximos 7 dias.",
        "",
        "Atrasadas e vencendo hoje:",
    ]
    urgentes = [t for t in tarefas
                if str(t.get("status", "")).lower() not in ("concluida", "concluída", "feita")
                and t.get("prazo") and _d(t["prazo"]) <= ref]
    if urgentes:
        for t in sorted(urgentes, key=lambda x: x["prazo"]):
            linhas.append(f"  - [{t['prazo']}] {mascarar(t['titulo'])} "
                          f"({t.get('responsavel', 'sem responsável')})")
    else:
        linhas.append("  - nenhuma. 🎉")
    linhas += ["", "Concluídas no período:"]
    feitas = [t for t in tarefas
              if str(t.get("status", "")).lower() in ("concluida", "concluída", "feita")]
    linhas += [f"  - {mascarar(t['titulo'])}" for t in feitas] or ["  - nenhuma ainda."]
    return "\n".join(linhas)


def gerar_ata(reuniao):
    """Ata estruturada a partir das anotações locais da reunião."""
    linhas = [
        f"ATA — {mascarar(reuniao.get('titulo', 'Reunião'))}",
        f"Data: {reuniao.get('data', '—')}",
        "Participantes: " + (", ".join(reuniao.get("participantes", [])) or "—"),
        "",
        "Decisões:",
    ]
    linhas += [f"  {i}. {mascarar(d)}" for i, d in enumerate(reuniao.get("decisoes", []), 1)] \
        or ["  (nenhuma registrada)"]
    linhas += ["", "Ações combinadas:"]
    acoes = reuniao.get("acoes", [])
    linhas += [f"  - {mascarar(a['texto'])} — {a.get('responsavel', '?')}, "
               f"até {a.get('prazo', 'sem prazo')}" for a in acoes] \
        or ["  (nenhuma registrada)"]
    return "\n".join(linhas)


def gerar_followups(dados, ref=REF_DEMO):
    """Sugestões de follow-up (texto pronto, NADA é enviado)."""
    sugestoes = []
    for reuniao in dados.get("reunioes", []):
        for a in reuniao.get("acoes", []):
            if not a.get("prazo"):
                continue
            prazo = _d(a["prazo"])
            if prazo < ref:
                tom = f"venceu em {a['prazo']} — como está o andamento?"
            elif prazo <= ref + timedelta(days=3):
                tom = f"vence em {a['prazo']} — precisa de alguma ajuda?"
            else:
                continue
            sugestoes.append({
                "para": a.get("responsavel", "?"),
                "assunto": mascarar(a["texto"]),
                "mensagem": (f"Olá, {a.get('responsavel', '')}! Passando para "
                             f"acompanhar: “{mascarar(a['texto'])}” ({tom})"),
                "prazo": a["prazo"], "enviado": False,
            })
    return sorted(sugestoes, key=lambda s: s["prazo"])


def proximas_execucoes(rotinas, ref=REF_DEMO, dias=14):
    """Agendamento SIMULADO: quando cada rotina rodaria nos próximos dias.

    Não agenda nada no sistema operacional; é só a previsão para conferência.
    """
    agenda = []
    for rotina in rotinas:
        intervalo = max(1, int(rotina.get("intervalo_dias", 7)))
        proxima = _d(rotina["proxima"]) if rotina.get("proxima") else ref
        while proxima < ref:
            proxima += timedelta(days=intervalo)
        while proxima <= ref + timedelta(days=dias):
            agenda.append({"data": proxima.isoformat(),
                           "rotina": rotina.get("nome", "?"),
                           "tipo": rotina.get("tipo", "relatorio"),
                           "requer_aprovacao": bool(rotina.get("requer_aprovacao", True))})
            proxima += timedelta(days=intervalo)
    return sorted(agenda, key=lambda a: (a["data"], a["rotina"]))


class FilaAprovacoes:
    """Bandeja de entrada → saída: documento só 'sai' com aprovação humana."""

    def __init__(self):
        self._docs = {}
        self._seq = 0

    def enfileirar(self, tipo, titulo, conteudo):
        self._seq += 1
        doc = {"id": self._seq, "tipo": tipo, "titulo": titulo,
               "conteudo": conteudo, "status": "pendente"}
        self._docs[self._seq] = doc
        return dict(doc)

    def decidir(self, doc_id, aprovado):
        doc = self._docs.get(int(doc_id))
        if doc is None:
            raise KeyError(f"documento {doc_id} não existe na fila")
        if doc["status"] != "pendente":
            raise ValueError(f"documento {doc_id} já foi {doc['status']}")
        doc["status"] = "aprovado" if aprovado else "rejeitado"
        return dict(doc)

    def listar(self, status=None):
        docs = [dict(d) for d in self._docs.values()]
        return [d for d in docs if status is None or d["status"] == status]


def dados_demo():
    """Dados fictícios fixos da demo (determinística, offline)."""
    return {
        "tarefas": [
            {"titulo": "Fechar proposta comercial", "status": "concluida",
             "prazo": "2026-12-12", "responsavel": "Marina"},
            {"titulo": "Revisar contrato do fornecedor", "status": "aberta",
             "prazo": "2026-12-11", "responsavel": "Paulo"},
            {"titulo": "Enviar planilha de custos", "status": "aberta",
             "prazo": "2026-12-15", "responsavel": "Marina"},
            {"titulo": "Preparar apresentação trimestral", "status": "aberta",
             "prazo": "2026-12-19", "responsavel": "Equipe"},
            {"titulo": "Arquivar atas antigas", "status": "concluida",
             "prazo": "2026-12-10", "responsavel": "Paulo"},
            {"titulo": "Planejar férias da equipe", "status": "aberta",
             "prazo": "2026-12-28", "responsavel": "Marina"},
        ],
        "reunioes": [{
            "titulo": "Alinhamento semanal", "data": "2026-12-14",
            "participantes": ["Marina", "Paulo", "Equipe"],
            "decisoes": ["Congelar escopo até janeiro",
                         "Reunião semanal passa para terça"],
            "acoes": [
                {"texto": "Revisar contrato do fornecedor",
                 "responsavel": "Paulo", "prazo": "2026-12-11"},
                {"texto": "Enviar planilha de custos",
                 "responsavel": "Marina", "prazo": "2026-12-16"},
                {"texto": "Reservar sala do workshop",
                 "responsavel": "Equipe", "prazo": "2026-12-22"},
            ],
        }],
        "rotinas": [
            {"nome": "Relatório de segunda", "tipo": "relatorio",
             "intervalo_dias": 7, "proxima": "2026-12-15", "requer_aprovacao": True},
            {"nome": "Ata pós-reunião", "tipo": "ata",
             "intervalo_dias": 7, "proxima": "2026-12-16", "requer_aprovacao": True},
            {"nome": "Follow-ups de sexta", "tipo": "followup",
             "intervalo_dias": 7, "proxima": "2026-12-18", "requer_aprovacao": False},
        ],
    }


def demo_texto():
    dados = dados_demo()
    fila = FilaAprovacoes()
    rel = fila.enfileirar("relatorio", "Relatório da semana",
                          gerar_relatorio(dados))
    ata = fila.enfileirar("ata", "Ata — Alinhamento semanal",
                          gerar_ata(dados["reunioes"][0]))
    fila.decidir(rel["id"], aprovado=True)
    linhas = [gerar_relatorio(dados), "", gerar_ata(dados["reunioes"][0]), "",
              "FOLLOW-UPS SUGERIDOS (nada é enviado automaticamente):"]
    for f in gerar_followups(dados):
        linhas.append(f"  [{f['prazo']}] para {f['para']}: {f['mensagem']}")
    linhas += ["", "PRÓXIMAS ROTINAS (agendamento simulado, 14 dias):"]
    for a in proximas_execucoes(dados["rotinas"]):
        selo = "requer aprovação" if a["requer_aprovacao"] else "automática"
        linhas.append(f"  {a['data']} — {a['rotina']} ({a['tipo']}, {selo})")
    linhas += ["", f"FILA DE APROVAÇÕES: {len(fila.listar('aprovado'))} aprovado(s), "
                   f"{len(fila.listar('pendente'))} pendente(s) "
                   f"(ata nº {ata['id']} aguardando na bandeja de entrada)."]
    return "\n".join(linhas)


def grafico_svg():
    """Gráfico determinístico: tarefas da demo por situação."""
    r = resumo_tarefas(dados_demo()["tarefas"])
    barras = [("Concluídas", r["concluidas"], "#3e7c4f"),
              ("Atrasadas", r["atrasadas"], "#b3402e"),
              ("Vencem hoje", r["vencem_hoje"], "#d98e2b"),
              ("Próximas 7d", r["proximas_7d"], "#2e5f8a"),
              ("Abertas", r["abertas"], "#6b5b95")]
    topo = max(v for _, v, _ in barras) or 1
    partes = ['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" '
              'viewBox="0 0 640 360">',
              '<rect width="640" height="360" fill="#f3ead8"/>',
              '<text x="32" y="44" font-family="Georgia,serif" font-size="24" '
              'fill="#3a2e1f">ARA 694 · tarefas da semana (demo)</text>']
    for i, (rotulo, valor, cor) in enumerate(barras):
        y = 80 + i * 52
        largura = int(380 * valor / topo)
        partes.append(f'<text x="32" y="{y + 20}" font-family="Georgia,serif" '
                      f'font-size="16" fill="#3a2e1f">{rotulo}</text>')
        partes.append(f'<rect x="170" y="{y}" width="{largura}" height="26" '
                      f'rx="3" fill="{cor}"/>')
        partes.append(f'<text x="{180 + largura}" y="{y + 20}" '
                      f'font-family="Georgia,serif" font-size="16" '
                      f'fill="#3a2e1f">{valor}</text>')
    partes.append('<text x="32" y="344" font-family="Georgia,serif" '
                  'font-size="13" fill="#7a6a52">referência fixa: 2026-12-15 · '
                  'gerado localmente, sem rede</text></svg>')
    return "\n".join(partes) + "\n"

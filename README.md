# ARA 694 · Automações de Trabalho

![demo](assets/demo.gif)

![logo](assets/logo.svg)

> **Relatórios, atas e follow-ups sem esforço manual** — a máquina escreve, você aprova na bandeja. Família ARA 6xx · Automação & Integrações.

O ARA 694 é uma mesa de escritório local: à esquerda a **bandeja de entrada** (documentos aguardando aprovação), no meio a **máquina de escrever** que gera o texto, à direita a **bandeja de saída** com o carimbo de aprovado. Ele transforma seus dados locais de trabalho (tarefas, reuniões, rotinas em JSON) em relatório semanal, ata estruturada e sugestões de follow-up — e **nada é enviado a ninguém** sem você.

## O que faz

- **Relatório semanal**: total/concluídas/atrasadas/vencendo hoje/próximas, com percentual e lista de urgentes.
- **Ata de reunião**: decisões numeradas e ações com responsável e prazo, a partir das suas anotações.
- **Follow-ups sugeridos**: texto pronto para ações vencidas ou vencendo em até 3 dias — sugestão, nunca envio automático.
- **Agendamento simulado**: previsão de quando cada rotina rodaria nos próximos 14 dias (não agenda nada no sistema).
- **Fila de aprovações**: todo documento nasce `pendente` e só vai para a bandeja de saída com aprovação humana; decisão repetida é recusada.
- **Segredos mascarados**: `token=...`, `senha: ...` colados em textos aparecem como `••••••`.

## Exemplo conferido (demo determinística, referência 2026-12-15)

```text
$ ./bin/ara694 demo
RELATÓRIO DE TRABALHO — semana de 2026-12-15
Tarefas: 6 no total, 2 concluídas (33%), 4 abertas.
Atenção: 1 atrasada(s), 1 vencendo hoje, 1 nos próximos 7 dias.

Atrasadas e vencendo hoje:
  - [2026-12-11] Revisar contrato do fornecedor (Paulo)
  - [2026-12-15] Enviar planilha de custos (Marina)
...
FOLLOW-UPS SUGERIDOS (nada é enviado automaticamente):
  [2026-12-11] para Paulo: Olá, Paulo! Passando para acompanhar: “Revisar contrato do fornecedor” (venceu em 2026-12-11 — como está o andamento?)
...
FILA DE APROVAÇÕES: 1 aprovado(s), 1 pendente(s) (ata nº 2 aguardando na bandeja de entrada).
```

![print da mesa com bandejas](assets/print.png)

![gráfico de tarefas](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão, zero dependências).

```bash
./bin/ara694 demo                                   # demo offline
./bin/ara694 gerar exemplo/rotinas.json relatorio   # ou ata / followup
./bin/ara694 grafico assets/grafico.svg             # gráfico determinístico
./bin/ara694 serve                                  # http://127.0.0.1:6940
make check                                          # testes + diff do gráfico
```

Formato de entrada: veja [`exemplo/rotinas.json`](exemplo/rotinas.json) — chaves `tarefas`, `reunioes` e `rotinas`.

## API local (127.0.0.1:6940)

| Rota | Descrição |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara694","porta":6940}` |
| `GET /api/demo` | texto da demo + follow-ups + agenda simulada |
| `POST /api/gerar` | `{"tipo":"relatorio"\|"ata"\|"followup","dados":{...}}` → documento pendente |
| `POST /api/decidir` | `{"id":1,"aprovado":true}` → move para a bandeja de saída |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem núcleo (resumo, relatório, ata, follow-ups, agendamento, fila, máscara de segredos), determinismo da demo/gráfico e o servidor (health, demo, página, POST gerar/decidir).

## Privacidade

100% local e privado: servidor só em `127.0.0.1:6940`, sem rede externa, sem CDN, sem telemetria. Integrações externas só existiriam com URL/credencial fornecidas por você — nesta versão, nenhuma. Seus dados de trabalho não saem da máquina.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).

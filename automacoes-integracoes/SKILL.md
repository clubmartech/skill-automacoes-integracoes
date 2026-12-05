---
name: automacoes-integracoes
description: >-
  Integrações e automações: achar template de workflow antes de desenhar do zero, API e webhook,
  mover dado entre ferramentas, escolher entre iPaaS (n8n, Make, Zapier) e script, automação
  operável (dono, log, alerta, como desligar) e o que NÃO automatizar. Use para "automatiza isso",
  "n8n", "workflow", "Make", "Zapier", "webhook", "integrar X com Y", "roda todo dia",
  "sincroniza", "tem template para", "ETL", "pipeline". NÃO use para desenhar o processo
  (`operacoes-marketing`), publicar no site (`site-wordpress`) nem a régua em si
  (`crm-lifecycle`).
license: MIT
metadata:
  author: "Dionatha Rodrigues - Club Martech"
---

<!-- INTERFACE:BEGIN -->
## Interface de entrada e passagem

Consulte [o contrato desta skill](references/interface.md) quando precisar escolher contexto, formato ou encaminhar o resultado. Ele define entrada, saída, limites e relações; o método específico continua abaixo.
<!-- INTERFACE:END -->

## Antes de começar: contexto do projeto

Esta skill se adapta ao seu projeto pelo arquivo de contexto (`CONTEXTO-DO-PROJETO.md` na raiz do projeto,
ou o caminho em `CONTEXTO_PROJETO`) e por variáveis de ambiente. Campos que ela usa: `operacao.automacao`
(a ferramenta de automação em uso), `operacao.repositorio_templates` (biblioteca de templates própria, se
houver), `operacao.aprovacao`, `operacao.gerenciador_segredos`, `operacao.regras_do_projeto`,
`mercado.jurisdicao_privacidade`. Variáveis: `N8N_BASE` e `N8N_API_KEY` (só para o script de taxonomia do n8n;
sem valor padrão), `TEMPLATES_DIR` (pasta com templates de workflow).
Se o arquivo não existir ou faltar um campo necessário, pergunte ao usuário só o que faltar para a tarefa
atual e ofereça gravar no arquivo (modelo em `references/contexto-do-projeto.md`). Nunca invente valores.

# Automações e integrações — o acervo primeiro, o humano na publicação

A regra que mais economiza tempo: **o padrão que você precisa provavelmente já existe como template**. Adaptar sai muito mais barato que desenhar — e template público é código executável, então se lê antes de ativar.

## Achar antes de desenhar

1. Busque por termo no índice do acervo de templates (o seu, em `TEMPLATES_DIR`, e as galerias públicas da ferramenta que você usa); navegue a categoria; **liste os nós** que o template usa (decide se ele roda na sua instância sem instalar nada novo).
2. Três checagens antes de adaptar: nó de comunidade ou não oficial existe na sua instância? (para WhatsApp, biblioteca não oficial costuma violar os termos da plataforma oficial) · veio credencial embutida no JSON? · o workflow faz chamada externa que você não pediu?
3. Ao exportar um workflow para o acervo, confira que não foi credencial junto.

## Escolher a ferramenta

| Situação | Padrão |
| --- | --- |
| Fluxo recorrente entre ferramentas, com acervo de templates | iPaaS (n8n, Make, Zapier...); self-hosted quando o volume ou o dado sensível pedem (custo não escala por operação) |
| Conector que só existe em outro iPaaS | a exceção, justificada pelo conector |
| Transformação de dado em lote | **script**, não iPaaS |
| Conteúdo no CMS | conector MCP ou CLI do CMS |
| Consulta e agregação | view no data warehouse |

Detalhe e armadilhas em [`references/escolha-de-ipaas.md`](references/escolha-de-ipaas.md).

## Integrar API — o que mais quebra

1. **Paginação** — ignorar lê a primeira página e conclui errado.
2. **Idempotência** — reexecução precisa ser segura; sem chave, retry duplica.
3. **Backoff em 429/5xx** — retry imediato em loop é ataque ao fornecedor.
4. **Credencial fora do acervo** — variável de ambiente ou gerenciador da ferramenta, nunca arquivo sincronizado.
5. **Webhook público autenticado** — header secreto ou assinatura.
6. **Erro se classifica antes de reagir** — login, limite de taxa e bloqueio encerram a tentativa; nunca troque de conta ou de via para contornar. Tabela classe → ação: [`references/erros-de-integracao.md`](references/erros-de-integracao.md).

## Falha terminal, quarentena e reprocessamento

Para importações, webhooks ou integrações em lote, após esgotar o retry de falha transitória, separar os itens que exigem ação humana daqueles que o fluxo concluiu. Para erro permanente de dado, mandar direto à quarentena; para erro de autorização, bloquear o fluxo e encaminhar ao dono, sem reenviar. Retenha somente identificador do lote e da linha/evento, código do erro, tentativas, horário e versão do esquema; referencie o dado de origem com controle de acesso, sem despejar payload pessoal ou credenciais no log.

Na reexecução autorizada, mostre a prévia e o intervalo de itens afetados; revalide, preserve a chave de idempotência no destino, processe só os itens selecionados e anexe um novo evento ao histórico. Teste duplicata, êxito parcial, falha transitória, erro definitivo e duas reexecuções do mesmo lote: nenhum item confirmado pode ser gravado uma segunda vez. Trate planilha ou webhook como entrada, sem exigir broker: tabela de quarentena ou fila do stack existente basta até haver volume ou isolamento que justifiquem mensageria dedicada.

## O que NÃO automatizar

- **Quando a publicação é a ação.** Publicar em nome da marca fica com o humano (ou com quem `operacao.aprovacao` indicar); não vira agendamento.
- **Quando o volume não justifica.** Três vezes por mês à mão custa menos que manter fluxo.
- **Quando a regra ainda muda toda semana.** Automatizar processo instável congela o erro — documente primeiro.
- **Quando ninguém vai monitorar.** Automação sem dono falha em silêncio.
- **Quando o erro é caro e irreversível.** Apagar, enviar a terceiro, gastar. Dado pessoal de terceiros em fluxo também exige a base legal da sua jurisdição (`mercado.jurisdicao_privacidade`): ver `governanca-e-privacidade`.

Automação agendada só para **leitura e preparo**: coletar, resumir, comparar, montar rascunho.

## Automação escrita direito

Nome no padrão `ÁREA-NN · Assunto · Ação` ([taxonomia](references/taxonomia-n8n.md), sugerida; adote a sua e mantenha-a) · dono declarado (papel) · log datado · alerta em falha para uma pessoa · dry-run → 1 item → 5–10 → lote · documento de uma página com gatilho, passos, o que fazer quando dá errado e **como desligar** (a linha que mais falta).

## Referências

| Se a pergunta é… | Abra |
| --- | --- |
| qual iPaaS, vale migrar, custo por volume | [`references/escolha-de-ipaas.md`](references/escolha-de-ipaas.md) |
| a API, CLI ou navegador devolveu erro; como tratar erro no fluxo ou no lote | [`references/erros-de-integracao.md`](references/erros-de-integracao.md) |
| como montar e buscar o seu acervo de templates, campos de contexto, ficha da instância e das conexões | [`references/contexto-do-projeto.md`](references/contexto-do-projeto.md) |
| como nomear fluxo, nó, etiqueta, webhook e credencial (padrão sugerido, escrito para n8n e adaptável a Make/Zapier); checar ou renomear em lote no n8n | [`references/taxonomia-n8n.md`](references/taxonomia-n8n.md) · [`scripts/n8n_taxonomia.py`](scripts/n8n_taxonomia.py) |

## Conecta com

| Quando o trabalho for… | Vá para |
| --- | --- |
| Documentar o processo antes de automatizar | [`operacoes-marketing`](../operacoes-marketing/SKILL.md) |
| Publicar ou editar conteúdo no site | [`site-wordpress`](../site-wordpress/SKILL.md) |
| Régua de relacionamento e disparo | [`crm-lifecycle`](../crm-lifecycle/SKILL.md) |
| Fluxo de WhatsApp ou chatbot | [`marketing-conversacional`](../marketing-conversacional/SKILL.md) |
| Workflow com LLM, agente ou RAG | [`ia-aplicada`](../ia-aplicada/SKILL.md) |
| Mover ou agregar dado | [`dados-e-metricas`](../dados-e-metricas/SKILL.md) |
| Escolher a ferramenta de integração | [`stack-martech`](../stack-martech/SKILL.md) |
| Credencial, acesso, risco do webhook | [`governanca-e-privacidade`](../governanca-e-privacidade/SKILL.md) |
| Runbook completo de exemplo | [`noticias-automacao`](../noticias-automacao/SKILL.md) |

Skill da suíte não instalada? Siga o método desta e avise o usuário de qual apoio ficou de fora.

## Guard-rails

Ler, buscar template, desenhar, importar workflow **desativado**: livre. Ativar workflow, criar webhook público, conectar credencial de produção, rodar lote que escreve em sistema externo: pergunte uma vez antes — diga o que muda e como reverter.

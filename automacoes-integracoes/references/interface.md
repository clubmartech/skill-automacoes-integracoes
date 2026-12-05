# Interface — automacoes-integracoes

**Quando entra:** Integrações e automações: achar template de workflow antes de desenhar do zero, API e webhook, mover dado entre ferramentas, escolher entre iPaaS (n8n, Make, Zapier) e script, automação operável (dono, log, alerta, como desligar) e o que NÃO automatizar. Use para "automatiza isso", "n8n", "workflow", "Make", "Zapier", "webhook", "integrar X com Y", "roda todo dia", "sincroniza", "tem template para", "ETL", "pipeline". NÃO use para desenhar o processo (`operacoes-marketing`), publicar no site (`site-wordpress`) nem a régua em si (`crm-lifecycle`).

**Recebe:** processo estável, eventos, sistemas e permissões

**Entrega:** contrato de integração com estado, falhas e verificação

**Fronteira:** Aplica o método transferível. Contexto específico vem das referências; uma peça de canal usa a skill de produção do canal, quando houver. Não reabre decisões nem amplia a autorização.

## Componentes de contexto

Os caminhos abaixo são relativos à pasta desta skill (as skills da suíte ficam lado a lado na pasta de skills); se a skill citada não estiver instalada, siga sem ela. Abra somente o componente necessário ao pedido. A instrução atual do usuário e as permissões do ambiente prevalecem sobre estes contratos.

- **Contrato comum** — `../roteador-de-skills/references/interfaces/contrato.md`. Para preservar objetivo, autorização, fontes e passagem de trabalho.
- **Interlocutor** — `../roteador-de-skills/references/interfaces/interlocutor.md`. Ao conversar com o usuário ou distinguir interlocutor de autor da peça.
- **Ambiente e ferramentas** — `../roteador-de-skills/references/interfaces/ambiente.md`. Antes de escolher conector, CLI, configuração ou agendador.
- **Formatos e documentos** — `../roteador-de-skills/references/interfaces/formatos.md`. Ao escolher o artefato, o canal e o executor de documento ou peça.
- **Evidência de mercado e decisão** — `../roteador-de-skills/references/interfaces/mercado.md`. Quando conteúdo, planejamento, análise ou sistema depender de mercado, comportamento, oferta ou delegação de tarefas; dispensar pesquisa em tarefa simples.

## Relações

- **Se o trabalho for recorrente → engenharia-de-loop** (`propria:engenharia-de-loop`). Entregue: contrato de integração com estado, falhas e verificação; decisões, fontes, restrições e pendências preservadas. Localização: `../engenharia-de-loop/SKILL.md`.
- **Se a decisão depender de medida ou comparação → dados-e-metricas** (`propria:dados-e-metricas`). Entregue: contrato de integração com estado, falhas e verificação; decisões, fontes, restrições e pendências preservadas. Localização: `../dados-e-metricas/SKILL.md`.

## Passagem e verificação

Passe objetivo, fatos com fonte, decisões já tomadas, artefatos, restrições e pendências. Reutilize o briefing; pergunte somente o que ainda muda materialmente a execução. Encaminhamento não é autorização para delegar a outro agente, publicar, enviar, gastar ou alterar outro sistema.

Conferir comportamento real, compatibilidade, referências e efeitos externos; não declarar execução pela existência de instrução.

A skill seguinte preserva a distinção entre fato, hipótese, exemplo e proposta. Memória pessoal, voz assinada e fatos do negócio permanecem nas respectivas fontes.

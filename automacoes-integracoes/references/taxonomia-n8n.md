# Taxonomia dos fluxos de automação (escrita para n8n)

> Padrão **sugerido** de nomes para fluxos, nós, etiquetas, webhooks e credenciais de uma instância de iPaaS. Está escrito para o n8n (que tem etiquetas e API), mas fluxo, nó, webhook e credencial existem em Make e Zapier: adapte o vocabulário. Adote este padrão ou o seu, mas escolha um e mantenha. Ferramenta: [`../scripts/n8n_taxonomia.py`](../scripts/n8n_taxonomia.py) (precisa de `N8N_BASE` e `N8N_API_KEY`; as áreas se trocam em `N8N_AREAS`).

**Por que existe:** o nome é o que aparece no alerta de erro, na lista da ferramenta, no log e na conversa com a IA. Nome vago ("Webhook", "Code1", "Decide") obriga a abrir o fluxo para entender o que quebrou. Com o código `ATD-01` no nome, o alerta, a documentação e o pedido "corrige o ATD-01" apontam para a mesma coisa.

## 1. Fluxo

```
ÁREA-NN · Assunto · Ação
ATD-01 · Rede social → Helpdesk · Resposta privada a comentários
```

| Parte | Regra |
| --- | --- |
| `ÁREA` | três letras da tabela abaixo |
| `NN` | sequencial por área, dois dígitos, **nunca reaproveitado** (fluxo apagado deixa o número vago) |
| `Assunto` | sistema principal, ou `Origem → Destino` quando o fluxo move dado entre sistemas |
| `Ação` | o que entrega, em linguagem de negócio, com inicial maiúscula; frequência só quando faz parte da entrega ("Resumo diário") |
| separador | ` · ` (ponto médio com espaços) — o verificador conta exatamente dois |

| Código | Área | Etiqueta |
| --- | --- | --- |
| `ATD` | atendimento (helpdesk, DMs, comentários) | `area:atendimento` |
| `VND` | vendas e leads (captação, CRM) | `area:vendas` |
| `MKT` | marketing e mídia (UTM, campanhas, anúncios, redes) | `area:marketing` |
| `CNT` | conteúdo e editorial (site, notícias, radar) | `area:conteudo` |
| `DAD` | dados e relatórios (analytics, data warehouse, planilhas) | `area:dados` |
| `INF` | infraestrutura e monitoramento (erros, backups, alertas) | `area:infra` |
| `UTL` | sub-fluxo reutilizável chamado por outros | `area:utilitario` |
| `TST` | teste e rascunho — nunca ativo em produção | `area:teste` |

## 2. Etiquetas (tags do n8n)

Formato `faceta:valor`, minúsculas, sem acento. Todo fluxo tem **exatamente uma** de `area`, `gatilho` e `estado`; `sistema` pode repetir.

| Faceta | Valores |
| --- | --- |
| `area:` | atendimento · vendas · marketing · conteudo · dados · infra · utilitario · teste |
| `gatilho:` | webhook · agenda · erro · subfluxo · manual · evento |
| `estado:` | producao · rascunho · pausado · descontinuado |
| `sistema:` | helpdesk · rede-social · cms · crawler · llm · avisos · banco-de-dados · crm · … (nome curto do sistema que o fluxo toca) |
| marcador | `usa-ia` quando um modelo de linguagem participa |

`estado` é o ciclo de vida, não o botão "ativo": sub-fluxo `UTL` fica inativo no n8n e mesmo assim é `estado:producao`.

## 3. Nós

Português, frase curta (até 40 caracteres), inicial maiúscula, sem emoji, único no fluxo.

| Tipo de nó | Forma | Exemplo |
| --- | --- | --- |
| gatilho (webhook, agenda, erro, sub-fluxo) | `Quando …` | `Quando chega lead (webhook)` · `Quando dá 8h (todo dia)` · `Quando um fluxo falha` |
| decisão (If, Switch, Filter) | pergunta com `?` | `Contato existe?` · `Rascunho gerado?` |
| chamada externa (HTTP, Postgres, MySQL, e-mail) | verbo + objeto + `(Sistema)` | `Busca contato (Helpdesk)` · `Envia DM com botão (Instagram)` · `Busca conversa (Postgres do helpdesk)` |
| transformação (Code, Set) | verbo no presente + objeto | `Normaliza lead` · `Monta pedido para a IA` |
| valor que a pessoa edita no n8n | `Config · …` | `Config · mensagem (edite aqui)` · `Config · voz da marca` |
| chamada de sub-fluxo | `Chama CÓDIGO · ação` | `Chama UTL-01 · Raspar página` |
| espera | `Espera …` | `Espera o Chatwoot registrar` |
| anotação (sticky) | `Nota · …` | `Nota · como desligar` |

Verbos preferidos: Busca, Lê, Cria, Atualiza, Grava, Envia, Avisa, Etiqueta, Monta, Normaliza, Filtra, Decide, Unifica, Devolve, Registra, Gera, Resume. Nomes padrão do n8n (`HTTP Request`, `Code1`, `If`, `Edit Fields`) são recusados pelo verificador.

**Renomear nó quebra referência.** Expressões `$('Nome')`, `$node["Nome"]` e `$items("Nome")` não se atualizam pela API. Renomeie sempre pelo `n8n_taxonomia.py aplicar`, que reescreve parâmetros, conexões e pinData, faz backup e confere; ou pela tela da ferramenta, que também propaga.

## 4. Webhook, credencial e arquivos

| Objeto | Padrão | Exemplo |
| --- | --- | --- |
| caminho de webhook | kebab-case `assunto-acao`, com sufixo aleatório quando não houver autenticação por cabeçalho | `leads-do-site` · `helpdesk-ia-<aleatório>` |
| credencial | `Sistema · finalidade (tipo)` | `Helpdesk · leitura de conversas (Postgres)` |
| tabela de dados | substantivo no plural | `Materiais por comentário` |
| exportação JSON | `area-nn-assunto-acao.json`, sem credencial embutida | `atd-01-resposta-privada-comentarios.json` |
| script gerador de fluxos | `n8n-<assunto>.py` no repositório de automações | `n8n-comentarios.py` |

Caminho de webhook **não se renomeia** depois de publicado: os sistemas que o chamam (redes sociais, CMS, helpdesk, plataforma de pagamento) guardam a URL. Os caminhos já publicados ficam como estão.

Credenciais existentes mantêm o nome: scripts geradores as procuram pelo nome e criariam duplicata. Credencial nova segue o padrão.

## 5. Inventário (modelo)

Mantenha uma tabela viva dos fluxos do projeto, uma linha por fluxo, atualizada no mesmo dia em que o fluxo muda. O número de um fluxo apagado ou arquivado **não é reaproveitado**.

| ID na ferramenta | Fluxo | Etiquetas (gatilho · estado · sistemas) |
| --- | --- | --- |
| `<id>` | ATD-01 · Rede social → Helpdesk · Resposta privada a comentários | webhook · producao · rede-social, helpdesk, avisos |
| `<id>` | INF-01 · Ferramenta de automação → E-mail · Alerta de erro nos fluxos | erro · producao · avisos |
| `<id>` | UTL-01 · Crawler · Raspar página | subfluxo · producao · crawler |

Registre também os **próximos números livres** por área (ex.: ATD-02, VND-01, UTL-02) e onde está o mapa antigo → novo e o backup de qualquer renomeação em lote.

## 6. Rotina

```bash
export N8N_BASE="https://n8n.exemplo.com/api/v1"   # sem valor padrão; a chave vem de N8N_API_KEY ou N8N_API_KEY_FILE
cd <pasta-da-skill>/scripts
python3 n8n_taxonomia.py checar                        # 0 problema = conforme
python3 n8n_taxonomia.py aplicar mapa.json             # simulação
python3 n8n_taxonomia.py aplicar mapa.json --executar  # backup + grava + reativa + confere
python3 n8n_taxonomia.py desfazer <pasta-de-backup>/<carimbo>
```

Rode de qualquer máquina que alcance a API (a do servidor ou a sua, por VPN/túnel). O backup vai para `N8N_TAXONOMIA_BACKUPS` (padrão `./n8n-taxonomia-backups`).

Fluxo novo: escolha o próximo código livre, nomeie os nós pela tabela do §3, aplique as etiquetas, rode `checar` antes de ativar e acrescente a linha no inventário (§5).

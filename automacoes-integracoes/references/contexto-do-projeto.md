# Contexto do projeto — automações e integrações

A `SKILL.md` descreve o método. Esta referência traz os campos de contexto, como montar e buscar o **seu**
acervo de templates e como registrar a instância e as conexões. Nunca invente valores: se faltar, pergunte.

## Campos e variáveis

| Campo / variável | Para que serve | Exemplo neutro | Obrigatório? |
| --- | --- | --- | --- |
| `operacao.automacao` | ferramenta de automação padrão | n8n self-hosted, Make, Zapier | sim para escolher ferramenta |
| `operacao.repositorio_templates` / `TEMPLATES_DIR` | pasta com templates de workflow (JSON) e o índice deles | `~/templates-workflow/` | não |
| `operacao.aprovacao` | quem autoriza ativar workflow e conectar credencial | responsável de operações | recomendado |
| `operacao.gerenciador_segredos` | onde as credenciais moram | gerenciador de senhas, cofre da própria ferramenta | sim ao conectar credencial |
| `operacao.regras_do_projeto` | guardrails que vencem a skill | `REGRAS.md` | não |
| `mercado.jurisdicao_privacidade` | lei que governa dado pessoal no fluxo | LGPD, GDPR, CCPA/CPRA | quando houver dado pessoal |
| `N8N_BASE` | URL da API do n8n, **sem valor padrão** | `https://n8n.exemplo.com/api/v1` | só para `n8n_taxonomia.py` |
| `N8N_API_KEY` (ou `N8N_API_KEY_FILE`) | chave da API do n8n; segredo | — | só para `n8n_taxonomia.py` |
| `N8N_TAXONOMIA_BACKUPS` | pasta dos backups do script | `./n8n-taxonomia-backups` | não |
| `N8N_AREAS` | JSON com as áreas do padrão de nomes | `{"ATD":"atendimento","VND":"vendas"}` | não (padrão embutido) |

## Achar o template antes de desenhar

Fontes, da mais próxima para a mais ampla: (1) o seu acervo de templates; (2) a galeria oficial da ferramenta
(n8n workflows library, Make templates, Zapier templates); (3) repositórios públicos de workflows. Em qualquer
um, o ganho é adaptar em vez de desenhar.

**Monte o seu acervo** em `TEMPLATES_DIR` com: uma pasta por categoria (ex.: IA/Agentes, IA/RAG, Marketing/Redes
sociais, Marketing/SEO, Vendas/CRM, Vendas/WhatsApp, Automação/Integração de dados, Automação/Webhooks e
formulários), um `INDICE.md` (lista por categoria: título, nós principais, origem e data) e um `ESTRUTURA.md`
curto dizendo como a pasta é organizada. Sem índice, o acervo vira pasta de JSON que ninguém acha.

Busca (o índice pode ser grande; não abra inteiro):

```bash
T="${TEMPLATES_DIR:?defina TEMPLATES_DIR}"
grep -in "wordpress\|whatsapp\|sheets" "$T/INDICE.md" | head -20     # por termo no título
ls "$T/IA/Agentes" | head -20                                         # navegar a categoria
python3 - "$T" <<'PY'
import json, glob, collections, sys
# quais NÓS um template usa — decide se ele serve sem instalar nada novo
for f in sorted(glob.glob(sys.argv[1] + "/IA/RAG/*.json"))[:5]:
    try: w = json.load(open(f, encoding='utf-8', errors='replace'))
    except Exception: continue
    nos = collections.Counter(n.get('type','?').replace('n8n-nodes-base.','') for n in w.get('nodes',[]))
    print(f.split('/')[-1][:60], '→', dict(nos.most_common(8)))
PY
```

Antes de adaptar um template, três checagens:

1. **Que nós ele usa?** Nó de comunidade ou não oficial pode não existir na sua instância — e no caso de WhatsApp, biblioteca não oficial costuma violar os termos da plataforma oficial ([`marketing-conversacional`](../../marketing-conversacional/SKILL.md)).
2. **Veio credencial embutida?** JSON de terceiro às vezes traz `id` de credencial ou token. Confira antes de importar; nunca comite segredo de volta no repositório.
3. **Workflow é código executável.** Leia os nós antes de ativar. Template público pode fazer chamada externa que você não pediu.

## Ficha da instância e das conexões

Mantenha uma ficha curta (no acervo do projeto, nunca com segredo): URL da instância (a de `N8N_BASE`, sem a chave),
quem administra, onde roda (nuvem do fornecedor ou servidor próprio), política de backup do banco da ferramenta,
lista de credenciais por **nome e finalidade** (sem valores), webhooks públicos em uso e o padrão de nomes adotado
([taxonomia](taxonomia-n8n.md)).

## Apoio externo

As skills `tech-api-integration` (tipos de autenticação, backoff exponencial, idempotência, rate limit) e
`tech-data-pipeline` (ETL) aprofundam este método quando instaladas; sem elas, os passos da `SKILL.md` e de
[`erros-de-integracao.md`](erros-de-integracao.md) bastam para o essencial.

## Quarentena e reprocessamento

Planilha e webhook são a entrada típica do fluxo de falha terminal descrito na `SKILL.md`: uma tabela de
quarentena ou a fila do stack existente basta, sem broker dedicado, até haver volume ou isolamento que
justifiquem mensageria. Formato de referência: projetos públicos de "processador de planilhas" com
quarentena e reprocessamento idempotente.

## Comportamento sem os campos

- **Sem `operacao.automacao`:** pergunte qual ferramenta o projeto usa antes de desenhar; se não houver, use a matriz de [`escolha-de-ipaas.md`](escolha-de-ipaas.md).
- **Sem acervo de templates:** use as galerias públicas e proponha criar o índice do acervo próprio quando surgir o segundo template reaproveitado.
- **Sem `operacao.aprovacao`:** trate o usuário que pediu como aprovador de cada ativação e deixe tudo importado **desativado**.

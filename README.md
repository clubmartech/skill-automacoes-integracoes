# automacoes-integracoes

> Skill para agentes de IA (Claude Code, Codex, Antigravity e outros que leem `SKILL.md`) · grupo **Dados e operação**
> Autor: **Dionatha Rodrigues - Club Martech** · licença MIT

Integrações e automações: achar template de workflow antes de desenhar do zero, API e webhook, mover dado entre ferramentas, escolher entre iPaaS (n8n, Make, Zapier) e script, automação operável (dono, log, alerta, como desligar) e o que NÃO automatizar.

**Quando usar.** Use para "automatiza isso", "n8n", "workflow", "Make", "Zapier", "webhook", "integrar X com Y", "roda todo dia", "sincroniza", "tem template para", "ETL", "pipeline".

**Quando não usar.** NÃO use para desenhar o processo (`operacoes-marketing`), publicar no site (`site-wordpress`) nem a régua em si (`crm-lifecycle`).

Funciona para qualquer empresa, nicho, mercado e país: o que é do seu negócio vem da configuração abaixo,
não do texto da skill.

## Como usar

1. Diga quais sistemas precisam trocar dado e em que sentido (origem, destino, gatilho).
2. Peça primeiro a busca de template ou rota pronta; só depois o desenho do zero.
3. Teste com dado real de um caso e confira o tratamento de erro e de repetição antes de ligar.

## Exemplo

**Pedido ao agente:**

> Quando um pedido é pago na loja, quero criar o contato no CRM e avisar a equipe no chat, sem duplicar se o webhook chegar duas vezes.

**O que você recebe:**

Desenho do fluxo: webhook, validação de assinatura, chave de idempotência (id do pedido), upsert no CRM, mensagem no chat, ramo de erro com nova tentativa e alerta. Comparativo curto entre fazer em iPaaS ou em script e a escolha recomendada para o volume informado.

**Script da skill, para conferir instalação e opções** — rode dentro da pasta da skill (`automacoes-integracoes/` neste repositório ou `~/.claude/skills/automacoes-integracoes/` depois de instalar):

```bash
python3 scripts/n8n_taxonomia.py --help
```

## O que vem no repositório

```
SKILL.md
references/
  contexto-do-projeto.md
  erros-de-integracao.md
  escolha-de-ipaas.md
  interface.md
  taxonomia-n8n.md
scripts/
  n8n_taxonomia.py
```

## Configuração

## Contexto do projeto

A skill se adapta ao seu negócio, mercado e país pelo arquivo `CONTEXTO-DO-PROJETO.md` na raiz do projeto
(ou o caminho em `CONTEXTO_PROJETO`). O modelo completo vem neste repositório
(`CONTEXTO-DO-PROJETO.modelo.md`); a skill lê só os campos abaixo. Se faltar algum, o agente pergunta só o que
a tarefa precisa e oferece gravar — nunca inventa.

| Campo | O que é / exemplo |
| --- | --- |
| `operacao.automacao` | ex.: n8n, Make, Zapier |
| `operacao.repositorio_templates` | ver `references/contexto-do-projeto.md` da skill |
| `operacao.aprovacao` | quem aprova antes de publicar |
| `operacao.gerenciador_segredos` | ver `references/contexto-do-projeto.md` da skill |
| `operacao.regras_do_projeto` | arquivo de regras/guardrails do projeto, se houver |
| `mercado.jurisdicao_privacidade` | ex.: LGPD, GDPR, CCPA/CPRA, nenhuma específica |

Detalhes, exemplos e o que acontece sem cada campo: `references/contexto-do-projeto.md` dentro da skill.

### Variáveis de ambiente

| Variável | Obrigatória | Segredo | Para que serve | Como preencher |
| --- | --- | --- | --- | --- |
| `N8N_API_KEY` | sim | sim | chave da API | ou N8N_API_KEY_FILE |
| `N8N_API_KEY_FILE` | não | não | arquivo com a chave | alternativa Ex.: `~/.n8n-key`. |
| `N8N_AREAS` | não | não | JSON das áreas do padrão de nomes | padrão embutido Ex.: `{"ATD":"atendimento"}`. |
| `N8N_BASE` | sim | não | URL da API do n8n | sem padrão; erro claro se faltar Ex.: `https://n8n.exemplo.com/api/v1`. |
| `N8N_TAXONOMIA_BACKUPS` | não | não | pasta de backups | padrão relativo Ex.: `./n8n-taxonomia-backups`. |
| `TEMPLATES_DIR` | não | não | pasta de templates de workflow | busca de templates Ex.: `~/templates-workflow`. |

## Requisitos

**Programas de linha de comando**

- `node` — Node 20+ (`brew install node`)

**Python 3.10+** — os scripts usam só a biblioteca padrão.

## Instalação

```bash
gh repo clone clubmartech/skill-automacoes-integracoes
cd skill-automacoes-integracoes
./instalar.sh                                  # Claude Code, para você (~/.claude/skills)
./instalar.sh claude --projeto ~/meu-projeto   # só num projeto (recomendado: já prepara o contexto)
```

Outros agentes: `./instalar.sh codex` (`~/.agents/skills`), `./instalar.sh antigravity`
(`~/.antigravity/skills`) ou `./instalar.sh todos`. Qualquer agente que leia `SKILL.md` com frontmatter
`name` + `description` funciona: copie a pasta da skill para onde ele procura skills.

Versão já instalada é guardada ao lado como `.<nome>.antes-<data>`; nada é apagado.

Com `--projeto`, o instalador também cria no projeto o `CONTEXTO-DO-PROJETO.md` (a partir do modelo) e o
`marca.json` (a partir do exemplo), **só se ainda não existirem**. Preencha os dois com os dados do seu negócio.

Em terminal interativo, o `instalar.sh` pergunta cada variável do `.env.example` e grava em
`~/.config/skills/skills.env` (permissão 600); as chaves de API que os scripts sabem ler do Keychain do macOS
podem ir para lá. Para carregar as variáveis em todo terminal:

```bash
echo '[ -f "$HOME/.config/skills/skills.env" ] && source "$HOME/.config/skills/skills.env"' >> ~/.zshrc
```

Prefere à mão? `cp .env.example .env`, preencha e rode `set -a; source .env; set +a` antes dos scripts.

Depois, abra uma sessão nova do agente.

## Como conferir

1. Abra uma sessão nova e peça algo que case com "Quando usar".
2. O agente deve carregar a skill `automacoes-integracoes` (no Claude Code, `/skills` lista as instaladas).
3. Rode um script com `--help` para conferir dependências e variáveis antes do uso real.

## Skills relacionadas

Da mesma suíte (cada uma tem repositório próprio e todas estão em [`Skills`](https://github.com/clubmartech/Skills)). Sem elas, esta skill funciona e só não encaminha:

- [`crm-lifecycle`](https://github.com/clubmartech/skill-crm-lifecycle)
- [`dados-e-metricas`](https://github.com/clubmartech/skill-dados-e-metricas)
- [`engenharia-de-loop`](https://github.com/clubmartech/skill-engenharia-de-loop)
- [`governanca-e-privacidade`](https://github.com/clubmartech/skill-governanca-e-privacidade)
- [`ia-aplicada`](https://github.com/clubmartech/skill-ia-aplicada)
- [`marketing-conversacional`](https://github.com/clubmartech/skill-marketing-conversacional)
- [`noticias-automacao`](https://github.com/clubmartech/skill-noticias-automacao)
- [`operacoes-marketing`](https://github.com/clubmartech/skill-operacoes-marketing)
- [`roteador-de-skills`](https://github.com/clubmartech/skill-roteador-de-skills)
- [`site-wordpress`](https://github.com/clubmartech/skill-site-wordpress)
- [`stack-martech`](https://github.com/clubmartech/skill-stack-martech)

---

**Autor:** Dionatha Rodrigues - Club Martech · [clubmartech.com.br](https://clubmartech.com.br) · Licença [MIT](LICENSE): use, adapte e redistribua mantendo o aviso de copyright.

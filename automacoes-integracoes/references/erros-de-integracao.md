# Erro de integração → o que fazer

Referência da skill `automacoes-integracoes`. Abra quando uma API, CLI, MCP, webhook ou navegador automatizado devolver erro no meio de uma tarefa ou de um lote, e antes de escrever o tratamento de erro de um fluxo.

O erro que isto evita: tratar toda falha do mesmo jeito, ou seja, tentar de novo. Tentar de novo resolve um tipo de erro e piora os outros. Insistir num limite de taxa vira bloqueio, e trocar de conta para fugir de uma verificação pode derrubar a conta.

## Classifique antes de reagir

| Classe | Sintoma típico | O que fazer | O que nunca fazer |
| --- | --- | --- | --- |
| **Falta configurar** | dependência ausente, chave não informada, credencial vazia | dizer ao usuário o que falta e quem fornece; credencial entra pelo gerenciador de segredos, nunca pela conversa | inventar valor, colar segredo em arquivo sincronizado |
| **Precisa de login** | 401, sessão expirada, redirecionamento para a página de entrada | guardar os resultados já obtidos e avisar que o login é necessário; o login é feito pela pessoa, na página oficial | logar pela pessoa, pedir senha, copiar cookie de outro navegador |
| **Limite de taxa** | 429, "rate limit", `Retry-After` | parar e esperar o tempo indicado; reduzir a concorrência do lote ([ritmo padrão](#ritmo-padrão)) | repetir em seguida, trocar de via ou de conta para contornar |
| **Bloqueio ou verificação** | captcha, checagem de risco, conta sinalizada | parar a tarefa; quem resolve é a pessoa, na página oficial | trocar de conta, de navegador ou de via; usar navegador que disfarça automação |
| **Fornecedor quebrado** | 5xx persistente, página mudou de estrutura, resposta em formato inesperado | dizer qual serviço está indisponível e o sintoma literal; atualizar a ferramenta só se o erro apontar versão velha e com o aval do usuário | tentar em loop, atualizar dependência sem perguntar |
| **Tempo esgotado** | timeout | conferir em que etapa parou e o estado do serviço antes de tentar de novo, uma vez | reabrir janelas ou processos em loop |
| **Ocupado** | fila cheia, recurso em uso por outra sessão | tentar mais tarde ou depois que o outro uso terminar | fechar o processo de outra pessoa ou sessão |
| **Não existe** | 404, ID sem resultado | conferir link, ID e ambiente (produção × teste) | concluir que o conteúdo foi apagado sem conferir |
| **Entrada errada** | 400, parâmetro inválido | ler a ajuda da ferramenta e corrigir a chamada | mandar variações às cegas |

## Regras que valem para todas as classes

1. **Uma falha não apaga o que já deu certo.** Entregue o parcial e diga o que faltou. No registro de pesquisa, a fonte fica `parcial` ou `falhou`, nunca "nada encontrado".
2. **Login, limite de taxa, bloqueio e ocupado encerram a tentativa.** Não há segunda via para contornar: o próximo passo é da pessoa ou do relógio.
3. **Falha numa máquina ou numa rede não prova que a plataforma exige login.** Confira o sintoma antes de pedir login a alguém.
4. **Mensagem de sucesso não prova gravação.** Depois de escrever, releia o estado real.
5. **No lote, a classe decide se o lote continua.** Entrada errada ou não existe pula o item e segue. Limite de taxa pausa o lote inteiro. Bloqueio, login ou fornecedor quebrado param o lote e mandam o relatório.
6. **Relate com o sintoma literal**: código, mensagem, etapa e item. "Deu erro" não deixa ninguém destravar.

## Ritmo padrão

Ritmo é o que evita a maior parte dos limites de taxa e bloqueios. Vale quando a ferramenta ou a documentação da plataforma não define outro, e conta todos os agentes e sessões que usam a mesma plataforma ao mesmo tempo, não só os da tarefa atual:

- **até 2 chamadas simultâneas por plataforma e 4 no total**; o que passar disso espera na fila;
- **pelo menos 10 s entre duas buscas na mesma plataforma**; leitura de item já encontrado pode seguir mais rápido, dentro do teto de simultâneas;
- **com sessão autenticada, uma chamada por vez**, porque o bloqueio cai sobre a conta;
- **erro de autenticação em sequência também para o lote**: três 401 ou 403 seguidos na mesma plataforma encerram a rodada. Repetir credencial errada pode bloquear o IP inteiro, e não só a chave.

Fila que espera mais de 2 minutos é **ocupado**: encerre a tentativa e relate, sem abrir outra via.

## No fluxo automatizado

Cada classe vira um ramo do tratamento de erro: retry com backoff só para limite de taxa, tempo esgotado e 5xx passageiro, com teto de tentativas. Login, bloqueio e falta de configuração vão direto para o alerta da pessoa responsável, sem retry. O alerta leva a classe, o sintoma literal e como desligar o fluxo.

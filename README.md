# Skills pessoais para o Codex

Quatro comandos em português para localizar o trabalho, concluir uma tarefa, revisar PRs e conferir entregas. Cada comando orienta o Codex durante a conversa. Nenhum instala agendamentos.

| Comando | Exemplo de pedido | Permissões da chamada explícita |
|---|---|---|
| [$mapear-worktrees](skills/mapear-worktrees/SKILL.md) | `$mapear-worktrees Onde está a branch da importação?` | Só leitura local |
| [$continuar-desenvolvimento](skills/continuar-desenvolvimento/SKILL.md) | `$continuar-desenvolvimento Termine o filtro e rode os testes.` | Alterações, commits, push, abertura de PR e Jira conforme acordos do projeto |
| [$revisar-prs-abertos](skills/revisar-prs-abertos/SKILL.md) | `$revisar-prs-abertos Revise só meus PRs deste repositório.` | Comentários e merge dos PRs elegíveis no escopo |
| [$preparar-aceite](skills/preparar-aceite/SKILL.md) | `$preparar-aceite O que ainda preciso validar nesta entrega?` | Consulta local e aos serviços identificados, relatório no chat |

A seleção automática fica habilitada. Ela por si só não autoriza escritas. Para simular uma revisão, acrescente “somente leitura, sem comentar nem integrar”. O Codex precisa de acesso ao provedor para conferir requisitos e publicar. As regras do repositório e as decisões pendentes continuam valendo. O acordo pessoal de Jira depende do guia local do dono. Em outros ambientes, combine o fluxo antes de gravar.

## Instalação no Windows

Em PowerShell 7, a partir deste clone, confira os destinos e instale.

```powershell
./scripts/instalar.ps1 -WhatIf
./scripts/instalar.ps1
```

Cada pasta em `$HOME/.agents/skills` é uma junção para a fonte em `skills/`. Mantenha o clone no mesmo caminho. Uma atualização local passa a valer para todas as conversas que recarregarem a skill. O instalador recusa conflitos. Para desinstalar, confira o tipo e o destino e remova apenas a junção correspondente, preservando a fonte.

Digite `$` no Codex e escolha o comando. Se a lista não atualizar, reinicie o Codex. Consulte a [documentação de skills](https://developers.openai.com/codex/skills/).

## Verificação

Execute `./tests/instalacao.ps1` para testar em diretório temporário. Depois da instalação, execute `py tests/descoberta.py` com Python 3 e Codex CLI no PATH. O teste consulta o catálogo local do app-server e compara os arquivos com a fonte. Ele não inicia uma conversa. Consulte [cenários de decisão](tests/cenarios.md) para a avaliação comportamental.

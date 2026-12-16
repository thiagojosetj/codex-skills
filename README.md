# Skills pessoais para o Codex

Dez comandos em português para desenvolver projetos com menos interrupções. No chat do projeto, digite `$continuar-desenvolvimento` para começar pela tarefa ativa e avançar pela fila autorizada.

O Codex decide os detalhes técnicos, verifica o resultado e segue para outra tarefa independente se houver bloqueio. Ao terminar, reúne apenas o que ainda exige intervenção humana. Para limitar a execução, especifique, por exemplo, `$continuar-desenvolvimento resolva somente o filtro de datas`. As skills atuam durante a conversa e não instalam agendamentos.

## Comandos e efeitos

| Comando | Exemplo de pedido | Permissões da chamada explícita |
|---|---|---|
| [$continuar-desenvolvimento](skills/continuar-desenvolvimento/SKILL.md) | Avance pela fila, valide e entregue. | Edita, testa, faz commits, push, abertura de PR e atualizações do Jira conforme o fluxo autorizado |
| [$mapear-worktrees](skills/mapear-worktrees/SKILL.md) | Onde está a importação e quais branches já entraram na base? | Leitura de referências e arquivos locais |
| [$passar-chat](skills/passar-chat/SKILL.md) | Transfira esta tarefa para outro chat no projeto. | Atualiza a retomada e cria ou reutiliza um sucessor quando autorizado. Arquivamento requer autorização própria |
| [$validar-entrega](skills/validar-entrega/SKILL.md) | Rode as verificações desta versão. | Testes e build locais, incluindo artefatos e serviços isolados, sem editar fontes ou publicar |
| [$revisar-prs-abertos](skills/revisar-prs-abertos/SKILL.md) | Revise e integre somente os PRs 8 e 9 nesta ordem. | Comentários técnicos e merge dos elegíveis, respeitando dependências e exclusões |
| [$preparar-aceite](skills/preparar-aceite/SKILL.md) | Prepare o que preciso testar no celular. | Leitura e formulário no chat para verificações humanas |
| [$conferir-versao](skills/conferir-versao/SKILL.md) | Por que o filtro ainda não aparece no site? | Consulta Git, PR, CI, deploy e ambiente em uso, sem reiniciar serviços |
| [$minhas-pendencias](skills/minhas-pendencias/SKILL.md) | O que depende de mim nos projetos pessoais? | Separa decisões, trabalho autônomo e esperas externas em leitura |
| [$conciliar-jira](skills/conciliar-jira/SKILL.md) | Confira as tarefas em Testes. | Relatório por padrão. Com pedido de sincronização, aplica e confere os ajustes autorizados no Jira pessoal |
| [$avaliar-integracao](skills/avaliar-integracao/SKILL.md) | Qual API atende ao uso pessoal e depois ao público? | Pesquisa documental e recomendação sem conta, contratação ou ativação |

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

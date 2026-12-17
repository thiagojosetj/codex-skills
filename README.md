# Skills pessoais para Codex, Claude Code e Antigravity

Dez comandos em português para desenvolver projetos com menos interrupções. No chat do projeto, digite `$continuar-desenvolvimento` no Codex ou `/continuar-desenvolvimento` no Claude Code ou Antigravity para começar pela tarefa ativa e avançar pela fila autorizada.

O assistente decide os detalhes técnicos, verifica o resultado e segue para outra tarefa independente se houver bloqueio. Ao terminar, reúne apenas o que ainda exige intervenção humana. Para limitar a execução, especifique, por exemplo, `$continuar-desenvolvimento resolva somente o filtro de datas`. As skills atuam durante a conversa e não instalam agendamentos.

## Comandos e efeitos

A tabela usa o prefixo do Codex. No [Claude Code](https://code.claude.com/docs/en/skills) e no [Antigravity](https://antigravity.google/docs/skills/), troque `$` por `/`. Os nomes e scripts são os mesmos. Cada aplicativo usa suas próprias permissões, sessões e integrações. A passagem para outro chat gera uma mensagem pronta para colar quando as ferramentas de criação do Codex estão indisponíveis.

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

A seleção automática fica habilitada. Ela por si só não autoriza escritas. Para simular uma revisão, acrescente “somente leitura, sem comentar nem integrar”. O aplicativo precisa de acesso ao provedor para conferir requisitos e publicar. As regras do repositório e as decisões pendentes continuam valendo. O acordo pessoal de Jira depende do guia local do dono. Em outros ambientes, combine o fluxo antes de gravar.

## Automação durante o desenvolvimento

O comando de continuidade identifica a cópia certa e escolhe os auxiliares pertinentes ao pedido. Para limitar efeitos, peça uma consulta específica.

| Pedido | Resultado |
|---|---|
| `$validar-entrega` | Planeja os comandos, confere o checkout e roda as verificações aplicáveis. Distingue falha, execução parcial e troca de versão. |
| `$revisar-prs-abertos Apenas acompanhe os PRs 7 e 11, sem comentar nem integrar.` | Consulta versões, revisões, discussões e CI. Acompanha o workflow do destino quando aplicável. |
| `$conciliar-jira Confira as tarefas em Testes.` | Compara as evidências da mesma versão, detecta divergências e lista ações sem gravar. |
| `$conciliar-jira Sincronize as entregas confirmadas deste projeto.` | O assistente aplica os ajustes permitidos pelo conector, pela CLI Atlassian ou pelo navegador autorizado e confere o resultado. |

O monitor lê o GitHub em rodadas limitadas durante a execução. O comparador de Jira não tem credenciais nem conexão própria. O assistente reúne os dados necessários e usa a sessão pessoal disponível. Sem acesso, registra a lacuna. O plano de ações não substitui o aceite exigido.

Os scripts usam a biblioteca padrão do Python 3.11 ou posterior. Cada projeto ainda precisa das próprias ferramentas de build. O monitor de GitHub usa a CLI `gh` autenticada. Consulte o [guia dos scripts](docs/AUTOMACAO.md) para reproduzir as verificações.

## Instalação no Windows

Em PowerShell 7, a partir deste clone, confira os destinos e instale.

```powershell
./scripts/instalar.ps1 -Aplicativo Todos -WhatIf
./scripts/instalar.ps1 -Aplicativo Todos
./scripts/instalar.ps1 -Aplicativo Todos -Verificar
```

Sem `-Aplicativo`, a instalação continua limitada ao Codex. Use `Codex`, `ClaudeCode`, `Antigravity` ou `Todos`. A opção `-Verificar` confere os vínculos e os arquivos em disco sem iniciar os aplicativos.

| Aplicativo local | Catálogo de usuário | Exemplo |
|---|---|---|
| Codex | `~/.agents/skills` | `$validar-entrega` |
| Claude Code | `~/.claude/skills` | `/validar-entrega` |
| Antigravity | `~/.gemini/config/skills` | `/validar-entrega` |

O instalador confere os destinos selecionados antes de criar as junções. Mantém os vínculos válidos. Cada atualização no clone se reflete nos três catálogos locais. Se encontrar outro arquivo ou pasta com o mesmo nome, interrompe a instalação. Mantenha o clone no mesmo caminho. Para desinstalar, confira o tipo e o destino e remova apenas a junção correspondente, preservando a fonte.

O instalador também cria `~/.gemini/config/skills.json` quando ausente. O [manifesto do Antigravity](https://antigravity.google/docs/customization-discovery/) aponta diretamente para a pasta de origem e inclui somente os dez nomes. O menu pode ignorar as junções entre unidades no Windows. Um manifesto existente é preservado. Se houver conflito, confira a entrada indicada pelo instalador antes de prosseguir. Ao desinstalar, retire do manifesto apenas a entrada deste clone.

Abra uma conversa local no projeto e use o prefixo indicado. Se a lista não atualizar, abra uma nova sessão. A instalação não altera agentes remotos, sandboxes ou chats na web. Consulte a [documentação de skills](https://developers.openai.com/codex/skills/).

## Verificação

Com Git, Python 3 e Codex CLI no PATH, use PowerShell 7 na raiz do clone.

```powershell
./tests/instalacao.ps1
py -B tests/inventario.py -v
py -B -m unittest discover -s tests -p "test_*.py" -v
py -B tests/descoberta.py
```

A [CI no Windows](.github/workflows/ci.yml) roda as três primeiras verificações em pushes e PRs para main. Os testes usam diretórios temporários e respostas simuladas para GitHub e Jira. A descoberta requer uma instalação local do Codex e consulta o catálogo sem iniciar uma conversa. Confira também os [cenários de decisão](tests/cenarios.md).

O [inventário de worktrees](skills/mapear-worktrees/scripts/inventario.py) funciona sem bibliotecas adicionais. Exemplo para um repositório cuja base local já foi confirmada como `origin/main`.

```powershell
py skills/mapear-worktrees/scripts/inventario.py . --base origin/main
```

A saída JSON distingue alterações no índice e fora dele. O mesmo arquivo pode aparecer nas duas contagens. O campo `unique` conta commits exclusivos em relação à base local. O valor zero não indica que seja seguro excluir a cópia.

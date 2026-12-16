---
name: mapear-worktrees
description: Localizar a cópia de trabalho correta de uma tarefa entre várias worktrees Git e comparar branches, divergências e mudanças locais em modo somente leitura.
---

# Mapear worktrees

Faça um inventário local sem editar arquivos, atualizar refs ou trocar de branch. Não execute fetch, pull, limpeza, prune, stash ou criação de worktree. Não acesse serviços externos.

1. Delimite o projeto pela conversa, raiz Git e instruções de retomada. Se houver várias raízes plausíveis sem escolha clara, apresente as opções. Uma subpasta pode ser outra worktree. Compare o diretório Git comum com git rev-parse --path-format=absolute --git-common-dir.
2. Use git worktree list --porcelain -z e preserve caminhos com espaços e acentos. Para cada caminho acessível consulte git --no-optional-locks -C "<caminho>" status --porcelain=v2 --branch e o último commit. Separe arquivos preparados, modificados, não rastreados e conflitos. Conte arquivos por categoria sem divulgar conteúdo. Informe worktrees bloqueadas ou inacessíveis, HEAD destacado e branches sem upstream.
3. Use branch.ab para divergência frente ao upstream registrado. Se precisar comparar uma base indicada, use git rev-list --left-right --count HEAD...<base> após confirmar a referência. Identifique a base e explique que os números refletem referências locais. Não trate upstream ausente como sincronizado.
4. Cruze chave da tarefa, branch, registro de estado e commits recentes. Uma raiz limpa ou o commit mais recente isolado não determina a cópia ativa. Se houver empate, explique a dúvida e pergunte antes de recomendar uma troca.

Entregue no chat uma linha por caminho com branch, SHA curto, upstream, à frente/atrás, mudanças e alertas. Destaque a melhor candidata e a evidência, sem iniciar o desenvolvimento.

---
name: mapear-worktrees
description: Localizar a cópia de trabalho correta de uma tarefa entre várias worktrees Git e comparar branches, divergências e mudanças locais em modo somente leitura.
---

# Mapear worktrees

Faça um inventário local sem editar arquivos, atualizar refs ou trocar de branch. Não execute fetch, pull, limpeza, prune, stash ou criação de worktree. Não acesse serviços externos.

1. Delimite o projeto pela conversa, raiz Git e instruções de retomada. Se houver várias raízes plausíveis sem escolha clara, apresente as opções. Uma subpasta pode ser outra worktree. Compare o diretório Git comum com git rev-parse --path-format=absolute --git-common-dir.
2. Com Git e Python 3, use [scripts/inventario.py](scripts/inventario.py) a partir da pasta desta skill. Execute `py scripts/inventario.py "<raiz>" --base "<referência local>"` após confirmar a base de integração. Omita --base se a referência for desconhecida. Código de saída 1 indica inventário parcial, 2 indica erro de entrada. Se a base faltar, repita sem ela. Não registre o JSON em arquivo.
3. Sem o script, use git worktree list --porcelain -z e preserve caminhos com espaços e acentos. Para cada caminho acessível consulte git --no-optional-locks -C "<caminho>" status --porcelain=v2 --branch e o último commit. Separe arquivos preparados, modificados, não rastreados e conflitos. Conte arquivos por categoria sem divulgar conteúdo. Informe worktrees bloqueadas ou inacessíveis, HEAD destacado e branches sem upstream.
4. Use branch.ab para divergência frente ao upstream registrado. Para comparar com a base, o equivalente a `git rev-list --left-right --count HEAD...<base>` fornece unique e behind_base. Identifique a base e explique que os números refletem referências locais. Não trate upstream ausente como sincronizado.
5. Cruze chave da tarefa, branch, registro de estado, alterações locais e commits. Destaque a cópia ativa com a evidência mais forte. Se houver empate, compare os candidatos e indique a incerteza sem interromper o relatório.
6. Separe cópias ativas, possivelmente antigas e com histórico incluído na base. Só afirme inclusão por ancestralidade com unique igual a zero, sem erro e com histórico completo. Diferencie commits incluídos de alterações locais ainda sem integração. Uma cópia antiga pode ter trabalho em curso e um squash pode deixar commits exclusivos. Não declare abandono, publicação ou possibilidade de remoção só pela data ou pelos contadores.

Entregue no chat uma linha por caminho com branch, SHA curto, upstream, à frente/atrás, mudanças e alertas. Destaque a melhor candidata e a evidência, sem iniciar o desenvolvimento.

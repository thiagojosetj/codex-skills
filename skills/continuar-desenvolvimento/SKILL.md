---
name: continuar-desenvolvimento
description: Retomar uma tarefa de desenvolvimento já combinada, implementar, testar, corrigir e preparar sua entrega até conclusão ou bloqueio real. Usar quando o dono pedir continuidade autônoma.
---

# Continuar desenvolvimento

A chamada explícita autoriza commits, pushes e abertura de PRs pertinentes à tarefa, respeitando regras específicas de publicação, pausas e decisões reservadas ao dono. Simulação, seleção automática e menção de exemplo não concedem essas permissões. Não amplie o escopo para merge, deploy ou mensagens externas.

## Reconstruir a tarefa

- Identifique objetivo, critérios de aceite, decisões recentes e limites pelo pedido e histórico. Leia instruções aplicáveis, inclusive AGENTS.override.md, AGENTS.md, guia e registro de retomada indicado. Compare o que está pronto, pendente e bloqueado com os arquivos, testes, issue e PR quando existirem. Se houver várias tarefas plausíveis, pergunte qual continuar.
- Antes de editar, confira raiz, remotos sem expor credenciais, branch, último commit, upstream, worktrees, status, diff preparado e não preparado e arquivos novos. Localize a cópia ativa. Preserve trabalho alheio inclusive no índice. Prefira branch ou worktree isolada a partir da base correta se houver sobreposição. Não descarte, esconda ou reescreva alterações alheias.
- Em projetos com Jira, identifique site pessoal, espaço, issue e fluxo antes de mudar código. Confira duplicatas e critérios. Antes da primeira escrita, confirme com o dono projetos, campos e eventos se ainda não acordados. Sem confirmação ou acesso, mantenha o Jira intacto, registre a pendência e siga as regras locais de bloqueio. Nunca substitua um site por outro.

## Acordo local de acompanhamento

No notebook do dono, se o guia local coordenador-codex/COORDENADOR.md for aplicável, a chamada explícita contempla os oito projetos pessoais mapeados na seção Quadro Jira dos projetos. Leia a tabela local para identificar site, espaço, épico pai e rótulo. Não transfira essa autorização a outros usuários ou espaços.

- Ao retomar após interrupção, confira o resultado da última ação antes de repeti-la. Compare fila, checkpoint, Git e Jira. Preserve decisões de apenas planejar, limites de custo e funções desativadas. Não retome ações avulsas de outra sessão.
- Procure duplicatas inclusive após migrações. Reutilize a issue correta. Para demanda nova autorizada sem equivalente, crie a tarefa com pai, rótulo, prioridade, descrição e critérios verificáveis. Se houver dúvida entre itens, esclareça antes de escrever.
- Registre início e alterações com evidências. Use A fazer antes do início, Em andamento durante o trabalho ou após reprovação, Testes para entrega verificável ainda sem validação completa e Concluído somente com critérios e aceite comprovados. Confira o resultado de cada escrita. Se faltar acesso, siga o procedimento local e registre a sincronização pendente.

## Executar e conferir

1. Avance por resultados verificáveis. Resolva escolhas rotineiras, implemente, reproduza falhas, corrija a causa e repita os testes afetados. Use os comandos do projeto para testes, build e demais verificações aplicáveis. Cubra o caminho principal e casos de erro. Informe progresso relevante periodicamente.
2. Atualize somente os Markdown necessários pelo fluxo real. No Jira autorizado, use a issue correta e os campos e eventos combinados. Registre evidência, falhas, commit ou PR e pendências, reabra para conferir. Exija comprovação de todos os critérios e aceite exigido para concluir. Proteja dados privados.
3. Inspecione o diff completo, inclusive arquivos novos. Faça o máximo de commits pequenos e coerentes por mudança independente. Prepare só caminhos ou trechos próprios, revise conteúdo e espaços antes de cada commit, siga a convenção de mensagens e confira o resultado. Não inclua conteúdo alheio já preparado.
4. Quando couber, reconfirme remoto, destino, conteúdo e autorizações de publicação. Se exigida aprovação do conteúdo exato, apresente-o e aguarde para publicar. Nunca force push. Confira PR existente antes de abrir outro. Relacione PRs da tarefa quando possível, com testes e dependências. Após resposta incerta, consulte o estado antes de repetir uma escrita.

Se o dono pedir para parar, pare. Diante de acesso ausente, decisão, proteção ou etapa irreversível fora do escopo, prepare o possível e avance nas partes independentes. Encerre ao cumprir os critérios ou esgotar o trabalho autorizado executável. Não invente melhorias para prolongar a tarefa.

Entregue mudanças, commits, links de PRs, estado do Jira se aplicável, verificações aprovadas, falhas e testes não executados com motivos. Para cada bloqueio indique o efeito e a ação mínima necessária. Deixe a retomada onde o projeto prevê.

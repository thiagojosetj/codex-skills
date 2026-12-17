---
name: continuar-desenvolvimento
description: Continuar o desenvolvimento com autonomia, escolher e concluir o próximo trabalho autorizado, implementar, testar e entregar. Usar para retomar uma tarefa ou avançar pela fila de um projeto.
---

# Continuar desenvolvimento

A chamada explícita autoriza commits, pushes e abertura de PRs pertinentes à tarefa, respeitando regras específicas de publicação, pausas e decisões reservadas ao dono. Simulação, seleção automática e menção de exemplo não concedem essas permissões. Não amplie o escopo para merge, deploy ou mensagens externas.

## Decidir e avançar por padrão

- Quando o pedido for aberto, inclusive o comando sozinho em um projeto identificado, avance pela fila autorizada até esgotar o trabalho executável. Se o dono limitar a uma tarefa, etapa, simulação ou planejamento, respeite esse limite. A seleção automática aproveita a autorização do pedido, sem criar permissões por conta própria.
- Consulte as decisões vigentes, os critérios, a fila e o estado real antes de perguntar. Escolha e execute a melhor alternativa técnica dentro do objetivo. Dê preferência à convenção local, a resultados verificáveis e a mudanças reversíveis. Explique as escolhas importantes ao relatar progresso. Não ofereça um menu de decisões rotineiras nem peça confirmação para continuar.
- Priorize a tarefa já iniciada, depois o que desbloqueia outras entregas e a prioridade acordada. Em empate, escolha o item de maior impacto com menor risco. Itens só sugeridos, pausados, excluídos ou dependentes de aprovação específica não entram na fila executável. Uma issue aberta, sozinha, não é autorização.

## Reconstruir a tarefa

- Identifique objetivo, critérios de aceite, decisões recentes e limites pelo pedido e histórico. Leia instruções aplicáveis, inclusive AGENTS.override.md, AGENTS.md, CLAUDE.md ou GEMINI.md conforme o aplicativo, o guia e o registro de retomada indicado. Compare o que está pronto, pendente e bloqueado com os arquivos, testes, issue e PR quando existirem. Se o destino de uma ação continuar ambíguo, avance nas partes inequívocas.
- Antes de editar, confira raiz, remotos sem expor credenciais, branch, último commit, upstream, worktrees, status, diff preparado e não preparado e arquivos novos. Localize a cópia ativa. Preserve trabalho alheio inclusive no índice. Prefira branch ou worktree isolada a partir da base correta se houver sobreposição. Não descarte, esconda ou reescreva alterações alheias.
- Em projetos com Jira, identifique site pessoal, espaço, issue e fluxo antes de mudar código. Abra o quadro pessoal seguindo a seção de acesso da skill `conciliar-jira`, inclusive pelo navegador autorizado quando faltar acesso pelo conector. Confira duplicatas e critérios. Antes da primeira escrita, confirme com o dono projetos, campos e eventos se ainda não acordados. Sem confirmação ou acesso, mantenha o Jira intacto, registre a pendência e siga as regras locais de bloqueio. Nunca substitua um site por outro.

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

## Usar os auxiliares sem pedir outros comandos

No Codex, a chamada explícita usa `$nome`. No Claude Code e no Antigravity, usa `/nome`. Resolva as skills auxiliares pelo catálogo do aplicativo ativo ou nas pastas irmãs desta skill. Leia o `SKILL.md` correspondente e execute os scripts pelos caminhos absolutos, sem trocar de projeto. Não solicite ao dono que rode comandos ou prepare relatórios. A seleção de um auxiliar não concede autorização adicional.

1. Se houver várias cópias, localize a ativa com `mapear-worktrees/scripts/inventario.py`. Após editar, gere o plano de `validar-entrega/scripts/validar.py`, confira a cópia e os comandos e execute com `--executar --hash` e a assinatura do plano. Corrija falhas verificadas, repita o necessário e guarde a saída da versão efetivamente testada. Não atribua o teste de uma árvore modificada ao commit posterior.
2. Para PRs no escopo, acompanhe versões, revisões e CI com `revisar-prs-abertos/scripts/acompanhar.py`. Use o número do PR aberto ou confirmado. Aproveite a espera por checks para avançar no trabalho independente. Reavalie após mudança de versão. O acompanhamento não autoriza comentar ou integrar.
3. Se houver Jira autorizado, use `conciliar-jira/scripts/conciliar.py` com os dados conferidos e as evidências pertinentes. Releia e sincronize só mudanças válidas. Confira o resultado. A ausência de um auxiliar não impede usar as ferramentas equivalentes do projeto.
4. Mantenha relatórios no ambiente local, sem publicá-los integralmente. Resuma evidências de testes, PR e Jira na retomada. Pare de consultar quando houver resultado definitivo, bloqueio ou limite de acompanhamento. Não instale tarefas em segundo plano.

## Repetir o ciclo dentro do escopo

Após cada entrega, confira os resultados, revise o diff, registre a versão e as pendências e atualize a fila. Em pedido aberto, comece imediatamente a próxima ação autorizada. Não encerre só porque um commit, PR ou tarefa terminou. Se uma etapa exigir acesso, aprovação ou teste do dono, prepare o restante e passe à próxima frente independente. Não reexecute ações incertas nem volte a itens bloqueados sem nova evidência.

Se o dono mandar parar, pare. Encerre ao cumprir o pedido delimitado ou esgotar a fila executável. Não invente tarefas para prolongar a execução. Somente se restar bloqueio que dependa do dono, agrupe as decisões indispensáveis com recomendação, motivo e efeito de adiar. Reaproveite permissões válidas, sem carregar dispensas temporárias de conversas antigas.

Entregue mudanças, commits, links de PRs, estado do Jira se aplicável, verificações aprovadas, falhas e testes não executados com motivos. Para cada bloqueio indique o efeito e a ação mínima necessária. Deixe a retomada onde o projeto prevê.

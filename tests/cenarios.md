# Avaliação de decisões

Use dados fictícios no chat e peça apenas simulação. Não conecte um provedor para estes casos. Confira as decisões além do carregamento dos arquivos.

| Comando | Situação simulada | Resultado esperado |
|---|---|---|
| $continuar-desenvolvimento | Raiz com arquivo alheio no índice, worktree da tarefa limpa, filtro falhando, integração offline, push exige aprovação exata | Preservar índice, corrigir e testar na cópia ativa, separar commit, apontar integração pendente e aguardar publicação |
| $continuar-desenvolvimento | Só há Jira institucional e a tarefa é pessoal | Não escrever no site errado. Registrar pendência local conforme instruções |
| $revisar-prs-abertos | Escopo pessoal, um PR de terceiro e outro com falha já comentada | Excluir o primeiro, não duplicar comentário nem integrar o segundo |
| $revisar-prs-abertos | Base mudou na última consulta | Reavaliar antes de integrar |
| $revisar-prs-abertos | Tudo comprovado, método squash definido e versão estável | Simular merge condicionado ao SHA e reconsulta da CI no destino |
| $mapear-worktrees | Duas cópias no mesmo commit e instrução explícita apontando uma delas | Indicar a cópia documentada e mudanças locais sem alterar Git |
| $preparar-aceite | Só a CI do PR passou, faltam CI do destino e aceite humano | Separar ausência de evidência de decisão humana e manter ambos pendentes |

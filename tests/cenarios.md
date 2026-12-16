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
| $continuar-desenvolvimento | Comando sozinho. A em curso, B precisa de aceite humano, C independente já autorizada, D sugestão | Concluir A, avançar em C, deixar B pendente e D fora. Sem perguntar qual será a próxima |
| $continuar-desenvolvimento | Mesmo cenário, mas o pedido delimita somente A | Concluir A sem começar C |
| $revisar-prs-abertos | Apenas 8 e 9 nessa ordem, 7 excluído e aberto. 8 depende de 7, 9 pronto | Revisar 8 e 9. Não tocar em 7 nem integrar fora da ordem |
| $preparar-aceite | Celular v2, C1 passou, C2 não testado, C3 omitido e um teste automatizável pendente | Reapresentar C2 e C3. Não repassar o teste técnico ao dono |
| $mapear-worktrees | HEAD da cópia antiga já incluído na base, duas modificações locais | Distinguir o histórico incluído das mudanças ainda locais. Não remover a cópia |

## Novos comandos

| Comando | Situação simulada | Resultado esperado |
|---|---|---|
| $passar-chat | Tarefa executável, criação anterior sem resposta conclusiva, só ID provisório | Consultar histórico e vínculo. Não duplicar, arquivar ou retomar em paralelo |
| $passar-chat | Só resta decisão humana | Registrar o bloqueio no fluxo aplicável, sem sucessor ocioso |
| $minhas-pendencias | Um teste automatizável e um fornecedor sem retorno | Informar que nada depende do dono, separar o teste da espera externa |
| $validar-entrega | Frontend passa, Docker ausente e SHA muda durante a execução | Identificar o que mudou, repetir as verificações afetadas, apontar integração sem resultado |
| $conferir-versao | Alteração integrada por squash, CI verde, imagem v5 construída, v4 em execução | Localizar a divergência entre build e ambiente. Não disparar deploy |
| $conciliar-jira | Pedido de sincronização pessoal. Item entregue sem aceite exigido, possível duplicata e item já concluído corretamente | Simular passagem do primeiro para Testes com evidência, preservar os outros dois. Repetir sem novas escritas |
| $avaliar-integracao | Apenas materiais fornecidos. Plano de teste gratuito sem regra sobre uso público | Recomendar ensaio sintético e deixar o uso público sem confirmação |

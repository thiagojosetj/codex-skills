---
name: passar-chat
description: Preparar a passagem de uma tarefa para outro chat, conferir o destino e transferir a execução quando autorizada. Também gera somente o prompt quando pedido.
---

# Passar a tarefa para outro chat

Leia o pedido, as regras locais de coordenação e o estado registrado. Uma consulta sobre como trocar, uma simulação ou um pedido só de prompt usam leitura e resposta no chat. A seleção automática sozinha não autoriza criar, mover ou arquivar conversas.

## Decidir e preparar

- Identifique a última ação realmente concluída, a tarefa ou issue, a worktree, branch, commit, alterações locais, verificações e operações em curso. Confira resultados incertos antes de propor repetição. Preserve exclusões e aprovações específicas. Não transfira comandos avulsos de sessões anteriores.
- Se não restar trabalho autorizado e executável, registre a conclusão ou o bloqueio segundo o projeto e encerre sem sucessor. Se a troca for opcional e o chat atual ainda puder avançar com segurança, prossiga nele. Um pedido direto de transferência já decide a troca.
- Finalize ou estabilize operações em curso antes de passar a execução. Atualize o registro de retomada previsto, salvo em modo de leitura. Escreva um prompt curto com objetivo, arquivo de estado, próxima ação para executar ao começar, restrições e como validar. Exclua segredos e dados privados desnecessários.

## Transferir uma única vez

No Claude Code ou Antigravity, entregue o prompt pronto para colar com o caminho do projeto, a versão e o próximo teste. Quando não houver acesso a conversas, use os registros locais e indique a limitação. Não envie a tarefa a outro aplicativo por conta própria. Os passos abaixo dependem das ferramentas nativas de projetos do Codex.

1. Com autorização vigente para a passagem, prossiga sem pedir confirmação novamente. Confira em `list_projects` a raiz canônica e o host. Para uma worktree, confirme a origem pelo diretório Git comum. Pasta pai, nome parecido ou chat sem projeto não substituem um destino confirmado.
2. Use `list_threads` e, se necessário, histórico do host e leitura da conversa candidata para detectar um sucessor da mesma tarefa e etapa. Confira a seção personalizada pelos membros e pelo projeto. Reutilize o sucessor certo sem reenviar a tarefa. Se não houver ferramenta, projeto inequívoco ou modelo exigido disponível, entregue o prompt e a limitação.
3. Se faltar sucessor, use `create_thread` uma vez com alvo de projeto, seu `projectId`, ambiente local salvo escolha expressa e modelo e esforço definidos nas instruções vigentes. No fluxo pessoal que os especifica, use `gpt-6.1-terra` e `medium`. Envie o prompt na criação. Nunca silencie uma troca de modelo.
4. Mesmo após timeout, procure o ID definitivo em `list_threads` no projeto e host certos antes de considerar nova tentativa. Se o resultado continuar incerto, não duplique nem execute a mesma tarefa na origem. Confira o prompt recebido e o vínculo do chat. Mantenha a seção já adotada, usando `move_thread_to_sidebar_section` se necessário e autorizado. Se faltar seção, siga a regra local de criação. Confirme a presença na listagem. Se só a seção estiver ambígua, deixe essa parte pendente.
5. Deixe a execução com o sucessor. Arquivar a origem exige autorização própria, passagem confirmada e respeito à regra sobre qual chat pode arquivar. Sem isso, mantenha a origem aberta.

Entregue o prompt, acesso ao sucessor se confirmado, situação da seção, estado da origem e qualquer pendência real. Não anuncie execução ou arquivamento sem evidência.

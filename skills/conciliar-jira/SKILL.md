---
name: conciliar-jira
description: Comparar o Jira pessoal com Git, PRs, CI e registros de retomada, identificar divergências e aplicar correções comprovadas quando solicitado. Usar para conferir ou sincronizar o quadro de um ou mais projetos.
---

# Conciliar o Jira

Determine o modo pelo pedido. Em consulta, simulação ou chamada sem objetivo de escrita, entregue o relatório no chat. Se o dono pedir para atualizar ou sincronizar, aplique as correções inequívocas dentro do fluxo autorizado sem solicitar aprovação item por item. Uma sugestão automática de skill não concede permissão adicional.

## Identificar o quadro e a entrega

1. Identifique os projetos e o site pessoal por instruções confirmadas. Nos oito projetos do guia local, consulte a seção Quadro Jira dos projetos em `coordenador-codex/COORDENADOR.md`. Use o mapeamento de espaço, épico, rótulo e prioridade vigente. Respeite pausas e exclusões. Não replique a autorização em outros ambientes.
2. Confirme o destino antes de consultar dados. Se o conector mostrar apenas outro site, use o quadro pessoal em sessão autorizada do navegador quando disponível. Sem acesso, compare as fontes restantes, assinale a sincronização pendente e, apenas no modo de atualização, registre a pendência onde o projeto prevê. Não envie dados para outro site.
3. Para cada projeto, percorra todas as páginas relevantes. Confira tarefas abertas, as em testes e as concluídas relacionadas ao pedido. Compare critérios, histórico e decisões com a retomada, branches, commits, PRs e CI da versão efetiva. Use chaves, escopo e links para identificar correspondências. Considere migrações, entregas sem PR, PRs sem chave e mais de uma tarefa no mesmo PR. Não associe por semelhança de título isolada.

## Resolver sem repetir operações

- Liste só divergências e lacunas. Confira pai, rótulo, prioridade, descrição, critérios observáveis, estado e evidências. Diferencie um campo errado de um dado indisponível. Se duas issues parecerem equivalentes, mostre a evidência e não as una, exclua ou encerre por conta própria.
- Respeite o fluxo real. No guia pessoal, use **A fazer** antes do início, **Em andamento** para execução ou reprovação, **Testes** quando a entrega verificável ainda requer validação ou aceite e **Concluído** somente com todos os critérios comprovados. Merge, CI verde e ausência de informação não substituem aceite exigido. Não reabra uma tarefa por falta de acesso a uma prova.
- Ao sincronizar, releia a issue antes de cada escrita, preserve edições alheias e aplique só a diferença necessária pelos campos e transições permitidos. Registre evidências novas com resultado, versão e pendências sem dados privados. Para nova demanda confirmada no escopo, só crie tarefa se o fluxo autorizar e a busca por duplicatas for conclusiva. Siga a ordem de prioridades acordada.
- Reabra e confira cada resultado. Em resposta incerta, pesquise a chave, o histórico ou o vínculo antes de repetir. Se persistir dúvida ou faltar permissão, prossiga nos itens independentes. Uma segunda execução sem mudança não deve criar tarefa, comentário ou transição.

Informe projetos e fontes cobertos. Por divergência, entregue chave ou título, estado encontrado, evidência, recomendação, ajuste confirmado ou motivo da pendência. Agrupe no fim apenas decisões que realmente exijam o dono.

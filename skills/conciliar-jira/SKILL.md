---
name: conciliar-jira
description: Comparar o Jira pessoal com Git, PRs, CI e registros de retomada, identificar divergências e aplicar correções comprovadas quando solicitado. Usar para conferir ou sincronizar o quadro de um ou mais projetos.
---

# Conciliar o Jira

Determine o modo pelo pedido. Em consulta, simulação ou chamada sem objetivo de escrita, entregue o relatório no chat. Se o dono pedir para atualizar ou sincronizar, aplique as correções inequívocas dentro do fluxo autorizado sem solicitar aprovação item por item. Uma sugestão automática de skill não concede permissão adicional.

## Identificar o quadro e a entrega

1. Identifique os projetos e o site pessoal por instruções confirmadas. Nos oito projetos do guia local, consulte a seção Quadro Jira dos projetos em `coordenador-codex/COORDENADOR.md`. Use o mapeamento de espaço, épico, rótulo e prioridade vigente. Respeite pausas e exclusões. Não replique a autorização em outros ambientes.
2. Confirme o destino antes de consultar dados. Se o conector mostrar apenas outro site, verifique o perfil da CLI Atlassian e, se necessário, a sessão autorizada do navegador. Sem acesso, compare as fontes restantes, assinale a sincronização pendente e, apenas no modo de atualização, registre a pendência onde o projeto prevê. Não envie dados para outro site.
3. Para cada projeto, percorra todas as páginas relevantes. Confira tarefas abertas, as em testes e as concluídas relacionadas ao pedido. Compare critérios, histórico e decisões com a retomada, branches, commits, PRs e CI da versão efetiva. Use chaves, escopo e links para identificar correspondências. Considere migrações, entregas sem PR, PRs sem chave e mais de uma tarefa no mesmo PR. Não associe por semelhança de título isolada.

## Abrir o quadro correto

A partir desta skill, rode `py -B scripts/conciliar.py --acesso APP WEB` substituindo as siglas de exemplo pelas do pedido. Se o conector Jira estiver presente, acrescente `--site-conectado host` para cada host que ele listar com acesso ao Jira. Use `--guia` com o arquivo confirmado se o clone estiver em outro local. O resultado contém dados privados de navegação. Use-o apenas localmente.

Se não houver um conector com acesso ao site correto, procure a CLI Atlassian instalada (`Get-Command twg`). Quando disponível, use a lista de perfis somente em memória, sem imprimi-la. Exemplo com duas siglas fictícias a partir desta skill.

```powershell
$env:TWG_AGENT_DEFAULTS = '1'
$rota = twg auth profile list -o json --output-summary none |
    py -B scripts/conciliar.py --acesso APP WEB --perfis-twg | ConvertFrom-Json
```

- Em `conector`, consulte o destino exato. Se a consulta for recusada, repita a seleção sem esse host.
- Em `twg`, confirme o domínio do guia e o perfil escolhido. Use sempre `--site $rota.site --profile $rota.perfil` em todas as consultas e escritas. Consulte o contrato da versão instalada. Confira os épicos e as tarefas reais em lote com `twg jira workitem get`, as URLs retornadas e o histórico com `--comments`. Confira paginação e falhas. Resolva somente os itens no escopo. Releia após a gravação. Não use o perfil padrão por conveniência nem troque de conta.
- Em `navegador` ou se as leituras anteriores não derem acesso, localize a sessão já autorizada do navegador e abra o link `quadro` do guia. Confira o domínio, o nome do quadro e os projetos. Pesquise cada sigla se a lista carregar apenas os cartões visíveis. Restaure o filtro ao terminar.
- A sugestão de canal não comprova autenticação. Se a conta ou o quadro não conferir, pare as escritas. Preserve as demais conexões. Não copie credenciais nem dados de sessão. Antes de registrar evidência, confira a chave, o histórico e o estado. Reabra o cartão depois e confirme a marca da evidência antes de considerar a gravação concluída.

## Comparar de forma reproduzível

Execute [conciliar.py](scripts/conciliar.py) com Python 3. O script lê a tabela local do coordenador e, na conciliação, o JSON preparado pelo assistente. Ele não usa rede nem grava arquivos. Prepare um retrato mínimo por consulta, sem textos privados, credenciais ou dados financeiros. Prefira stdin. Se usar arquivo temporário, mantenha-o fora do repositório e remova-o ao terminar.

Exemplo sintético de entrada para um guia com host fictício `demo.invalid`, épico `APP-1` e rótulo `aplicacao`.

```json
{
  "site": "demo.invalid",
  "itens": [
    {
      "chave": "APP-2", "estado": "Em andamento", "pai": null, "rotulos": ["extra"],
      "etapa": "entregue", "versao": "abc", "criterios": ["C1"], "aceite_obrigatorio": true,
      "evidencias": [
        {"criterio": "C1", "versao": "abc", "tipo": "teste", "resultado": "ok", "ref": "execucao-5"}
      ],
      "registros": []
    },
    {"chave": "APP-3", "acesso": false},
    {"chave": "APP-4", "duplicatas": ["APP-5"]}
  ]
}
```

- Use o host pessoal exato, sem protocolo. Informe apenas tarefas em escopo. O campo `pai` nulo significa ausência confirmada. Omita campos desconhecidos. Marque `acesso` falso para leitura impedida. Inclua em `duplicatas` outras chaves suspeitas após pesquisar o quadro. O plano bloqueia os dois lados e chaves repetidas.
- Derive `etapa` de trabalho comprovado, usando `nao_iniciada`, `em_execucao` ou `entregue`. Informe a versão efetiva e todos os critérios acordados por IDs estáveis. Defina `aceite_obrigatorio` explicitamente a partir da regra vigente. Para aceite exigido, use evidência de critério reservado `aceite` e tipo `humano`.
- Forneça o resultado vigente por critério e versão, com referência curta e estável. Use `ok` ou `falhou` e tipo `teste`, `revisao`, `humano`, `ci` ou `merge`. CI verde ou merge isolado não comprovam critério. Não transforme um check genérico em prova específica. Se não conseguir identificar qual resultado é o vigente, mantenha a dúvida e não altere o estado.
- Preencha `registros` com as marcas de evidência já encontradas na issue. Use lista vazia apenas após conferir todo o histórico. Se o histórico estiver indisponível, omita o campo. Se uma prova equivalente já constar sem marca, trate-a como registrada e refaça o plano antes de escrever.

A partir da pasta da skill, use uma das formas abaixo. Sem `--guia`, o script procura `coordenador-codex/COORDENADOR.md` ao lado do clone. Em PowerShell, `$json` contém o retrato em memória.

```powershell
$json | py -B ./scripts/conciliar.py
py -B ./scripts/conciliar.py $arquivoTemporario --guia $caminhoDoGuia
```

Leia a lista JSON em stdout. Cada linha lógica traz `chave`, `estado`, `versao`, `acoes` e `pendencias`. No exemplo, APP-2 recebe a proposta de pai APP-1, adição de rótulo sem remover os demais, registro do teste e transição para Testes. A pendência `sem_prova:aceite` impede concluir. APP-3 e APP-4 ficam sem ações. `[]` indica ausência de divergências nas entradas fornecidas. Código 0 indica comparação executada. Código 2 indica entrada, site ou guia inválido, com diagnóstico em stderr. Nesse caso, corrija a coleta antes de tentar qualquer escrita.

## Reutilizar os relatórios desta entrega

Monte os dados automaticamente a partir das consultas autorizadas e de resultados locais já disponíveis. Não peça ao dono que escreva JSON. Na consulta de Jira não dispare builds. Confirme origem, data, escopo e versão sem confiar em arquivos fornecidos por PRs. Na ausência dos scripts, confronte as evidências manualmente.

- Se o perfil de validação local for um critério acordado, dê a ele o ID `testes_locais` e inclua a saída de validar.py em `validacao`. Informe em `versao` a versão da entrega que está sendo conferida, determinada independentemente do relatório. Um ID `local:…` identifica conteúdo sem commit e nunca vale como prova de um SHA publicado.
- Se a integração via PR for necessária, forneça em `pr` o repositório, número, destino esperados e o relatório de acompanhar.py. O comparador exige o commit integrado na mesma versão e considera a CI agregada do destino. Confirme também os checks exigidos e os critérios da issue. `integracao_pr` é reservado para contexto. A integração por si só não comprova funcionalidades.
- Somente quando o workflow e a política da branch confirmarem CI exclusiva de PR, informe `pr.ci_apenas_pr = true` e `pr.head` com o SHA completo revisado, obtido independentemente. Confira os checks específicos do PR. O monitor deve confirmar a CI da ponta, as árvores Git idênticas e a integração prevista. Inclua a validação local aprovada do merge limpo. Não use este modo para ignorar CI de push ausente, cancelada ou reprovada. Não declare execução hospedada no merge nesse caso.
- Para uma entrega com ambas as exigências, use o exemplo abaixo em PowerShell. Aqui `$item` é uma tabela de dados já conferidos com critérios e registros, `$validacao` e `$monitor` são os objetos JSON dos scripts. Não envie os relatórios brutos ao Jira.

```powershell
$item.validacao = $validacao
$item.pr = @{repo = $repo; numero = $numero; destino = $destino; relatorio = $monitor}
if ($workflow) { $item.pr.workflow = $workflow }
$json = @{site = $sitePessoal; itens = @($item)} | ConvertTo-Json -Depth 20 -Compress
$json | py -B ./scripts/conciliar.py
```

Quando exigida CI por push, defina `$workflow` com o arquivo da CI usado em `--workflow`, inclusive se não houver execução disponível. O comparador confere a execução específica além do agregado. Testes manuais não substituem o relatório para `testes_locais`. Preserve todos os critérios funcionais e de aceite separados.

## Resolver sem repetir operações

- Liste só divergências e lacunas. Confira pai, rótulo, prioridade, descrição, critérios observáveis, estado e evidências. Diferencie um campo errado de um dado indisponível. Se duas issues parecerem equivalentes, mostre a evidência e não as una, exclua ou encerre por conta própria.
- Respeite o fluxo real. No guia pessoal, use **A fazer** antes do início, **Em andamento** para execução ou reprovação, **Testes** quando a entrega verificável ainda requer validação ou aceite e **Concluído** somente com todos os critérios comprovados. Merge, CI verde e ausência de informação não substituem aceite exigido. Não reabra uma tarefa por falta de acesso a uma prova.
- Ao sincronizar, use o conector pessoal ou o navegador autorizado. Releia a issue e confira a versão antes de cada escrita. Se algo mudou, recalcule o plano. Preserve edições alheias. Aplique apenas as diferenças comprovadas nos campos permitidos. Em `registrar`, anexe cada evidência nova com sua marca, resultado, versão, referência e pendência antes da eventual transição. Se uma etapa falhar, não conclua o item.
- Para nova demanda confirmada sem chave, só crie tarefa se o fluxo autorizar e a busca por duplicatas for conclusiva. Releia a chave criada e inclua-a no próximo retrato. Confira também descrição, critérios e prioridade contra o guia e a ordem da coluna, que exigem conferência no quadro.
- Reabra e confira cada resultado. Em resposta incerta, pesquise a chave, o histórico ou o vínculo antes de repetir. Se persistir dúvida ou faltar permissão, prossiga nos itens independentes. Rode o comparador novamente com dados atualizados. Confirme que não restam ações aplicáveis. Uma pendência pode continuar visível sem gerar nova escrita.

Informe projetos e fontes cobertos. Por divergência, entregue chave ou título, estado encontrado, evidência, recomendação, ajuste confirmado ou motivo da pendência. Agrupe no fim apenas decisões que realmente exijam o dono.

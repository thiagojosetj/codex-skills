# Guia dos scripts

Os auxiliares fazem parte das dez skills existentes. O assistente escolhe os comandos e prepara os dados. Os exemplos em PowerShell 7 permitem conferir o processo na raiz do clone.

## 1. Testar a versão correta

```powershell
$raiz = (Get-Location).Path
$script = './skills/validar-entrega/scripts/validar.py'
$plano = py -B $script $raiz | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw $plano.motivo }
$plano.etapas | Format-Table nome,pasta,comando,alternativa_de
```

O plano consulta o Git e arquivos locais. Confira se a raiz, a branch, o perfil e os comandos correspondem ao trabalho autorizado. Antes de executar, inspecione os scripts e dependências do projeto. Use uma cópia confiável com serviços de teste, dados fictícios e ferramentas já preparadas. O programa executa o build da cópia indicada com os acessos do processo atual. Ele não cria uma sandbox. Respeite projetos pausados e tarefas de planejamento.

```powershell
$validacao = py -B $script $raiz --executar --hash $plano.versao.hash | ConvertFrom-Json
$codigo = $LASTEXITCODE
$validacao.etapas | Format-Table nome,status,codigo,segundos
$validacao.relatorios
```

| Código | Interpretação |
|---|---|
| 0 | Plano gerado ou perfil local aprovado. Confira o campo status. |
| 1 | Alguma verificação falhou. Investigue com --detalhes, que direciona logs locais a stderr. |
| 2 | Entrada inválida, cópia sem commit, conflito, perfil desconhecido ou erro de ambiente. |
| 3 | Parcial. Verifique dependências e relatórios ausentes. |
| 4 | A versão mudou. Gere novo plano e repita na versão desejada. |

A assinatura considera HEAD, índice, mudanças e arquivos novos visíveis no Git. Arquivos ignorados, versões das ferramentas e dependências externas precisam de conferência separada. Se houver alterações locais, a evidência recebe um ID próprio. Não a use para aprovar uma versão publicada. Alterações de versão invalidam os resultados afetados.

| Perfil local | Verificações principais |
|---|---|
| gastos | verify.ps1, Surefire e PIT. Sem Docker, tenta as etapas independentes de JavaScript, prontidão e backup. |
| carteira | check.ps1 com Docker ou alternativa parcial sem Docker. Se a execução principal falhar, verifica o frontend separadamente. |
| gradle | clean, check, pitest, bootJar e relatório de mutações do domínio. |
| android | Testes de unidade, lint e build release. Confere o XML do lint. |
| python-web | Ruff, pytest e comandos do frontend conforme a cópia. Use o Python do projeto. |
| calendario e estudos | Maven verify e comandos do frontend. Sem Docker, tenta os testes unitários separadamente. |
| estudio | Diagnóstico, validações do projeto e testes Python. Sem geração de mídia. |
| skills | Instalação temporária, inventário, testes automatizados e descoberta no catálogo local. |

Os [perfis](../skills/validar-entrega/scripts/perfis.py) usam a estrutura da pasta. Verifique diferenças em relação à CI da branch e execute etapas adicionais exigidas, como validação da imagem, testes em dispositivo e revisão humana.

## 2. Acompanhar PRs

Exemplos fictícios com a CLI do GitHub autenticada. Use apenas repositórios, autores e números dentro do escopo.

```powershell
$script = './skills/revisar-prs-abertos/scripts/acompanhar.py'
$monitor = py -B $script --repo equipe/app --pr 7 11 --workflow ci.yml --rodadas 3 --intervalo 60 | ConvertFrom-Json
$monitor.prs
$monitor.mudancas
$monitor.erros
```

Use `--autor LOGIN` para selecionar os PRs abertos do autor na primeira consulta. Para omitir um PR, acrescente `--excluir 9`. A lista fica fixa durante as rodadas. Mudança de origem ou destino exige nova avaliação. Código 0 indica consulta completa, 1 indica falha ou leitura parcial e 2 indica argumentos inválidos.

O monitor usa consultas GraphQL e, quando solicitado, [execuções do workflow do GitHub](https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-workflow) filtradas por evento push, SHA e branch. Um campo nulo indica ausência de evidência. A CI do PR, o agregado do commit integrado e o workflow do destino são resultados distintos. O script não publica comentários nem faz merge.

## 3. Conciliar as evidências

A [skill de Jira](../skills/conciliar-jira/SKILL.md) inclui o formato de entrada, o exemplo de quadro fictício e o procedimento de sincronização. Aponte o parâmetro `--guia` para o arquivo local do coordenador quando ele não estiver ao lado do clone.

Antes da coleta, o assistente pode localizar o quadro e o canal a conferir. Exemplo com duas siglas fictícias e um conector que só informou outro site.

```powershell
$jira = './skills/conciliar-jira/scripts/conciliar.py'
$rota = py -B $jira --acesso APP WEB --site-conectado outro.invalid | ConvertFrom-Json
$rota.verificar
```

Substitua as siglas pelas do guia confirmado. Sem conector Jira, omita `--site-conectado`. Quando o conector não der acesso e a CLI Atlassian estiver instalada, use o modo `--perfis-twg` descrito na skill. Ele recebe a lista JSON de perfis via stdin e seleciona `twg` apenas com um único perfil de produção do domínio correto. Verifique o acesso com uma leitura autenticada e informe explicitamente site e perfil a cada operação. O último canal disponível é `navegador`. O assistente abre o link de `quadro` em uma sessão já autorizada, confirma o site e consulta as tarefas dos projetos selecionados. O script não concede acesso, não muda a conta do conector e não envia dados pela rede. Mantenha o guia e o resultado locais.

O assistente prepara os dados das tarefas com a autorização existente e inclui os objetos de validação e de monitoramento quando se aplicarem à mesma entrega. O comparador calcula diferenças sem rede. A marca de cada evidência permite reconhecer uma aplicação anterior. Releia a issue antes e depois da escrita autorizada. Não copie logs privados, relatórios brutos ou credenciais no Jira ou no Git.

Para exercitar o ciclo sem serviços reais, execute `py -B tests/test_integracao.py -v`. A simulação usa Git temporário, build sintético, respostas de PR simuladas, guia fictício e duas conferências de aceite.

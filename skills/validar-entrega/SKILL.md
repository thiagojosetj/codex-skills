---
name: validar-entrega
description: Executar testes, build e verificações locais de uma entrega na cópia correta, com dados fictícios e evidências vinculadas à versão. Usar para validar uma alteração ou integração sem editar o código.
---

# Validar entrega

Escolha e execute as verificações aplicáveis sem pedir ao dono que selecione comandos. Em pedido de simulação ou somente leitura, limite-se ao plano e às evidências existentes. Não edite fontes ou configurações, faça commits, publique resultados ou altere Jira e PRs.

## Identificar o que testar

1. Use o pedido, as instruções locais e o registro de retomada para localizar a alteração e seus critérios. Confira raiz, worktree, branch, SHA e estado do índice e dos arquivos. Se houver mudanças locais, identifique também o conteúdo relevante por hashes, inclusive arquivos novos. Após merge, confira qual commit foi integrado e valide a versão pedida.
2. Consulte scripts, documentação e CI do projeto. Priorize o comando oficial de validação completa quando exigido. Identifique as etapas que ele cobre para evitar duplicação. Inclua os testes da mudança e os casos de erro aplicáveis.

## Automatizar a execução na cópia correta

Use [validar.py](scripts/validar.py) com Python 3.11+ e Git. Resolva o script a partir da pasta da skill e informe a raiz absoluta da worktree. Em PowerShell, defina `$pastaSkill` como a pasta que contém este `SKILL.md` no aplicativo ativo e `$raiz` como a raiz absoluta do projeto. Capture os objetos em memória. O plano não executa builds. Confira o perfil e os scripts locais antes de executar qualquer código.

```powershell
$script = Join-Path $pastaSkill 'scripts/validar.py'
$plano = py -B $script $raiz | ConvertFrom-Json
```

Compare o plano com as instruções e a CI da branch. Respeite pausas. Use somente em código confiável e ambiente de teste isolado, sem serviços ou dados de produção. Prepare as dependências faltantes quando permitido. Se precisar de npm ci, use uma cópia isolada para não substituir node_modules do dono. Para projetos Python, use o intérprete do ambiente do projeto. Em pedidos de execução, prossiga por conta própria depois dessa conferência.

```powershell
$validacao = py -B $script $raiz --executar --hash $plano.versao.hash | ConvertFrom-Json
$codigo = $LASTEXITCODE
```

- Código 0 significa `plano` ou `ok` conforme o modo. Só `ok` comprova o perfil local. 1 indica falha, 2 erro de entrada ou ambiente, 3 resultado parcial, 4 mudança de versão. Leia também as etapas, os relatórios e as pendências. Para diagnosticar uma falha local, use `--detalhes` e preserve logs privados em stderr. Registre a primeira falha, mesmo se depois passar.
- A identificação combina HEAD, índice, estado e conteúdo de arquivos modificados e novos conhecidos pelo Git, sem incluir ignorados. O campo `versao.id` contém o SHA em cópia limpa ou uma assinatura local com prefixo `local:` para alterações não publicadas. Guarde o relatório para a conciliação autorizada. Se houver nova edição, refaça o plano e valide a versão correta.
- O perfil de Gastos executa verify.ps1 e confere Surefire e PIT. O de Carteira usa check.ps1 e permite validação parcial sem Docker. Se o verificador parar, há etapas independentes de reserva. Os demais perfis cobrem Gradle, Android, Python com frontend, Maven com frontend, estúdio e este catálogo. O [plano de cada perfil](scripts/perfis.py) não substitui verificações adicionais exigidas pela branch, CI da imagem, dispositivo ou aceite humano.
- Se o plano não corresponder, o script faltar ou a estrutura não for reconhecida, siga pelos comandos locais conferidos. Não trate indisponibilidade do auxiliar como impedimento da tarefa.

## Executar e interpretar

- Inspecione os efeitos dos comandos. Use perfis de teste, dados sintéticos e serviços isolados. Preserve contas reais, integrações, filas e agendas desativadas. Se uma etapa puder sobrescrever trabalho local, use uma cópia temporária fiel à versão pedida. Encerre apenas recursos que você iniciou.
- Resolva problemas locais reversíveis dentro desse ambiente. Se faltar um recurso como Docker, execute as verificações independentes e liste as etapas impedidas, inclusive as puladas após a primeira falha de um script. Diferencie indisponibilidade do ambiente de falha do produto.
- Confira códigos de saída e relatórios gerados nesta execução. Reproduza falhas com o menor teste relevante. Registre instabilidade se uma repetição passar. Se houver PIT, examine mutações sobreviventes e sem cobertura nas regras afetadas. Só classifique uma regressão como nova se houver uma base comparável.
- Ao final, confira de novo SHA e conteúdo testado, descontando artefatos gerados. Se a versão mudou, invalide as evidências afetadas e repita o necessário na versão correta quando possível. Se ela continuar mudando, indique o limite da validação.

Entregue a versão, os comandos, os resultados e os relatórios pertinentes. Separe aprovações, falhas e verificações não executadas com motivo. Indique o impacto e a correção recomendada para cada falha. Só declare validação completa com todas as etapas exigidas comprovadas na mesma versão.

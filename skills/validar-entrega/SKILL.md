---
name: validar-entrega
description: Executar testes, build e verificações locais de uma entrega na cópia correta, com dados fictícios e evidências vinculadas à versão. Usar para validar uma alteração ou integração sem editar o código.
---

# Validar entrega

Escolha e execute as verificações aplicáveis sem pedir ao dono que selecione comandos. Em pedido de simulação ou somente leitura, limite-se ao plano e às evidências existentes. Não edite fontes ou configurações, faça commits, publique resultados ou altere Jira e PRs.

## Identificar o que testar

1. Use o pedido, as instruções locais e o registro de retomada para localizar a alteração e seus critérios. Confira raiz, worktree, branch, SHA e estado do índice e dos arquivos. Se houver mudanças locais, identifique também o conteúdo relevante por hashes, inclusive arquivos novos. Após merge, confira qual commit foi integrado e valide a versão pedida.
2. Consulte scripts, documentação e CI do projeto. Priorize o comando oficial de validação completa quando exigido. Identifique as etapas que ele cobre para evitar duplicação. Inclua os testes da mudança e os casos de erro aplicáveis.

## Executar e interpretar

- Inspecione os efeitos dos comandos. Use perfis de teste, dados sintéticos e serviços isolados. Preserve contas reais, integrações, filas e agendas desativadas. Se uma etapa puder sobrescrever trabalho local, use uma cópia temporária fiel à versão pedida. Encerre apenas recursos que você iniciou.
- Resolva problemas locais reversíveis dentro desse ambiente. Se faltar um recurso como Docker, execute as verificações independentes e liste as etapas impedidas, inclusive as puladas após a primeira falha de um script. Diferencie indisponibilidade do ambiente de falha do produto.
- Confira códigos de saída e relatórios gerados nesta execução. Reproduza falhas com o menor teste relevante. Registre instabilidade se uma repetição passar. Se houver PIT, examine mutações sobreviventes e sem cobertura nas regras afetadas. Só classifique uma regressão como nova se houver uma base comparável.
- Ao final, confira de novo SHA e conteúdo testado, descontando artefatos gerados. Se a versão mudou, invalide as evidências afetadas e repita o necessário na versão correta quando possível. Se ela continuar mudando, indique o limite da validação.

Entregue a versão, os comandos, os resultados e os relatórios pertinentes. Separe aprovações, falhas e verificações não executadas com motivo. Indique o impacto e a correção recomendada para cada falha. Só declare validação completa com todas as etapas exigidas comprovadas na mesma versão.

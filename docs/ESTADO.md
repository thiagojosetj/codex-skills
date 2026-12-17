# Estado em 16/12/2026

## Entrega

Na main, a versão `67ed5ce` reúne os dez comandos para Codex, Claude Code e Antigravity. A fonte continua em `skills/`. O instalador vincula os três catálogos locais e registra a origem no manifesto do Antigravity. O [guia de automação](AUTOMACAO.md) explica a validação local, o monitor de PRs e a conciliação do Jira. O dono prefere escolhas técnicas autônomas, andamento nas tarefas independentes e commits pequenos por mudança coerente.

## Verificação

- O validador instalado executou o perfil de skills com o hash do plano. Passaram a instalação temporária, os 3 testes do inventário, os 38 de validação, PRs, Jira e integração e a descoberta dos 10 comandos no Codex.
- Os 30 vínculos foram conferidos. O SDK oficial do Claude Code listou os dez nomes em `supportedCommands()`. No Antigravity, a primeira consulta ao menu não encontrou as junções entre unidades. Após registrar a origem em `skills.json`, o menu de um projeto local exibiu os dez nomes. A conferência não enviou tarefas a modelos externos.
- O monitor identifica as árvores da ponta e do merge. Se a CI roda apenas no PR, o comparador exige a política explícita, a ponta revisada, conteúdo idêntico e teste local do merge. O perfil local não substitui CI obrigatória nem aceite humano.
- A CI isolada do próprio catálogo roda no Windows em pushes e PRs para main. Consulte o [histórico de execuções](https://github.com/thiagojosetj/codex-skills/actions/workflows/ci.yml) pelo SHA publicado.
- Quando o conector não lista o site pessoal, a seleção de perfil da CLI Atlassian permite consultar o domínio correto. A leitura autenticada em lote foi confirmada nesse canal. O navegador autorizado permanece como alternativa. Perfis, guias, evidências e a central de consulta do usuário ficam fora do repositório.

## Retomada

Não há tarefa de implementação restante. Quando houver relato de uso ou pedido de melhoria, use o prompt abaixo.

> Leia AGENTS.md e docs/ESTADO.md em codex-skills. Confira Git e a CI do último push. Reproduza o comportamento relatado em ambiente isolado, corrija a causa e execute o perfil de skills com o hash do plano. Confira os catálogos com ./scripts/instalar.ps1 -Aplicativo Todos -Verificar e confirme a descoberta no aplicativo afetado. Preserve as autorizações de publicação e use dados fictícios nos testes automatizados.

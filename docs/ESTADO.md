# Estado em 16/12/2026

## Objetivo e entrega

Dez skills com seleção automática e instalação compartilhada no Windows. A manutenção segue AGENTS.md. A preferência do dono é delegar escolhas técnicas e avançar pela fila autorizada, evitando perguntas de rotina. Pedidos delimitados continuam delimitados. O fluxo de desenvolvimento preserva as permissões de cada projeto e reúne bloqueios somente após esgotar o trabalho independente.

Na branch main, a versão funcional `a28fa6d` inclui seis comandos novos, quatro atualizados, o inventário local de worktrees e a correção dos destinos relativos no instalador. A tabela de uso está no [README](../README.md).

## Evidências

- Dez fontes aprovadas no quick_validate.py. Metadados de interface e links internos conferidos.
- `tests/instalacao.ps1` passou em diretório temporário. Cobriu simulação, conflito no último destino, caminho relativo, instalação limpa, atualização de quatro para dez e repetição. A instalação compartilhada manteve as quatro junções e acrescentou seis.
- `py tests/descoberta.py` confirmou dez comandos únicos e habilitados no escopo do usuário, incluindo descrições, exemplos e correspondência com as fontes. O teste passou na raiz e em outros dois projetos.
- `py tests/inventario.py -v` passou nos três testes. As contagens do inventário também corresponderam às do Git em dois repositórios com múltiplas cópias.
- As decisões de fila, aprovação, passagem de chat, sincronização e diagnóstico foram avaliadas com exemplos isolados. Veja os [cenários](../tests/cenarios.md). Não houve criação de chat sucessor, mudanças em PR, escrita em Jira ou deploy para testar comandos.

## Retomada

Não há tarefa autônoma restante nesta entrega. As operações externas das skills seguem dependentes de acesso e de um pedido real no projeto de destino.

**Prompt para o próximo chat**

> Leia AGENTS.md e docs/ESTADO.md no projeto codex-skills. Confira Git e os dez comandos com os testes do README. Se houver falha reproduzível ou uma mudança solicitada, resolva-a com autonomia, acrescente cobertura, confira o diff e repita os testes. Preserve instalações alheias e use simulação para efeitos externos.

---
name: conferir-versao
description: Diagnosticar em leitura por que uma mudança não apareceu no localhost ou no ambiente publicado. Rastrear a alteração entre cópia local, Git, PR, CI, deploy e versão servida.
---

# Conferir versão

Identifique pelo contexto a mudança esperada e onde o dono tentou vê-la. Confira o destino configurado no projeto. Se houver vários ambientes plausíveis, avance nas verificações comuns e só peça a distinção que afetar o diagnóstico.

Use apenas consultas locais e aos serviços autorizados. Não atualize referências locais, altere arquivos ou configurações, reinicie processos, limpe caches, dispare pipelines ou publique versões. Preserve dados privados ao citar logs e URLs.

## Seguir a alteração

Reconstrua o caminho real do ambiente, sem presumir provedor, branch ou deploy automático. Para cada etapa aplicável, compare o esperado e o observado, indicando a evidência e a hora da consulta.

1. **Origem.** Localize a worktree, o diff e o commit que contém a mudança. Verifique se ela ainda está apenas no índice ou nos arquivos locais. Para localhost, identifique a porta, o processo, a pasta ou imagem em execução e o build carregado quando disponíveis.
2. **Integração.** Consulte a branch remota atual e a base efetiva do PR pelo provedor ou por git ls-remote. Diferencie referências locais antigas de dados ao vivo. Verifique a presença da alteração no destino, inclusive após squash, rebase ou reversão. SHAs distintos sozinhos não provam que a mudança se perdeu.
3. **Entrega.** Relacione a CI ao commit testado, separando o PR da branch integrada. Compare o artefato ou a imagem construída com o último deploy bem-sucedido e a versão efetivamente ativa. Uma tentativa posterior pode ter falhado ou ocorrido em outro ambiente.
4. **Uso.** Confira a URL, a versão exposta pela própria aplicação ou um indicador verificável da mudança. Se a versão conferir, examine sinais de cache, configuração ou funcionalidade desativada. Uma página acessível não comprova a revisão servida.

Mostre o primeiro desvio comprovado, seu impacto e a ação recomendada. Se faltar acesso ou identificação da versão, marque a etapa como não confirmada e delimite onde a mudança pode ter parado. Continue pelas demais fontes disponíveis. Distinga evidências de hipóteses e proponha a menor verificação que resolva a incerteza.

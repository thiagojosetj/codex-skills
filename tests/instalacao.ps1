#requires -Version 7.0
$ErrorActionPreference = 'Stop'
$raiz = Join-Path $PSScriptRoot '..' -Resolve
$instalar = Join-Path $raiz 'scripts/instalar.ps1'
$temp = [IO.Directory]::CreateTempSubdirectory('codex-skills-').FullName
$originais = @('continuar-desenvolvimento', 'revisar-prs-abertos', 'mapear-worktrees', 'preparar-aceite')
$novas = @('passar-chat', 'minhas-pendencias', 'validar-entrega', 'conferir-versao', 'conciliar-jira', 'avaliar-integracao')
$nomes = $originais + $novas
try {
    & $instalar -Destino $temp -WhatIf
    if (Get-ChildItem -LiteralPath $temp -Force) { throw 'WhatIf escreveu no destino' }
    $conflito = Join-Path $temp $nomes[-1]
    [void][IO.Directory]::CreateDirectory($conflito)
    $arquivo = Join-Path $conflito 'SKILL.md'
    Set-Content -LiteralPath $arquivo -Value 'preservar'
    try {
        & $instalar -Destino $temp
        throw 'Aceitou conflito'
    } catch {
        if ($_.Exception.Message -notlike 'Conflito em *') { throw }
    }
    if ((Get-Content -LiteralPath $arquivo) -ne 'preservar' -or
        @(Get-ChildItem -LiteralPath $temp -Force).Count -ne 1) { throw 'Instalação parcial ou sobrescrita' }
    Remove-Item -LiteralPath $arquivo
    [IO.Directory]::Delete($conflito)
    # O diretório de trabalho do processo pode diferir do diretório atual do PowerShell.
    $processo = [IO.Directory]::CreateTempSubdirectory('codex-processo-').FullName
    $anterior = [Environment]::CurrentDirectory
    Push-Location -LiteralPath (Split-Path -Parent $temp)
    try {
        [Environment]::CurrentDirectory = $processo
        $relativo = Split-Path -Leaf $temp
        if (@(& $instalar -Destino $relativo).Count -ne $nomes.Count) { throw 'Faltam vínculos' }
        if (Get-ChildItem -LiteralPath $processo -Force) { throw 'Destino relativo criou pasta fora do local pedido' }
    } finally {
        [Environment]::CurrentDirectory = $anterior
        Pop-Location
        $extra = Join-Path $processo (Split-Path -Leaf $temp)
        if ([IO.Directory]::Exists($extra)) { [IO.Directory]::Delete($extra) }
        [IO.Directory]::Delete($processo)
    }
    # Simule a atualização de uma instalação que só tinha os quatro primeiros comandos.
    foreach ($nome in $novas) {
        $item = Get-Item -LiteralPath (Join-Path $temp $nome)
        if ($item.LinkType -ne 'Junction') { throw "Vínculo ausente para $nome" }
        [IO.Directory]::Delete($item.FullName)
    }
    $outro = Join-Path $temp 'arquivo-do-usuario.txt'
    Set-Content -LiteralPath $outro -Value 'preservar'
    $criados = @(& $instalar -Destino $temp | ForEach-Object { Split-Path -Leaf $_.FullName })
    if ($criados.Count -ne $novas.Count -or (Compare-Object $novas $criados)) { throw 'Atualização incorreta' }
    if (@(& $instalar -Destino $temp).Count) { throw 'Recriou vínculos' }
    if ((Get-Content -LiteralPath $outro) -ne 'preservar') { throw 'Alterou arquivo alheio' }
    Remove-Item -LiteralPath $outro
    foreach ($nome in $nomes) {
        $item = Get-Item -LiteralPath (Join-Path $temp $nome)
        if ($item.LinkType -ne 'Junction' -or $item.LinkTarget -ne (Join-Path $raiz "skills/$nome")) {
            throw "Destino incorreto de $nome"
        }
        $fontes = @('SKILL.md','agents/openai.yaml')
        $scripts = Join-Path $item.LinkTarget 'scripts'
        if (Test-Path -LiteralPath $scripts) {
            $fontes += @(Get-ChildItem -LiteralPath $scripts -Filter '*.py' -File |
                ForEach-Object { "scripts/$($_.Name)" })
        }
        foreach ($relativo in $fontes) {
            if ((Get-FileHash (Join-Path $item.FullName $relativo)).Hash -ne
                (Get-FileHash (Join-Path $item.LinkTarget $relativo)).Hash) { throw "Diferença em $relativo" }
        }
    }
    'OK: simulação, conflito tardio, instalação limpa, atualização de 4 para 10, repetição e conteúdo'
} finally {
    foreach ($nome in $nomes) {
        $alvo = Join-Path $temp $nome
        if ((Get-Item -LiteralPath $alvo -ErrorAction SilentlyContinue).LinkType -eq 'Junction') {
            [IO.Directory]::Delete($alvo)
        }
    }
    if (!(Get-ChildItem -LiteralPath $temp -Force)) { [IO.Directory]::Delete($temp) }
}

& (Join-Path $PSScriptRoot 'portabilidade.ps1')

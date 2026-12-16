#requires -Version 7.0
$ErrorActionPreference = 'Stop'
$raiz = Join-Path $PSScriptRoot '..' -Resolve
$instalar = Join-Path $raiz 'scripts/instalar.ps1'
$temp = [IO.Directory]::CreateTempSubdirectory('codex-skills-').FullName
$nomes = @('continuar-desenvolvimento', 'revisar-prs-abertos', 'mapear-worktrees', 'preparar-aceite')
try {
    & $instalar -Destino $temp -WhatIf
    if (Get-ChildItem -LiteralPath $temp -Force) { throw 'WhatIf escreveu no destino' }
    $conflito = Join-Path $temp $nomes[1]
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
        (Test-Path -LiteralPath (Join-Path $temp $nomes[0]))) { throw 'Instalação parcial ou sobrescrita' }
    Remove-Item -LiteralPath $arquivo
    [IO.Directory]::Delete($conflito)
    if (@(& $instalar -Destino $temp).Count -ne $nomes.Count) { throw 'Faltam vínculos' }
    if (@(& $instalar -Destino $temp).Count) { throw 'Recriou vínculos' }
    foreach ($nome in $nomes) {
        $item = Get-Item -LiteralPath (Join-Path $temp $nome)
        if ($item.LinkType -ne 'Junction' -or $item.LinkTarget -ne (Join-Path $raiz "skills/$nome")) {
            throw "Destino incorreto de $nome"
        }
        foreach ($relativo in 'SKILL.md','agents/openai.yaml') {
            if ((Get-FileHash (Join-Path $item.FullName $relativo)).Hash -ne
                (Get-FileHash (Join-Path $item.LinkTarget $relativo)).Hash) { throw "Diferença em $relativo" }
        }
    }
    'OK: simulação, conflito, instalação, repetição e conteúdo'
} finally {
    foreach ($nome in $nomes) {
        $alvo = Join-Path $temp $nome
        if ((Get-Item -LiteralPath $alvo -ErrorAction SilentlyContinue).LinkType -eq 'Junction') {
            [IO.Directory]::Delete($alvo)
        }
    }
    if (!(Get-ChildItem -LiteralPath $temp -Force)) { [IO.Directory]::Delete($temp) }
}

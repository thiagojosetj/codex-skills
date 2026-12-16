#requires -Version 7.0
[CmdletBinding(SupportsShouldProcess)]
param([string]$Destino = (Join-Path $HOME '.agents/skills'))
$ErrorActionPreference = 'Stop'
if (!$IsWindows) { throw 'Este instalador usa junções de diretório do Windows.' }
$fonte = Join-Path $PSScriptRoot '../skills' -Resolve
$pendentes = foreach ($nome in @('continuar-desenvolvimento', 'revisar-prs-abertos', 'mapear-worktrees', 'preparar-aceite')) {
    $origem = Join-Path $fonte $nome
    if (!(Test-Path -LiteralPath (Join-Path $origem 'SKILL.md') -PathType Leaf)) {
        throw "Fonte incompleta em $origem"
    }
    $alvo = Join-Path $Destino $nome
    $item = Get-Item -LiteralPath $alvo -Force -ErrorAction SilentlyContinue
    if ($item) {
        if ($item.LinkType -eq 'Junction' -and $item.LinkTarget -eq $origem) {
            Write-Host "Já instalado em $alvo"
            continue
        }
        throw "Conflito em $alvo. Local preservado."
    }
    [pscustomobject]@{ Alvo = $alvo; Origem = $origem }
}
foreach ($link in $pendentes) {
    if ($PSCmdlet.ShouldProcess($link.Alvo, "Vincular a $($link.Origem)")) {
        [void][IO.Directory]::CreateDirectory($Destino)
        New-Item -ItemType Junction -Path $link.Alvo -Target $link.Origem -ErrorAction Stop |
            Select-Object FullName, LinkType, LinkTarget
    }
}

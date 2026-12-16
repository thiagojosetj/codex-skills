#requires -Version 7.0
[CmdletBinding(SupportsShouldProcess)]
param([string]$Destino = (Join-Path $HOME '.agents/skills'))
$ErrorActionPreference = 'Stop'
if (!$IsWindows) { throw 'Este instalador usa junções de diretório do Windows.' }
$Destino = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destino)
$fonte = Join-Path $PSScriptRoot '../skills' -Resolve
$permitidas = @(
    'continuar-desenvolvimento', 'revisar-prs-abertos', 'mapear-worktrees', 'preparar-aceite',
    'passar-chat', 'minhas-pendencias', 'validar-entrega', 'conferir-versao',
    'conciliar-jira', 'avaliar-integracao'
)
$auxiliares = @{
    'mapear-worktrees' = @('inventario.py')
    'validar-entrega' = @('validar.py', 'perfis.py', 'relatorios.py', 'versao.py')
    'revisar-prs-abertos' = @('acompanhar.py')
    'conciliar-jira' = @('conciliar.py')
}
# Confira o lote inteiro antes de criar o primeiro vínculo.
$pendentes = foreach ($nome in $permitidas) {
    $origem = Join-Path $fonte $nome
    $fontes = @('SKILL.md', 'agents/openai.yaml')
    foreach ($arquivoPython in $auxiliares[$nome]) { $fontes += "scripts/$arquivoPython" }
    foreach ($relativo in $fontes) {
        $arquivo = Join-Path $origem $relativo
        if (!(Test-Path -LiteralPath $arquivo -PathType Leaf) -or !(Get-Item -LiteralPath $arquivo).Length) {
            throw "Fonte incompleta em $arquivo"
        }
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

#requires -Version 7.0
[CmdletBinding(SupportsShouldProcess, DefaultParameterSetName = 'Aplicativos')]
param(
    [Parameter(ParameterSetName = 'Aplicativos')]
    [ValidateSet('Codex', 'ClaudeCode', 'Antigravity', 'Todos')]
    [string]$Aplicativo = 'Codex',
    [Parameter(ParameterSetName = 'Aplicativos')]
    [ValidateNotNullOrEmpty()]
    [string]$RaizUsuario = $HOME,
    [Parameter(ParameterSetName = 'Pasta', Position = 0, Mandatory)]
    [ValidateNotNullOrEmpty()]
    [string]$Destino
)
$ErrorActionPreference = 'Stop'
if (!$IsWindows) { throw 'Este instalador usa junções de diretório do Windows.' }
$catalogos = [ordered]@{}
if ($PSCmdlet.ParameterSetName -eq 'Pasta') {
    $catalogos['Pasta'] = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destino)
} else {
    $raiz = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($RaizUsuario)
    $caminhos = [ordered]@{
        Codex = '.agents/skills'
        ClaudeCode = '.claude/skills'
        Antigravity = '.gemini/config/skills'
    }
    foreach ($app in $caminhos.Keys) {
        if ($Aplicativo -in @('Todos', $app)) { $catalogos[$app] = Join-Path $raiz $caminhos[$app] }
    }
}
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
# Confira todas as fontes e catálogos antes de criar o primeiro vínculo.
foreach ($nome in $permitidas) {
    $origem = Join-Path $fonte $nome
    $fontes = @('SKILL.md', 'agents/openai.yaml')
    foreach ($arquivoPython in $auxiliares[$nome]) { $fontes += "scripts/$arquivoPython" }
    foreach ($relativo in $fontes) {
        $arquivo = Join-Path $origem $relativo
        if (!(Test-Path -LiteralPath $arquivo -PathType Leaf) -or !(Get-Item -LiteralPath $arquivo).Length) {
            throw "Fonte incompleta em $arquivo"
        }
    }
}
$pendentes = foreach ($app in $catalogos.Keys) {
    $pasta = $catalogos[$app]
    for ($pai = $pasta; $pai; $pai = Split-Path -Parent $pai) {
        if (Test-Path -LiteralPath $pai -PathType Leaf) {
            throw "Conflito em $pai. Local preservado."
        }
    }
    foreach ($nome in $permitidas) {
        $origem = Join-Path $fonte $nome
        $alvo = Join-Path $pasta $nome
        $item = Get-Item -LiteralPath $alvo -Force -ErrorAction SilentlyContinue
        if ($item) {
            if ($item.LinkType -eq 'Junction' -and $item.LinkTarget -eq $origem) {
                Write-Host "Já instalado em $alvo"
                continue
            }
            throw "Conflito em $alvo. Local preservado."
        }
        [pscustomobject]@{ Pasta = $pasta; Alvo = $alvo; Origem = $origem }
    }
}
foreach ($link in $pendentes) {
    if ($PSCmdlet.ShouldProcess($link.Alvo, "Vincular a $($link.Origem)")) {
        [void][IO.Directory]::CreateDirectory($link.Pasta)
        New-Item -ItemType Junction -Path $link.Alvo -Target $link.Origem -ErrorAction Stop |
            Select-Object FullName, LinkType, LinkTarget
    }
}

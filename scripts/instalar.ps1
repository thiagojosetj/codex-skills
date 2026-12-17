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
    [string]$Destino,
    [switch]$Verificar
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
$arquivos = @{}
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
    $arquivos[$nome] = $fontes
    # O catálogo usa cabeçalho simples com um nome e uma descrição por linha.
    $texto = Get-Content -LiteralPath (Join-Path $origem 'SKILL.md') -Encoding utf8 -Raw
    $partes = $texto -split '(?m)^---\r?$', 3
    if ($partes.Count -ne 3 -or $partes[0] -or !$partes[2].Trim() -or
        $partes[1] -cnotmatch "(?m)^name: +$nome\s*$" -or
        $partes[1] -cnotmatch '(?m)^description: +\S' -or
        $partes[1] -match '(?m)^(disable-slash-command|disable-model-invocation): +true\b|^user-invocable: +false\b') {
        throw "Metadados incompatíveis com a descoberta das skills em $origem"
    }
}
$prefixos = @{ Codex = '$'; ClaudeCode = '/'; Antigravity = '/'; Pasta = '' }
# Uma skill pode ocultar um comando antigo com o mesmo nome no menu de barras.
$legados = @{ ClaudeCode = '.claude/commands'; Antigravity = '.gemini/config/global_workflows' }
$resultado = foreach ($app in $catalogos.Keys) {
    $pasta = $catalogos[$app]
    for ($pai = $pasta; $pai; $pai = Split-Path -Parent $pai) {
        if (Test-Path -LiteralPath $pai -PathType Leaf) {
            throw "Conflito em $pai. Local preservado."
        }
    }
    foreach ($nome in $permitidas) {
        $origem = Join-Path $fonte $nome
        $alvo = Join-Path $pasta $nome
        if ($legados[$app]) {
            $comando = Join-Path $raiz $legados[$app] "$nome.md"
            if (Test-Path -LiteralPath $comando -PathType Leaf) {
                throw "Conflito em $comando. Comando existente preservado."
            }
        }
        $item = Get-Item -LiteralPath $alvo -Force -ErrorAction SilentlyContinue
        if ($item -and ($item.LinkType -ne 'Junction' -or $item.LinkTarget -ne $origem)) {
            throw "Conflito em $alvo. Local preservado."
        }
        if ($Verificar) {
            if (!$item) { throw "Vínculo ausente em $alvo" }
            foreach ($relativo in $arquivos[$nome]) {
                if (!(Test-Path -LiteralPath (Join-Path $alvo $relativo) -PathType Leaf)) {
                    throw "Arquivo inacessível em $alvo/$relativo"
                }
            }
            [pscustomobject]@{
                Aplicativo = $app
                Comando = $prefixos[$app] + $nome
                Arquivo = Join-Path $alvo 'SKILL.md'
                Origem = $origem
            }
        } elseif ($item) {
            Write-Host "Já instalado em $alvo"
        } else {
            [pscustomobject]@{ Pasta = $pasta; Alvo = $alvo; Origem = $origem }
        }
    }
}
# A lista de barras do Antigravity no Windows pode ignorar junções entre unidades.
# O manifesto aponta diretamente para a fonte e limita a descoberta aos nomes escolhidos.
if ($catalogos.Contains('Antigravity')) {
    $manifesto = Join-Path $raiz '.gemini/config/skills.json'
    $caminho = $fonte.Replace('\', '/')
    $entrada = [ordered]@{ path = $caminho; include_only = $permitidas }
    $existente = Get-Item -LiteralPath $manifesto -Force -ErrorAction SilentlyContinue
    if ($existente) {
        if ($existente.PSIsContainer -or $existente.LinkType) {
            throw "Conflito em $manifesto. Local preservado."
        }
        $dados = Get-Content -LiteralPath $manifesto -Encoding utf8 -Raw | ConvertFrom-Json
        $itens = @($dados.entries | Where-Object {
            $_.path -is [string] -and $_.path.Replace('\', '/').TrimEnd('/') -eq $caminho
        })
        if ($itens.Count -ne 1 -or @($permitidas | Where-Object {
            $_ -cin $itens[0].exclude -or ($null -ne $itens[0].include_only -and $_ -cnotin $itens[0].include_only)
        }).Count) {
            $sugestao = $entrada | ConvertTo-Json -Depth 4 -Compress
            throw "Conflito em $manifesto. Arquivo preservado. Confira a entrada em entries para $sugestao"
        }
    } elseif ($Verificar) {
        throw "Manifesto ausente em $manifesto"
    } elseif ($PSCmdlet.ShouldProcess($manifesto, 'Registrar as dez skills no Antigravity')) {
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $manifesto))
        $json = @{ entries = @($entrada) } | ConvertTo-Json -Depth 5
        [void](New-Item -ItemType File -Path $manifesto -Value $json -ErrorAction Stop)
    }
}
if ($Verificar) { return $resultado }
foreach ($link in $resultado) {
    if ($PSCmdlet.ShouldProcess($link.Alvo, "Vincular a $($link.Origem)")) {
        [void][IO.Directory]::CreateDirectory($link.Pasta)
        New-Item -ItemType Junction -Path $link.Alvo -Target $link.Origem -ErrorAction Stop |
            Select-Object FullName, LinkType, LinkTarget
    }
}

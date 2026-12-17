#requires -Version 7.0
$ErrorActionPreference = 'Stop'
$raiz = Join-Path $PSScriptRoot '..' -Resolve
$temp = [IO.Directory]::CreateTempSubdirectory('codex-catalogos-').FullName
$perfil = Join-Path $temp 'Perfil de teste'
$clone = Join-Path $temp 'Cópia das skills'
$catalogos = @{
    Codex = '.agents/skills'
    ClaudeCode = '.claude/skills'
    Antigravity = '.gemini/config/skills'
}

function Assert-RecusaDoInstalador([scriptblock]$Acao, [string]$Erro) {
    try { & $Acao } catch {
        if ($_.Exception.Message -notlike "$Erro*") { throw }
        return
    }
    throw "Esperava a recusa com mensagem '$Erro'"
}

try {
    # Modifique só uma cópia descartável, inclusive ao simular atualizações das fontes.
    [void][IO.Directory]::CreateDirectory((Join-Path $clone 'scripts'))
    $instalar = Join-Path $clone 'scripts/instalar.ps1'
    Copy-Item -LiteralPath (Join-Path $raiz 'scripts/instalar.ps1') -Destination $instalar
    Copy-Item -LiteralPath (Join-Path $raiz 'skills') -Destination (Join-Path $clone 'skills') -Recurse
    $nomes = @(Get-ChildItem -LiteralPath (Join-Path $clone 'skills') -Directory).Name
    if ($nomes.Count -ne 10) { throw 'Esperadas dez fontes' }
    $todos = @{ Aplicativo = 'Todos'; RaizUsuario = $perfil }
    & $instalar @todos -WhatIf
    Assert-RecusaDoInstalador { & $instalar @todos -Verificar } 'Vínculo ausente'
    if (Test-Path -LiteralPath $perfil) { throw 'Simulação ou verificação gravou no perfil' }

    # Atualize um perfil com Codex e uma skill alheia, sem recriar os vínculos iniciais.
    if (@(& $instalar -RaizUsuario $perfil).Count -ne 10) { throw 'O padrão deve instalar só no Codex' }
    $externa = Join-Path $perfil '.claude/skills/alheia'
    [void][IO.Directory]::CreateDirectory($externa)
    $marcador = Join-Path $externa 'SKILL.md'
    Set-Content -LiteralPath $marcador -Value 'preservar'
    if (@(& $instalar @todos 6>$null).Count -ne 20) { throw 'Expansão incorreta dos catálogos' }
    if (@(& $instalar @todos 6>$null).Count) { throw 'Recriou junções na segunda instalação' }
    if ((Get-Content -LiteralPath $marcador) -ne 'preservar') { throw 'Alterou skill alheia' }

    $script = 'validar-entrega/scripts/validar.py'
    Add-Content -LiteralPath (Join-Path $clone 'skills' $script) -Value '# atualização local'
    if (@(& $instalar @todos -Verificar).Count -ne 30) { throw 'Verificação incompleta' }
    foreach ($app in $catalogos.Keys) {
        $pasta = Join-Path $perfil $catalogos[$app]
        $prefixo = if ($app -eq 'Codex') { '$' } else { '/' }
        $lista = @(& $instalar -Aplicativo $app -RaizUsuario $perfil -Verificar)
        if ($lista.Count -ne 10) { throw "Esperados dez comandos em $app" }
        foreach ($nome in $nomes) {
            $item = @($lista | Where-Object Comando -ceq "$prefixo$nome")
            $fonte = Join-Path $clone 'skills' $nome
            $alvo = Join-Path $pasta $nome
            if ($item.Count -ne 1 -or $item[0].Aplicativo -ne $app -or
                $item[0].Arquivo -ne (Join-Path $alvo 'SKILL.md') -or
                (Get-Item -LiteralPath $alvo).LinkTarget -ne $fonte) {
                throw "Descoberta incompatível de $nome em $app"
            }
            $texto = Get-Content -LiteralPath $item[0].Arquivo -Raw -Encoding utf8
            foreach ($link in [regex]::Matches($texto, '\]\((scripts/[^)]+)\)')) {
                $arquivo = Join-Path $alvo $link.Groups[1].Value
                if (!(Test-Path -LiteralPath $arquivo -PathType Leaf)) { throw "Link inválido em $arquivo" }
            }
        }
        if ((Get-Content -LiteralPath (Join-Path $pasta $script) -Tail 1) -ne '# atualização local') {
            throw "Atualização não propagada ao $app"
        }
    }
    'OK: dez comandos em cada aplicativo, 30 vínculos e atualização da fonte'
} finally {
    $local = (Resolve-Path -LiteralPath $temp).ProviderPath
    $pai = (Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath.TrimEnd('\')
    if ($local -ne $temp -or (Split-Path -Parent $local) -ne $pai -or
        (Split-Path -Leaf $local) -notlike 'codex-catalogos-*') { throw 'Diretório temporário inesperado' }
    Remove-Item -LiteralPath $local -Recurse -Force
}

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

    # Não crie nem o primeiro catálogo se o último tiver um conflito.
    foreach ($obstaculo in @(
        '.gemini/config',
        '.gemini/config/skills/avaliar-integracao/SKILL.md',
        '.gemini/config/global_workflows/avaliar-integracao.md',
        '.claude/commands/avaliar-integracao.md'
    )) {
        $pastaTeste = Join-Path $temp ([guid]::NewGuid().ToString())
        $arquivo = Join-Path $pastaTeste $obstaculo
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $arquivo))
        Set-Content -LiteralPath $arquivo -Value 'preservar'
        Assert-RecusaDoInstalador { & $instalar -RaizUsuario $pastaTeste -Aplicativo Todos } 'Conflito em'
        if ((Test-Path -LiteralPath (Join-Path $pastaTeste '.agents')) -or
            (Get-Content -LiteralPath $arquivo) -ne 'preservar') { throw "Conflito ignorado em $obstaculo" }
    }
    $terceiro = Join-Path $temp 'origem alheia'
    [void][IO.Directory]::CreateDirectory($terceiro)
    $conflito = Join-Path $perfil '.claude/skills/validar-entrega'
    [void][IO.Directory]::CreateDirectory((Split-Path -Parent $conflito))
    [void](New-Item -ItemType Junction -Path $conflito -Target $terceiro)
    Assert-RecusaDoInstalador { & $instalar @todos } 'Conflito em'
    if ((Get-Item -LiteralPath $conflito).LinkTarget -ne $terceiro) { throw 'Substituiu junção alheia' }
    [IO.Directory]::Delete($conflito)

    # Atualize um perfil com Codex e uma skill alheia, sem recriar os vínculos iniciais.
    if (@(& $instalar -RaizUsuario $perfil).Count -ne 10) { throw 'O padrão deve instalar só no Codex' }
    $externa = Join-Path $perfil '.claude/skills/alheia'
    [void][IO.Directory]::CreateDirectory($externa)
    $marcador = Join-Path $externa 'SKILL.md'
    Set-Content -LiteralPath $marcador -Value 'preservar'
    if (@(& $instalar @todos 6>$null).Count -ne 20) { throw 'Expansão incorreta dos catálogos' }
    if (@(& $instalar @todos 6>$null).Count) { throw 'Recriou junções na segunda instalação' }
    if ((Get-Content -LiteralPath $marcador) -ne 'preservar') { throw 'Alterou skill alheia' }

    $manifesto = Join-Path $perfil '.gemini/config/skills.json'
    $dados = Get-Content -LiteralPath $manifesto -Raw -Encoding utf8 | ConvertFrom-Json
    $entrada = $dados.entries[0]
    if ($dados.entries.Count -ne 1 -or $entrada.path -ne (Join-Path $clone 'skills').Replace('\', '/') -or
        (Compare-Object $nomes $entrada.include_only -CaseSensitive)) {
        throw 'Manifesto do Antigravity aponta para outra origem ou para comandos incorretos'
    }
    $externo = @{ path = 'C:/outras/skills' }
    $dados.entries += $externo
    $comTerceiros = $dados | ConvertTo-Json -Depth 6
    Set-Content -LiteralPath $manifesto -Value $comTerceiros -NoNewline
    & $instalar @todos 6>$null
    if ((Get-Content -LiteralPath $manifesto -Raw) -cne $comTerceiros) { throw 'Reescreveu manifesto existente' }
    $entrada | Add-Member -NotePropertyName exclude -NotePropertyValue @('validar-entrega')
    foreach ($alteracao in @($dados, @{entries = @($externo)})) {
        $json = $alteracao | ConvertTo-Json -Depth 6
        Set-Content -LiteralPath $manifesto -Value $json -NoNewline
        Assert-RecusaDoInstalador { & $instalar @todos 6>$null } 'Conflito em'
        Assert-RecusaDoInstalador { & $instalar @todos -Verificar } 'Conflito em'
        if ((Get-Content -LiteralPath $manifesto -Raw) -cne $json) { throw 'Alterou manifesto em conflito' }
    }
    Set-Content -LiteralPath $manifesto -Value $comTerceiros -NoNewline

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
    $entrada = Join-Path $clone 'skills/validar-entrega/SKILL.md'
    $original = Get-Content -LiteralPath $entrada -Raw -Encoding utf8
    foreach ($campo in @('disable-slash-command: true', 'user-invocable: false', 'disable-model-invocation: true')) {
        $alterado = $original.Replace('name: validar-entrega', ('name: validar-entrega' + [Environment]::NewLine + $campo))
        Set-Content -LiteralPath $entrada -Value $alterado -Encoding utf8
        Assert-RecusaDoInstalador { & $instalar @todos -Verificar } 'Metadados incompatíveis'
    }
    Set-Content -LiteralPath $entrada -Value $original -Encoding utf8 -NoNewline
    Remove-Item -LiteralPath (Join-Path $clone 'skills' $script)
    Assert-RecusaDoInstalador { & $instalar @todos -Verificar } 'Fonte incompleta'
    'OK: dez comandos em cada aplicativo, 30 vínculos e atualização da fonte'
} finally {
    $local = (Resolve-Path -LiteralPath $temp).ProviderPath
    $pai = (Resolve-Path -LiteralPath ([IO.Path]::GetTempPath())).ProviderPath.TrimEnd('\')
    if ($local -ne $temp -or (Split-Path -Parent $local) -ne $pai -or
        (Split-Path -Leaf $local) -notlike 'codex-catalogos-*') { throw 'Diretório temporário inesperado' }
    Remove-Item -LiteralPath $local -Recurse -Force
}

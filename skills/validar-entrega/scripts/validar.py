"""Planeje verificações locais ou execute o perfil conferido na worktree indicada."""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from xml.etree.ElementTree import ParseError

from perfis import identificar, plano
from relatorios import assinaturas, resumir
from versao import versao


def docker_local():
    """Não inicie o Docker nem use um daemon remoto para testes."""
    def docker(*args):
        return subprocess.check_output(
            ["docker", *args], stderr=subprocess.DEVNULL, timeout=15,
        ).decode().strip()
    try:
        host = os.getenv("DOCKER_HOST")
        if not host or os.getenv("DOCKER_CONTEXT"):
            host = docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}")
        return host.startswith(("npipe://", "unix://")) and bool(
            docker("info", "--format", "{{.ServerVersion}}"))
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return False


def executar(raiz, etapa, detalhes):
    saida = sys.stderr if detalhes else subprocess.DEVNULL
    cmd = list(etapa.comando)
    pasta = (raiz / etapa.pasta).resolve()
    if cmd[0].startswith(("./", ".\\")):
        cmd[0] = str(pasta / cmd[0])
    try:
        return subprocess.run(
            cmd, cwd=pasta, stdin=subprocess.DEVNULL,
            stdout=saida, stderr=saida, env={**os.environ, "CI": "true", "PYTHONDONTWRITEBYTECODE": "1"},
        ).returncode
    except OSError:
        return None


def validar(raiz, rodar=False, detalhes=False, esperado=None):
    perfil = identificar(raiz)
    etapas = list(plano(raiz, perfil))
    inicio = versao(raiz)
    dados = {"perfil": perfil, "versao": inicio, "etapas": []}
    if not rodar:
        return dict(dados, status="plano", etapas=[asdict(e) for e in etapas]), 0
    if esperado and inicio["hash"] != esperado:
        return dict(dados, status="versao_alterada"), 4

    antes = assinaturas(raiz, perfil)
    estados = {}
    for etapa in etapas:
        if etapa.alternativa_de:
            if estados[etapa.alternativa_de] == "ok":
                continue
            if etapa.nome in ("sem_docker", "unitarios") and estados[etapa.alternativa_de] != "sem_docker":
                continue
            if etapa.nome == "frontend" and estados.get("sem_docker") == "ok":
                continue
        registro = asdict(etapa)
        print(f"[{perfil}] {etapa.nome}", file=sys.stderr, flush=True)
        t0 = time.monotonic()
        if etapa.docker and not docker_local():
            estado = "sem_docker"
        else:
            codigo = executar(raiz, etapa, detalhes)
            registro["codigo"] = codigo
            estado = "indisponivel" if codigo is None else "falhou" if codigo else "ok"
        estados[etapa.nome] = estado
        registro.update(status=estado, segundos=round(time.monotonic() - t0, 2))
        dados["etapas"].append(registro)
        if versao(raiz) != inicio:
            return dict(dados, status="versao_alterada"), 4

    try:
        relatorios, falhas, pendencias = resumir(raiz, perfil, antes)
    except (OSError, ParseError, ValueError, KeyError):
        relatorios, falhas, pendencias = {}, [], ["Relatório inválido ou ilegível"]
    dados.update(relatorios=relatorios, falhas=falhas, pendencias=pendencias)
    if falhas or "falhou" in estados.values():
        return dict(dados, status="falhou"), 1
    if pendencias or not estados or any(s != "ok" for s in estados.values()):
        return dict(dados, status="parcial"), 3
    return dict(dados, status="ok"), 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raiz", type=Path, help="Raiz de uma cópia Git confiável")
    parser.add_argument("--executar", action="store_true", help="Rodar verificações além de planejar")
    parser.add_argument("--detalhes", action="store_true", help="Enviar logs locais para stderr")
    parser.add_argument("--hash", help="Cancelar antes dos testes se a versão diferir do plano")
    opts = parser.parse_args()
    try:
        resultado, codigo = validar(opts.raiz.resolve(strict=True), opts.executar,
                                    opts.detalhes, opts.hash)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as erro:
        aviso = str(erro) if type(erro) is ValueError else "Confira a cópia, o Git e os arquivos do perfil."
        resultado, codigo = {"status": "erro", "motivo": aviso}, 2
    print(json.dumps(resultado, indent=2))
    return codigo


if __name__ == "__main__":
    sys.exit(main())

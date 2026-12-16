"""Percorra o fluxo completo com Git local, build sintético e respostas simuladas."""
import json
from argparse import Namespace
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

import test_jira as jira
import test_prs as api
import test_validacao as local


class Entrega(unittest.TestCase):
    @unittest.skipUnless(shutil.which("pwsh"), "Requer PowerShell 7 para executar o perfil de teste")
    def test_da_copia_limpa_ate_a_segunda_conciliacao(self):
        repo = local.Checkout()
        repo.setUp()
        self.addCleanup(repo.doCleanups)
        repo.iniciar()
        repo.gravar("backend/pom.xml")
        repo.gravar("frontend/package.json", "{}")
        repo.gravar(".gitignore", "backend/target/\n")
        repo.gravar("scripts/check.ps1", f"""
$ErrorActionPreference = 'Stop'
[void](New-Item -Path backend/target/surefire-reports -ItemType Directory -Force)
Set-Content -Path '{local.SUITE}' -Value '{local.PASS}' -Encoding utf8
""")
        repo.git("add", ".")
        repo.git("commit", "-m", "build sintetico")
        script = local.SCRIPTS / "validar.py"
        plano = json.loads(subprocess.check_output([sys.executable, "-B", str(script), str(repo.root)]))
        with patch.object(local.validar, "docker_local", return_value=True):
            rel, code = local.validar.validar(repo.root, True, esperado=plano["versao"]["hash"])
        self.assertEqual(code, 0)
        self.assertEqual(rel["relatorios"]["surefire"]["tests"], 3)
        sha = rel["versao"]["head"]
        self.assertEqual(sha, rel["versao"]["id"])

        merged = api.detail(state="MERGED", mergeCommit=dict(oid=sha, statusCheckRollup=dict(state="SUCCESS")))
        run = dict(event="push", head_sha=sha, head_branch="main", id=15,
                   repository=dict(full_name=api.REPO), status="completed", conclusion="success")
        args = Namespace(repo=api.REPO, pr=[7], excluir=[], autor=None,
                         workflow="ci.yml", rodadas=1, intervalo=60)
        fake = subprocess.CompletedProcess([], 0, json.dumps(dict(total_count=1, workflow_runs=[run])).encode())
        with patch.object(api.prs, "query", return_value=merged), patch.object(api.prs.subprocess, "run", return_value=fake):
            monitor = api.prs.monitor(args)

        pr = dict(repo=api.REPO, numero=7, destino="main", workflow="ci.yml", relatorio=monitor)
        tarefa = jira.tarefa(versao=sha, criterios=["testes_locais"], evidencias=[],
                             aceite_obrigatorio=True, validacao=rel, pr=pr)
        roteiro = repo.gravar(".git/guia.md", jira.GUIA)

        def conferir():
            entrada = json.dumps(dict(site="demo.invalid", itens=[tarefa])).encode()
            return json.loads(subprocess.check_output(
                [sys.executable, "-B", str(jira.SCRIPT), "--guia", str(roteiro)], input=entrada))

        item, = conferir()
        self.assertIn("sem_prova:aceite", item["pendencias"])
        self.assertNotIn("estado", item["acoes"])
        tarefa["registros"].extend(item["acoes"]["registrar"])
        tarefa["evidencias"].append(jira.prova("aceite", versao=sha, tipo="humano"))
        decisao = conferir()[0]["acoes"]
        self.assertEqual(decisao["estado"], "Concluído")
        self.assertEqual(len(decisao["registrar"]), 1)
        tarefa["registros"].extend(decisao["registrar"])
        tarefa["estado"] = decisao["estado"]
        self.assertEqual(conferir(), [])


if __name__ == "__main__":
    unittest.main()

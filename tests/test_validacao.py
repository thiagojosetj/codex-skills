"""Validação local com projetos sintéticos, sem redes ou builds dos aplicativos do dono."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/validar-entrega/scripts"
sys.path.insert(0, str(SCRIPTS))
import validar
from perfis import Etapa, GRADLE, identificar, plano
from relatorios import PIT, LINT, assinaturas, resumir
from versao import versao

SUITE = "backend/target/surefire-reports/TEST-app.xml"
PASS = '<testsuite tests="3" skipped="0" failures="0" errors="0"/>'


class Checkout(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix="versão local ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def gravar(self, nome, valor=""):
        path = self.root / nome
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(valor, encoding="utf-8")
        return path

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=Demo",
                        "-c", "user.email=demo@example.invalid", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=disabled", *args], check=True, capture_output=True)

    def iniciar(self):
        self.git("init", "-b", "main")
        self.gravar("exemplo.txt", "base")
        self.git("add", "exemplo.txt")
        self.git("commit", "-m", "fixture")

    def test_versao_distingue_conteudo_indice_e_novos(self):
        self.iniciar()
        resultados = [versao(self.root)]
        for texto in ["novo", "outra versão"]:
            self.gravar("exemplo.txt", texto)
            resultados.append(versao(self.root))
        self.git("add", "exemplo.txt")
        resultados.append(versao(self.root))
        self.gravar("rascunho.txt", "extra")
        resultados.append(versao(self.root))
        self.assertFalse(resultados[0]["local"])
        self.assertEqual(resultados[0]["id"], resultados[0]["head"])
        self.assertEqual(len({r["id"] for r in resultados}), 5)
        self.assertTrue(all(r["id"] == "local:" + r["hash"] for r in resultados[1:]))
        self.assertEqual(len({r["hash"] for r in resultados}), 5)
        self.assertEqual(len({r["head"] for r in resultados}), 1)

    def test_perfis_e_alternativas(self):
        with self.assertRaises(ValueError):
            identificar(self.root)
        self.gravar("backend/mvnw")
        self.gravar("frontend/package.json", '{"scripts": {}}')
        self.gravar("compose.yaml")
        self.gravar(".java-version")
        etapas = list(plano(self.root, identificar(self.root)))
        self.assertEqual(etapas[1].alternativa_de, "backend")
        self.assertEqual(etapas[1].comando[-1], "test")
        for nome in ("scripts/verify.ps1", "backend/pom.xml", "scripts/backup/test_backup.py",
                     "backend/src/test/resources/review-demo/review.js"):
            self.gravar(nome)
        etapas = list(plano(self.root, identificar(self.root)))
        self.assertIn("sintaxe_demo", [e.nome for e in etapas])
        self.assertNotIn("js", [e.nome for e in etapas])

    def test_wrapper_executado_na_pasta_correta(self):
        if sys.platform == "win32":
            self.gravar("android-app/gradlew.bat", "@exit /b 37\n")
        else:
            self.gravar("android-app/gradlew", "#!/bin/sh\nexit 37\n").chmod(0o755)
        step = Etapa("android", (GRADLE,), "android-app")
        self.assertEqual(validar.executar(self.root, step, False), 37)

    def test_relatorios_exigem_provas_novas(self):
        self.gravar(SUITE, PASS)
        self.gravar(PIT, '<mutations><mutation status="SURVIVED"/></mutations>')
        meta, falhas, faltam = resumir(self.root, "gastos", {})
        self.assertEqual(meta["surefire"]["tests"], 3)
        self.assertEqual(meta["pit"], {"SURVIVED": 1})
        self.assertFalse(falhas or faltam)
        antes = assinaturas(self.root, "gastos")
        self.assertEqual(len(resumir(self.root, "gastos", antes)[2]), 2)
        self.gravar(SUITE, PASS.replace('skipped="0"', 'skipped="1"'))
        self.assertTrue(resumir(self.root, "gastos", {})[1])

    def test_piso_pit_gradle(self):
        for detectadas in (18, 19):
            xml = '<mutation detected="true" status="KILLED"/>' * detectadas
            xml += '<mutation detected="false" status="SURVIVED"/>' * (20 - detectadas)
            self.gravar("domain/build/reports/pitest/mutations.xml",
                        "<mutations>" + xml + "</mutations>")
            meta, falhas, faltam = resumir(self.root, "gradle", {})
            self.assertEqual(meta["pit_detectadas"], detectadas)
            self.assertEqual(bool(falhas), detectadas == 18)
            self.assertFalse(faltam)

    def test_lint_informativo_e_bloqueante(self):
        self.gravar(LINT, '<issues><issue id="AndroidGradlePluginVersion"/></issues>')
        self.assertFalse(resumir(self.root, "android", {})[1])
        self.gravar(LINT, '<issues><issue id="X"/></issues>')
        self.assertTrue(resumir(self.root, "android", {})[1])

    def carteira(self):
        self.iniciar()
        self.gravar("scripts/check.ps1", "param([switch]$SkipDocker)")
        self.gravar("backend/pom.xml")
        self.gravar("frontend/package.json", "{}")

    def test_plano_e_mudanca_antes_da_execucao(self):
        self.carteira()
        with patch.object(validar, "executar") as run:
            info, codigo = validar.validar(self.root)
            self.assertEqual((codigo, info["status"]), (0, "plano"))
            self.gravar("novo.txt", "mudou")
            self.assertEqual(validar.validar(self.root, True, esperado=info["versao"]["hash"])[1], 4)
            run.assert_not_called()

    @patch.object(validar, "docker_local", return_value=False)
    def test_sem_docker_nunca_da_sucesso_total(self, _):
        self.carteira()
        with patch.object(validar, "executar", return_value=0):
            info, codigo = validar.validar(self.root, True)
        self.assertEqual(codigo, 3)
        self.assertEqual([i["nome"] for i in info["etapas"]], ["completa", "sem_docker"])

    @patch.object(validar, "docker_local", return_value=True)
    def test_falha_principal_nao_impede_frontend(self, _):
        self.carteira()
        with patch.object(validar, "executar", side_effect=[1, 0]):
            info, codigo = validar.validar(self.root, True)
        self.assertEqual(codigo, 1)
        self.assertEqual(info["etapas"][-1]["nome"], "frontend")

    @patch.object(validar, "docker_local", return_value=True)
    def test_edicao_durante_testes_invalida_resultados(self, _):
        self.carteira()

        def editar(*args):
            self.gravar("exemplo.txt", "edição simultânea")
            return 0

        with patch.object(validar, "executar", side_effect=editar):
            self.assertEqual(validar.validar(self.root, True)[1], 4)


if __name__ == "__main__":
    unittest.main()

"""Reconciliação local com quadro e evidências fictícias."""
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/conciliar-jira/scripts/conciliar.py"
conciliar = runpy.run_path(str(SCRIPT))["conciliar"]
GUIA = """## Quadro Jira dos projetos
O [quadro Projetos pessoais](https://demo.invalid/board) contém duas seções.
| Projeto | Sigla | Épico | Rótulo |
|---|---|---|---|
| App | `APP` | [APP-1](https://demo.invalid/browse/APP-1) | `aplicacao` |
| Web | `WEB` | [WEB-9](https://demo.invalid/browse/WEB-9) | `web` |
## Outra seção
| Outro | `DEV` | [DEV-1](https://outro.invalid/browse/DEV-1) | `ignorar` |
"""


def prova(criterio="C1", versao="abc", tipo="teste", resultado="ok"):
    return dict(criterio=criterio, versao=versao, tipo=tipo, resultado=resultado, ref="execucao-5")


def tarefa(**alteracoes):
    item = dict(chave="APP-2", estado="Testes", pai="APP-1", rotulos=["aplicacao", "extra"],
                etapa="entregue", versao="abc", criterios=["C1"], aceite_obrigatorio=False,
                evidencias=[prova()], registros=[])
    return {**item, **alteracoes}


def plano(*itens):
    return conciliar(dict(site="demo.invalid", itens=list(itens)), GUIA)


class TestJira(unittest.TestCase):
    def test_escolher_canal_pelo_host_sem_expor_outros_sites(self):
        with TemporaryDirectory() as tmp:
            guia = Path(tmp) / "guia.md"
            url = "https://demo.invalid/jira/people/test%3A1/boards/5"
            guia.write_text(GUIA.replace("https://demo.invalid/board", url), encoding="utf-8")
            cmd = [sys.executable, "-B", str(SCRIPT), "--guia", str(guia), "--acesso", "WEB"]
            rota = json.loads(subprocess.check_output(cmd, input=b"ignorar"))
            self.assertEqual(rota["verificar"], "navegador")
            self.assertEqual(rota["quadro"], url)
            self.assertEqual(rota["projetos"], {
                "WEB": dict(pai="WEB-9", rotulo="web", epico="https://demo.invalid/browse/WEB-9")})
            outro = cmd + ["--site-conectado", "demo.invalid.outro.invalid"]
            self.assertEqual(json.loads(subprocess.check_output(outro)), rota)
            ambos = outro + ["--site-conectado", "DEMO.INVALID"]
            self.assertEqual(json.loads(subprocess.check_output(ambos)), {**rota, "verificar": "conector"})

    def test_recusar_guia_ambiguo_ou_fora_do_escopo(self):
        acesso = runpy.run_path(str(SCRIPT))["acesso"]
        for guia in [GUIA.replace("https:", "http:"),
                     GUIA.replace("/board)", "/board?campo=privado)"),
                     GUIA.replace("duas", "[quadro Projetos pessoais](https://demo.invalid/outro) duas")]:
            with self.assertRaises(ValueError):
                acesso(guia, ["WEB"], [])
        with self.assertRaises(ValueError):
            acesso(GUIA, ["APP", "DEV"], [])

    def test_perfil_pessoal_unico_sem_vazar_cadastro(self):
        with TemporaryDirectory() as tmp:
            guia = Path(tmp) / "guia.md"
            guia.write_text(GUIA, encoding="utf-8")
            cmd = [sys.executable, "-B", str(SCRIPT), "--guia", str(guia),
                   "--acesso", "APP", "--perfis-twg"]
            pessoal = dict(site="demo.invalid", domain="demo.invalid", environment="prod",
                           user="privado", name="conta-pessoal")
            outro = dict(pessoal, name="outro", site="outro.invalid", domain="outro.invalid")
            def consultar(perfis, *mais):
                entrada = json.dumps({"data": {"profiles": perfis}}).encode()
                saida = subprocess.check_output(cmd + list(mais), input=entrada)
                self.assertNotIn(b"privado", saida)
                self.assertNotIn(b"outro", saida)
                return json.loads(saida)
            canal = consultar([outro, pessoal])
            self.assertEqual((canal["verificar"], canal["perfil"]), ("twg", "conta-pessoal"))
            direto = consultar([pessoal], "--site-conectado", "demo.invalid")
            self.assertEqual(direto["verificar"], "conector")
            self.assertNotIn("perfil", direto)
            for perfis in [[outro], [pessoal, dict(pessoal, name="segunda")],
                           [dict(pessoal, environment="test")], [dict(pessoal, domain="outro.invalid")],
                           [dict(pessoal, name="--opcao")]]:
                fallback = consultar(perfis)
                self.assertEqual(fallback["verificar"], "navegador")
                self.assertNotIn("perfil", fallback)

    def test_aplicar_e_reler_nao_repete(self):
        item = tarefa(chave="WEB-2", pai=None, rotulos=["extra"], evidencias=[prova(), prova()])
        acoes = plano(item)[0]["acoes"]
        self.assertEqual(acoes["pai"], "WEB-9")
        self.assertEqual(acoes["adicionar_rotulo"], "web")
        self.assertEqual(acoes["estado"], "Concluído")
        self.assertEqual(len(acoes["registrar"]), 1)
        item.update(estado=acoes["estado"], pai=acoes["pai"], registros=list(acoes["registrar"]))
        item["rotulos"].append(acoes["adicionar_rotulo"])
        self.assertEqual(plano(item), [])

    def test_aceite_humano_da_mesma_versao(self):
        for aceite in [prova("aceite", "outro", "humano"), prova("aceite", tipo="teste")]:
            item = tarefa(estado="Em andamento", aceite_obrigatorio=True, evidencias=[prova(), aceite])
            self.assertEqual(plano(item)[0]["acoes"]["estado"], "Testes")
        item["evidencias"] = [prova(), prova("aceite", tipo="humano")]
        self.assertEqual(plano(item)[0]["acoes"]["estado"], "Concluído")

    def test_nao_concluir_com_lacunas(self):
        for item in [tarefa(criterios=[]), tarefa(criterios=["C1", "C2"]), tarefa(versao=None),
                     tarefa(evidencias=[prova(tipo="ci"), prova(tipo="merge")]),
                     tarefa(aceite_obrigatorio=None), tarefa(evidencias=[])]:
            with self.subTest(item=item):
                self.assertNotIn("estado", plano(item)[0]["acoes"])

    def test_provas_antigas_nao_reabrem_nem_sao_registradas(self):
        linha = plano(tarefa(estado="Concluído", evidencias=[prova(versao="antiga")]))[0]
        self.assertIn("versao_desatualizada:C1", linha["pendencias"])
        self.assertEqual(linha["acoes"], {})

    def test_reprovacao_devolve_para_execucao(self):
        item = tarefa(evidencias=[prova(resultado="falhou")])
        self.assertEqual(plano(item)[0]["acoes"]["estado"], "Em andamento")
        item["registros"] = list(plano(item)[0]["acoes"]["registrar"])
        item["estado"] = "Em andamento"
        self.assertEqual(plano(item)[0]["acoes"], {})

    def test_chaves_repetidas_e_duplicatas_suspeitas(self):
        dados = plano(tarefa(), tarefa(duplicatas=["APP-2"], chave="APP-3"),
                      tarefa(chave="APP-4"), tarefa(chave="APP-4"))
        self.assertEqual(len(dados), 3)
        for linha in dados:
            self.assertIn("possivel_duplicata", linha["pendencias"])
            self.assertEqual(linha["acoes"], {})

    def test_itens_independentes_e_sites(self):
        dados = plano({"chave": "APP-3", "acesso": False}, tarefa(chave="APP-1"),
                      tarefa(chave="DEV-2"), tarefa())
        self.assertEqual(dados[1]["acoes"]["estado"], "Concluído")
        self.assertEqual(dados[2]["pendencias"], ["sem_acesso"])
        for posicao in (0, 2, 3):
            self.assertEqual(dados[posicao]["acoes"], {})
        with self.assertRaises(ValueError):
            conciliar(dict(site="outro.invalid", itens=[tarefa()]), GUIA)
        with self.assertRaises(ValueError):
            conciliar(dict(site="demo.invalid", itens=[]), GUIA.replace("demo.invalid/browse", "externo.invalid/browse"))

    def test_relatorios_da_mesma_entrega(self):
        ver = dict(head="abc", id="abc", local=False, hash="123")
        val = dict(status="ok", versao=ver, perfil="demo", falhas=[], pendencias=[],
                   etapas=[{"status": "ok", "codigo": 0}])
        row = dict(repo="equipe/app", number=7, state="MERGED", merge="abc", base_branch="main",
                   unresolved=0, review="APPROVED", merge_ci="SUCCESS")
        pr = dict(repo="equipe/app", numero=7, destino="main", relatorio=dict(status="ok", prs=[row]))
        item = tarefa(criterios=["C1", "testes_locais"], validacao=val, pr=pr)
        acoes = plano(item)[0]["acoes"]
        self.assertEqual(acoes["estado"], "Concluído")
        self.assertEqual(len(acoes["registrar"]), 4)
        item.update(registros=list(acoes["registrar"]), estado="Concluído")
        self.assertEqual(plano(item), [])
        item["estado"] = "Testes"
        for campo, valor in [("merge_ci", "PENDING"), ("merge", "outra"), ("base_branch", "outra"),
                            ("unresolved", 1), ("review", "REVIEW_REQUIRED"), ("number", 8),
                            ("state", "OPEN")]:
            original = row[campo]
            row[campo] = valor
            self.assertNotIn("estado", plano(item)[0]["acoes"])
            row[campo] = original
        for bad in [dict(val, etapas=[dict(status="ok", codigo=1)]), dict(val, pendencias=None)]:
            self.assertNotIn("estado", plano(dict(item, validacao=bad))[0]["acoes"])
        row["merge_ci"] = "FAILURE"
        self.assertEqual(plano(item)[0]["acoes"]["estado"], "Em andamento")

    def test_ci_apenas_no_pr_exige_arvore_ponta_e_validacao_local(self):
        ver = dict(head="abc", id="abc", local=False, hash="123")
        val = dict(status="ok", versao=ver, perfil="demo", falhas=[], pendencias=[],
                   etapas=[{"status": "ok", "codigo": 0}])
        row = dict(repo="equipe/app", number=7, state="MERGED", merge="abc", base_branch="main",
                   head="a" * 40, head_tree="b" * 40, merge_tree="b" * 40,
                   ci="SUCCESS", unresolved=0, review=None, merge_ci=None)
        pr = dict(repo="equipe/app", numero=7, destino="main", head=row["head"],
                  relatorio=dict(status="ok", prs=[row]))
        item = tarefa(criterios=["C1", "testes_locais"], validacao=val, pr=pr)
        self.assertNotIn("estado", plano(item)[0]["acoes"])
        pr["ci_apenas_pr"] = True
        acoes = plano(item)[0]["acoes"]
        self.assertEqual(acoes["estado"], "Concluído")
        self.assertNotIn("ci", {v["tipo"] for v in acoes["registrar"].values()})
        for campo, valor in [("head", "d" * 40), ("ci", "PENDING"), ("merge_tree", "c" * 40),
                             ("head_tree", None), ("merge_ci", "ERROR")]:
            original = row[campo]
            row[campo] = valor
            self.assertNotIn("estado", plano(item)[0]["acoes"])
            row[campo] = original
        self.assertNotIn("estado", plano(tarefa(pr=pr))[0]["acoes"])
        pr["workflow"] = "ci.yml"
        self.assertIn("politica_ci_conflitante", plano(item)[0]["pendencias"])

    def test_ci_de_destino_exigida(self):
        row = dict(repo="equipe/app", number=7, state="MERGED", merge="abc", base_branch="main",
                   unresolved=0, review="APPROVED", merge_ci="SUCCESS")
        alvo = dict(repo="equipe/app", numero=7, destino="main", workflow="ci.yml",
                    relatorio=dict(status="ok", prs=[row]))
        item = tarefa(pr=alvo)
        self.assertNotIn("estado", plano(item)[0]["acoes"])
        row["destino"] = dict(sha="abc", branch="main", workflow="ci.yml", id=99,
                              status="completed", conclusion="failure")
        self.assertEqual(plano(item)[0]["acoes"]["estado"], "Em andamento")
        row["destino"]["conclusion"] = "success"
        self.assertEqual(plano(item)[0]["acoes"]["estado"], "Concluído")
        row["destino"]["sha"] = "outra"
        self.assertNotIn("estado", plano(item)[0]["acoes"])

    def test_revisao_manual_nao_substitui_relatorio_automatico(self):
        item = tarefa(criterios=["testes_locais"], evidencias=[prova("testes_locais", tipo="revisao")])
        self.assertNotIn("estado", plano(item)[0]["acoes"])

    def test_resultados_locais_ou_parciais_nao_aprovam_commit(self):
        for status, local, etapa in [("plano", False, "ok"), ("ok", True, "ok"),
                                     ("parcial", False, "ok"), ("ok", False, "falhou")]:
            ver = dict(id="abc", head="abc", local=local, hash="123")
            val = dict(status=status, versao=ver, etapas=[dict(status=etapa)], perfil="app")
            item = tarefa(criterios=["testes_locais"], validacao=val)
            self.assertEqual(plano(item)[0]["acoes"], {})

    def test_cli_arquivo_e_stdin(self):
        with TemporaryDirectory() as tmp:
            guia, arquivo = Path(tmp) / "guia.md", Path(tmp) / "itens.json"
            guia.write_text(GUIA, encoding="utf-8")
            arquivo.write_text(json.dumps(dict(site="demo.invalid", itens=[tarefa()])), encoding="utf-8-sig")
            cmd = [sys.executable, "-B", str(SCRIPT), "--guia", str(guia)]
            a = subprocess.check_output(cmd + [str(arquivo)])
            self.assertEqual(a, subprocess.check_output(cmd, input=arquivo.read_bytes()))
            self.assertEqual(json.loads(a), plano(tarefa()))
            erro = subprocess.run(cmd, input=b"{", capture_output=True)
            self.assertEqual(erro.returncode, 2)
            self.assertEqual(erro.stdout, b"")


if __name__ == "__main__":
    unittest.main()

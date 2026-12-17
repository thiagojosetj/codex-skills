"""Planeje ajustes no Jira pessoal a partir de observações locais. Não usa rede."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


GUIA = Path(__file__).resolve().parents[4] / "coordenador-codex" / "COORDENADOR.md"
CHAVE = re.compile(r"[A-Z][A-Z0-9]*-[1-9][0-9]*")
ESTADOS = ("A fazer", "Em andamento", "Testes", "Concluído")
ETAPAS = {"nao_iniciada": "A fazer", "em_execucao": "Em andamento", "entregue": "Testes"}


def ler_quadro(texto):
    """Leia apenas o link e a tabela do guia pessoal confirmado pelo usuário."""
    secao = texto.partition("## Quadro Jira dos projetos")[2].split("\n## ", 1)[0]
    links = re.findall(r"\[quadro Projetos pessoais\]\(([^)]+)\)", secao, re.I)
    if len(links) != 1:
        raise ValueError("Quadro pessoal ausente ou ambíguo no guia")
    link = re.fullmatch(r"https://([a-zA-Z0-9.-]+)/[a-zA-Z0-9_./%:-]+", links[0])
    if not link:
        raise ValueError("Use o link HTTPS do quadro sem parâmetros no guia")
    site = link[1].lower()
    projetos = {}
    for linha in secao.splitlines():
        if not linha.startswith("|") or "`" not in linha:
            continue
        campos = [parte.strip().strip("`") for parte in linha.strip("|").split("|")]
        if len(campos) != 4:
            raise ValueError("Tabela do quadro inválida")
        _, sigla, epico, rotulo = campos
        pai = epico.partition("]")[0].lstrip("[")
        if (not CHAVE.fullmatch(pai) or pai.split("-")[0] != sigla or not rotulo
                or sigla in projetos or epico != f"[{pai}](https://{site}/browse/{pai})"):
            raise ValueError("Mapeamento ambíguo ou fora do quadro pessoal")
        projetos[sigla] = (pai, rotulo)
    if not projetos:
        raise ValueError("Nenhum projeto mapeado")
    return site, projetos, links[0]


def quadro(texto):
    site, projetos, _ = ler_quadro(texto)
    return site, projetos


def acesso(guia, siglas, sites, perfis=None):
    """Escolha o canal que deve ser conferido. Não abre páginas nem concede acesso."""
    site, projetos, url = ler_quadro(guia)
    selecao = {}
    for sigla in siglas:
        if sigla not in projetos:
            raise ValueError("Projeto ausente no quadro pessoal")
        pai, rotulo = projetos[sigla]
        selecao[sigla] = dict(pai=pai, rotulo=rotulo, epico=f"https://{site}/browse/{pai}")
    rota = dict(site=site, quadro=url, projetos=selecao, verificar="navegador")
    if site in {s.lower() for s in sites}:
        rota.update(verificar="conector")
    elif perfis is not None:
        # Ignore o perfil padrão. Uma entrada local não comprova a autorização no Jira.
        candidatos = [
            p.get("name") for p in perfis["data"]["profiles"]
            if p.get("site") == site and p.get("domain", site) == site and p.get("environment") == "prod"
        ]
        if len(candidatos) == 1 and isinstance(candidatos[0], str) and re.fullmatch(
                r"[A-Za-z0-9][A-Za-z0-9_.-]*", candidatos[0]):
            rota.update(verificar="twg", perfil=candidatos[0])
    return rota


def lista(valor):
    if not isinstance(valor, list) or not all(isinstance(x, str) and x.strip() for x in valor):
        raise ValueError("Esperada lista de identificadores")
    return valor


def importar(item, criterios, pendencias):
    """Vincule resultados dos auxiliares sem copiar logs nem inferir aceite."""
    versao = item.get("versao")
    validou_merge = False
    if "validacao" in item:
        rel = item["validacao"]
        if not isinstance(rel, dict) or "testes_locais" not in criterios:
            raise ValueError("Validação requer relatório e critério testes_locais")
        origem = rel.get("versao") or {}
        etapas = rel.get("etapas")
        if rel.get("status") not in ("ok", "falhou") or not etapas:
            pendencias.append("validacao_incompleta")
        elif (not versao or origem.get("id") != versao or
              (origem.get("local") is True and versao != "local:" + origem["hash"]) or
              (origem.get("local") is False and versao != origem["head"]) or
              type(origem.get("local")) is not bool):
            pendencias.append("validacao_desatualizada")
        elif rel["status"] == "ok" and (
            rel.get("pendencias") != [] or rel.get("falhas") != [] or
            not isinstance(etapas, list) or any(
                e.get("status") != "ok" or type(e.get("codigo")) is not int or e["codigo"] != 0
                for e in etapas)
        ):
            pendencias.append("validacao_inconsistente")
        else:
            validou_merge = rel["status"] == "ok" and origem["local"] is False
            yield dict(criterio="testes_locais", versao=versao, tipo="teste",
                       resultado=rel["status"], ref=f"validar/{rel['perfil']}/{origem['hash']}")

    if "pr" not in item:
        return
    alvo = item["pr"]
    repo, numero, destino = alvo["repo"], alvo["numero"], alvo["destino"]
    monitor = alvo["relatorio"]
    rows = [r for r in monitor["prs"] if r["repo"] == repo and r["number"] == numero]
    if monitor.get("status") != "ok" or monitor.get("erros") or len(rows) != 1:
        pendencias.append("monitor_incompleto")
        return
    pr = rows[0]
    if pr["state"] != "MERGED":
        pendencias.append("pr_sem_integracao")
        return
    if not versao or pr["merge"] != versao or pr["base_branch"] != destino:
        pendencias.append("integracao_divergente")
        return
    if pr["unresolved"] != 0 or pr["review"] not in (None, "APPROVED"):
        pendencias.append("discussoes_pendentes")
    if alvo.get("ci_apenas_pr") is True:
        # A CI da ponta não é uma execução no merge. Só aceite o caso verificado
        # de árvore idêntica com nova validação local do próprio commit integrado.
        if "workflow" in alvo or "destino" in pr:
            pendencias.append("politica_ci_conflitante")
        if pr["merge_ci"] not in (None, "SUCCESS"):
            pendencias.append("ci_agregada_sem_sucesso")
        if not validou_merge:
            pendencias.append("validar_merge_localmente")
        if (not re.fullmatch("[a-f0-9]{40}", pr.get("head_tree") or "")
                or pr["head_tree"] != pr.get("merge_tree")):
            pendencias.append("arvore_integrada_nao_confirmada")
        if (not re.fullmatch("[a-f0-9]{40}", alvo.get("head") or "")
                or alvo["head"] != pr.get("head") or pr.get("ci") != "SUCCESS"):
            pendencias.append("ci_da_ponta_nao_confirmada")
    elif pr["merge_ci"] != "SUCCESS":
        pendencias.append("ci_agregada_sem_sucesso")
    if "workflow" in alvo or "destino" in pr:
        run = pr.get("destino")
        if not run or (run["sha"], run["branch"], run["workflow"]) != (
                versao, destino, alvo.get("workflow")):
            pendencias.append("workflow_ausente_ou_divergente")
        elif run["status"] != "completed" or run["conclusion"] not in ("success", "failure"):
            pendencias.append("workflow_sem_resultado")
        else:
            yield dict(criterio="integracao_pr", versao=versao, tipo="ci",
                       resultado="ok" if run["conclusion"] == "success" else "falhou",
                       ref=f"{repo}/actions/runs/{run['id']}")
    # Registre a integração à parte, sem atribuí-la a qualquer critério funcional.
    yield dict(criterio="integracao_pr", versao=versao, tipo="merge", resultado="ok",
               ref=f"{repo}#{numero}")
    if pr["merge_ci"] in ("SUCCESS", "FAILURE"):
        yield dict(criterio="integracao_pr", versao=versao, tipo="ci",
                   resultado="ok" if pr["merge_ci"] == "SUCCESS" else "falhou",
                   ref=f"{repo}#{numero}/ci")


def avaliar(item, acoes, pendencias):
    etapa = item.get("etapa")
    if etapa not in ETAPAS:
        pendencias.append("etapa_desconhecida")
        return
    esperado = ETAPAS[etapa]
    versao = item.get("versao")
    obrigatorio = item.get("aceite_obrigatorio")
    criterios = set(lista(item.get("criterios", [])))
    if criterios & {"aceite", "integracao_pr"}:
        raise ValueError("Identificador reservado para aceite ou contexto de integração")
    if not criterios:
        pendencias.append("faltam_criterios")
    if etapa == "entregue" and type(obrigatorio) is not bool:
        pendencias.append("confirmar_exigencia_de_aceite")
    if obrigatorio is True:
        criterios.add("aceite")
    if not isinstance(versao, str) or not versao.strip():
        if etapa == "entregue":
            pendencias.append("versao_ausente")
            return
    provas = item.get("evidencias", [])
    if not isinstance(provas, list):
        raise ValueError("Evidências inválidas")
    aprovados, falhas, antigas = set(), set(), set()
    novas = {}
    try:
        automaticas = list(importar(item, criterios, pendencias))
    except (KeyError, AttributeError, TypeError, ValueError):
        pendencias.append("relatorio_invalido")
        return
    for i, prova in enumerate(provas + automaticas):
        if not isinstance(prova, dict):
            raise ValueError("Evidência inválida")
        campos = ["criterio", "versao", "tipo", "resultado", "ref"]
        criterio, revisao, tipo, resultado, ref = lista([prova.get(k) for k in campos])
        if i < len(provas) and criterio in {"testes_locais", "integracao_pr"}:
            continue
        if criterio not in criterios and not (criterio == "integracao_pr" and tipo in ("ci", "merge")):
            continue
        if revisao != versao:
            antigas.add(criterio)
            continue
        if tipo not in ("teste", "revisao", "humano", "ci", "merge") or resultado not in ("ok", "falhou"):
            raise ValueError("Tipo ou resultado inválido")
        if criterio == "aceite" and tipo != "humano":
            continue
        if resultado == "falhou":
            falhas.add(criterio)
        elif tipo not in ("ci", "merge"):
            aprovados.add(criterio)
        dados = [item["chave"], criterio, revisao, tipo, resultado, ref]
        marca = sha256(json.dumps(dados).encode()).hexdigest()[:20]
        novas[marca] = dict(zip(campos, dados[1:]))

    if "registros" in item:
        faltam = sorted(novas.keys() - set(lista(item["registros"])))
        if faltam:
            acoes["registrar"] = {k: novas[k] for k in faltam}
    elif novas:
        pendencias.append("historico_indisponivel")
    if falhas:
        esperado = "Em andamento"
        pendencias.extend("reprovado:" + c for c in sorted(falhas))
    elif etapa == "entregue":
        for c in sorted(criterios - aprovados):
            pendencias.append(("versao_desatualizada:" if c in antigas else "sem_prova:") + c)
        if not pendencias:
            esperado = "Concluído"
    if item["estado"] != esperado:
        if item["estado"] == "Concluído" and not falhas:
            pendencias.append("rever_conclusao_sem_reabrir")
        else:
            acoes["estado"] = esperado


def conciliar(entrada, guia):
    site, projetos = quadro(guia)
    if not isinstance(entrada, dict) or entrada.get("site") != site:
        raise ValueError("Site divergente do quadro pessoal")
    itens = entrada.get("itens")
    if not isinstance(itens, list):
        raise ValueError("Esperada lista de itens")
    repetidas = Counter()
    suspeitas = set()
    for item in itens:
        if (not isinstance(item, dict) or not isinstance(item.get("chave"), str)
                or not CHAVE.fullmatch(item["chave"])):
            raise ValueError("Chave inválida")
        chave = item["chave"]
        repetidas[chave] += 1
        duplicatas = lista(item.get("duplicatas", []))
        if duplicatas:
            suspeitas.update([chave, *duplicatas])
    saida = []
    for item in sorted(itens, key=lambda x: x["chave"]):
        chave = item["chave"]
        if repetidas[chave] > 1 and saida and saida[-1]["chave"] == chave:
            continue
        projeto = projetos.get(chave.split("-")[0])
        acoes, pendencias = {}, []
        if not projeto or chave == projeto[0]:
            pendencias.append("fora_do_mapeamento")
        elif repetidas[chave] > 1 or chave in suspeitas:
            pendencias.append("possivel_duplicata")
        elif item.get("acesso", True) is not True:
            pendencias.append("sem_acesso")
        elif item.get("estado") not in ESTADOS:
            pendencias.append("estado_desconhecido")
        else:
            pai, rotulo = projeto
            if "pai" not in item or "rotulos" not in item:
                pendencias.append("metadados_incompletos")
            else:
                if item["pai"] != pai:
                    acoes["pai"] = pai
                if rotulo not in lista(item["rotulos"]):
                    acoes["adicionar_rotulo"] = rotulo
            avaliar(item, acoes, pendencias)
        if acoes or pendencias:
            dados = item if repetidas[chave] == 1 else {}
            saida.append({"chave": chave, "estado": dados.get("estado"), "versao": dados.get("versao"),
                          "acoes": acoes, "pendencias": pendencias})
    return saida


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", nargs="?", type=Path, help="JSON UTF-8, padrão stdin")
    parser.add_argument("--guia", type=Path, default=GUIA)
    parser.add_argument("--acesso", nargs="+", metavar="SIGLA",
                        help="Localizar o quadro e os épicos antes da consulta, sem ler JSON")
    parser.add_argument("--site-conectado", action="append", default=[], metavar="HOST",
                        help="Host anunciado pelo conector para --acesso. Repita por site")
    parser.add_argument("--perfis-twg", action="store_true",
                        help="Usar em --acesso com a lista JSON de perfis da CLI Atlassian via stdin")
    args = parser.parse_args()
    try:
        guia = args.guia.read_text(encoding="utf-8-sig")
        if args.acesso:
            if args.arquivo:
                parser.error("--acesso não aceita um arquivo de tarefas")
            perfis = json.loads(sys.stdin.buffer.read()) if args.perfis_twg else None
            saida = acesso(guia, args.acesso, args.site_conectado, perfis)
        else:
            if args.site_conectado or args.perfis_twg:
                parser.error("Os seletores de canal requerem --acesso")
            dados = args.arquivo.read_bytes() if args.arquivo else sys.stdin.buffer.read()
            saida = conciliar(json.loads(dados), guia)
    except (KeyError, AttributeError):
        parser.error("Estrutura de dados não reconhecida")
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(saida, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

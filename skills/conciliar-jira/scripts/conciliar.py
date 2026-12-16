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


def quadro(texto):
    """Aceite apenas a tabela do quadro pessoal, com um único host e épicos coerentes."""
    secao = texto.partition("## Quadro Jira dos projetos")[2].split("\n## ", 1)[0]
    link = re.search(r"\[quadro Projetos pessoais\]\(https://([\w.-]+)/", secao, re.I)
    if not link:
        raise ValueError("Quadro pessoal ausente no guia")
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
    return site, projetos


def lista(valor):
    if not isinstance(valor, list) or not all(isinstance(x, str) and x.strip() for x in valor):
        raise ValueError("Esperada lista de identificadores")
    return valor


def avaliar(item, acoes, pendencias):
    etapa = item.get("etapa")
    if etapa not in ETAPAS:
        pendencias.append("etapa_desconhecida")
        return
    esperado = ETAPAS[etapa]
    versao = item.get("versao")
    obrigatorio = item.get("aceite_obrigatorio")
    criterios = set(lista(item.get("criterios", [])))
    if "aceite" in criterios:
        raise ValueError("Identificador reservado para aceite humano")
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
    for prova in provas:
        if not isinstance(prova, dict):
            raise ValueError("Evidência inválida")
        campos = ["criterio", "versao", "tipo", "resultado", "ref"]
        criterio, revisao, tipo, resultado, ref = lista([prova.get(k) for k in campos])
        if criterio not in criterios:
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
    args = parser.parse_args()
    try:
        dados = args.arquivo.read_bytes() if args.arquivo else sys.stdin.buffer.read()
        saida = conciliar(json.loads(dados), args.guia.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(saida, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

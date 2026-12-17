"""Amostragem finita de PRs do GitHub. Apenas consultas, sem decidir integração."""
import argparse
import json
import os
import re
import subprocess
import time


LIST = """
query Open($owner:String!, $name:String!, $after:String) {
  repository(owner:$owner, name:$name) {
    nameWithOwner
    pullRequests(first:100, after:$after, states:[OPEN], orderBy:{field:CREATED_AT,direction:ASC}) {
      totalCount pageInfo { hasNextPage endCursor }
      nodes { number author { login } }
    }
  }
}"""
DETAIL = """
query Snapshot($owner:String!, $name:String!, $number:Int!, $after:String) {
  repository(owner:$owner, name:$name) {
    nameWithOwner
    pullRequest(number:$number) {
      number state author { login } isDraft headRefOid baseRefOid baseRefName reviewDecision
      commits(last:1) { nodes { commit { oid tree { oid } statusCheckRollup { state } } } }
      mergeCommit { oid tree { oid } statusCheckRollup { state } }
      reviewThreads(first:100, after:$after) {
        totalCount pageInfo { hasNextPage endCursor }
        nodes { id isResolved }
      }
    }
  }
}"""


class Incomplete(Exception):
    pass


def require(condition, reason="resposta_incompleta"):
    if not condition:
        raise Incomplete(reason)


def query(repo, document, **variables):
    owner, name = repo.split("/")
    payload = {"query": document, "variables": dict(variables, owner=owner, name=name)}
    try:
        result = subprocess.run(
            ["gh", "api", "graphql", "--hostname", "github.com", "--method", "POST", "--input", "-"],
            input=json.dumps(payload).encode(), timeout=45, capture_output=True, check=True,
            env={**os.environ, "GH_PROMPT_DISABLED": "1"},
        )
    except FileNotFoundError:
        raise Incomplete("gh_ausente") from None
    except subprocess.TimeoutExpired:
        raise Incomplete("tempo_esgotado") from None
    except (OSError, subprocess.CalledProcessError):
        raise Incomplete("falha_gh") from None
    response = json.loads(result.stdout)
    require(not response.get("errors"), "erro_graphql")
    data = response["data"]["repository"]
    require(data["nameWithOwner"].casefold() == repo.casefold(), "repositorio_divergente")
    return data


def pages(fetch, key):
    """Não aceite uma conexão truncada, duplicada ou alterada entre páginas."""
    after, total = None, None
    seen, cursors = set(), set()
    while True:
        part = fetch(after)
        count, nodes, info = part["totalCount"], part["nodes"], part["pageInfo"]
        require(type(count) is int and count >= 0 and isinstance(nodes, list))
        require(total is None or total == count, "contagem_mudou")
        total = count
        for node in nodes:
            value = node[key]
            require(value and value not in seen, "pagina_inconsistente")
            seen.add(value)
            yield node
        if info["hasNextPage"] is False:
            require(len(seen) == total, "pagina_incompleta")
            return
        after = info["endCursor"]
        require(info["hasNextPage"] is True and nodes and len(seen) < total
                and after and after not in cursors, "cursor_invalido")
        cursors.add(after)


def matches(pr, author):
    if not author:
        return True
    login = (pr["author"] or {}).get("login")
    require(isinstance(login, str) and login, "autor_ausente")
    return login.casefold() == author.casefold()


def oid(value):
    require(re.fullmatch("[a-fA-F0-9]{40}", value), "sha_invalido")
    return value


def ci(commit):
    checks = commit["statusCheckRollup"]
    if checks is None:
        return None
    require(checks["state"] in ("SUCCESS", "FAILURE", "PENDING", "ERROR", "EXPECTED"))
    return checks["state"]


def tree(commit):
    if commit and commit.get("tree"):
        return oid(commit["tree"]["oid"])
    return None


def snapshot(repo, number, author):
    record = {}

    def fetch(after):
        pr = query(repo, DETAIL, number=number, after=after)["pullRequest"]
        require(pr["number"] == number and matches(pr, author), "escopo_divergente")
        require(pr["state"] in ("OPEN", "MERGED", "CLOSED") and type(pr["isDraft"]) is bool)
        require(pr["reviewDecision"] in (None, "APPROVED", "CHANGES_REQUESTED", "REVIEW_REQUIRED"))
        require(isinstance(pr["baseRefName"], str) and pr["baseRefName"])
        node, = pr["commits"]["nodes"]
        commit = node["commit"]
        head = oid(pr["headRefOid"])
        require(commit["oid"] == head, "ci_de_outra_versao")
        merged = pr["mergeCommit"]
        require(merged or pr["state"] != "MERGED", "merge_sem_sha")
        current = dict(repo=repo, number=number, head=head, base=oid(pr["baseRefOid"]),
                       base_branch=pr["baseRefName"], state=pr["state"], draft=pr["isDraft"],
                       ci=ci(commit), review=pr["reviewDecision"],
                       head_tree=tree(commit), merge_tree=tree(merged),
                       merge=oid(merged["oid"]) if merged else None,
                       merge_ci=ci(merged) if merged else None)
        require(not record or current == record, "mudou_entre_paginas")
        record.update(current)
        return pr["reviewThreads"]

    total = unresolved = 0
    for thread in pages(fetch, "id"):
        require(type(thread["isResolved"]) is bool)
        total += 1
        unresolved += not thread["isResolved"]
    return dict(record, threads=total, unresolved=unresolved)


def destination_run(row, workflow):
    """Consulte apenas a execução de push no destino e no SHA integrado."""
    repo, sha, branch = row["repo"], row["merge"], row["base_branch"]
    try:
        response = subprocess.run(
            ["gh", "api", "--hostname", "github.com", "--method", "GET",
             f"repos/{repo}/actions/workflows/{workflow}/runs", "-f", "event=push",
             "-f", f"head_sha={sha}", "-f", f"branch={branch}", "-f", "per_page=100"],
            timeout=45, capture_output=True, check=True,
            env={**os.environ, "GH_PROMPT_DISABLED": "1"},
        )
    except (OSError, subprocess.SubprocessError):
        raise Incomplete("workflow_indisponivel") from None
    result = json.loads(response.stdout)
    runs = result["workflow_runs"]
    require(len(runs) == result["total_count"], "workflow_incompleto")
    if not runs:
        return None
    for run in runs:
        require(run["head_sha"] == sha and run["head_branch"] == branch
                and run["event"] == "push" and type(run["id"]) is int
                and run["repository"]["full_name"].casefold() == repo.casefold(),
                "workflow_divergente")
    latest = max(runs, key=lambda r: r["id"])
    return dict(workflow=workflow, id=latest["id"], sha=sha, branch=branch,
                status=latest["status"], conclusion=latest["conclusion"])


def monitor(args):
    numbers = list(dict.fromkeys(n for n in args.pr or [] if n not in args.excluir))
    errors, changes, previous = [], [], {}
    report = dict(rodadas=0, prs=[], mudancas=changes, erros=errors)

    def failure(exc, number=None):
        reason = str(exc) if isinstance(exc, Incomplete) else "resposta_incompleta"
        errors.append(dict(rodada=report["rodadas"], number=number, motivo=reason))

    invalid = (Incomplete, KeyError, ValueError, AttributeError, TypeError)
    if not args.pr:
        try:
            for pr in pages(lambda after: query(args.repo, LIST, after=after)["pullRequests"], "number"):
                n = pr["number"]
                require(type(n) is int and n > 0)
                if n in args.excluir:
                    continue
                try:
                    if matches(pr, args.autor):
                        numbers.append(n)
                except invalid as exc:
                    failure(exc, n)
        except invalid as exc:
            failure(exc)

    for turn in range(1, args.rodadas + 1):
        if turn > 1:
            time.sleep(args.intervalo)
        report.update(rodadas=turn, prs=[])
        for number in numbers:
            try:
                row = snapshot(args.repo, number, args.autor)
                if args.workflow and row["state"] == "MERGED":
                    row["destino"] = destination_run(row, args.workflow)
            except invalid as exc:
                failure(exc, number)
                continue
            prior = previous.get(number)
            if prior and row != prior:
                fields = [key for key in sorted(row.keys() | prior.keys())
                          if key not in row or key not in prior or row[key] != prior[key]]
                changes.append(dict(number=number, rodada=turn, campos=fields,
                                    versao=bool({"head", "base", "base_branch"}.intersection(fields))))
            previous[number] = row
            report["prs"].append(row)
        if not numbers or errors:
            break
    report["status"] = ("incompleto" if report["prs"] else "erro") if errors else "ok"
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", required=True, metavar="DONO/REPO")
    parser.add_argument("--pr", nargs="+", type=int)
    parser.add_argument("--autor", metavar="LOGIN")
    parser.add_argument("--workflow", help="Arquivo de CI acionado por push no destino")
    parser.add_argument("--excluir", nargs="+", type=int, default=[])
    parser.add_argument("--rodadas", type=int, default=1)
    parser.add_argument("--intervalo", type=int, default=60, metavar="SEG")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[\w-]+/[\w.-]+", args.repo, re.ASCII) or not (args.pr or args.autor):
        parser.error("informe --repo DONO/REPO e --pr ou --autor")
    if args.autor is not None and not re.fullmatch(r"[\w-]+(?:\[bot\])?", args.autor, re.ASCII):
        parser.error("use o login do autor sem @")
    if args.workflow is not None and not re.fullmatch(r"[\w.-]+\.ya?ml", args.workflow, re.ASCII):
        parser.error("informe o nome de arquivo do workflow, por exemplo ci.yml")
    if any(not 0 < n < 2**31 for n in (args.pr or []) + args.excluir):
        parser.error("número de PR inválido")
    if not 1 <= args.rodadas <= 20 or not 30 <= args.intervalo <= 600:
        parser.error("use 1–20 rodadas e intervalo entre 30 e 600 segundos")
    report = monitor(args)
    print(json.dumps(report))
    return int(bool(report["erros"]))


if __name__ == "__main__":
    raise SystemExit(main())

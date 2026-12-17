"""Consultas GraphQL simuladas. Nenhum teste executa o gh real."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
from io import StringIO
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/revisar-prs-abertos/scripts/acompanhar.py"
SPEC = importlib.util.spec_from_file_location("acompanhar", SCRIPT)
prs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(prs)
REPO = "exemplo/app"
HEAD, BASE, OTHER = "a" * 40, "b" * 40, "c" * 40


def page(nodes, total=None, cursor=None):
    return dict(nodes=nodes, totalCount=len(nodes) if total is None else total,
                pageInfo=dict(hasNextPage=cursor is not None, endCursor=cursor))


def pr(number, user="ana"):
    return dict(number=number, author=dict(login=user))


def detail(number=7, head=HEAD, base=BASE, threads=None, **changes):
    commit = dict(oid=head, tree=dict(oid="e" * 40), statusCheckRollup=dict(state="SUCCESS"))
    data = dict(pr(number), state="OPEN", headRefOid=head, baseRefOid=base,
                baseRefName="main", isDraft=False, reviewDecision="APPROVED",
                commits=dict(nodes=[dict(commit=commit)]), mergeCommit=None,
                reviewThreads=threads or page([]))
    return {"pullRequest": {**data, **changes}}


class Monitor(unittest.TestCase):
    def setUp(self):
        gh = patch.object(prs.subprocess, "run")
        delay = patch.object(prs.time, "sleep")
        self.run_gh, self.sleep = gh.start(), delay.start()
        self.addCleanup(gh.stop)
        self.addCleanup(delay.stop)

    def run_cli(self, args, *responses, code=0):
        def fake(data):
            if isinstance(data, dict) and "workflow_runs" in data:
                return subprocess.CompletedProcess([], 0, json.dumps(data).encode())
            if isinstance(data, BaseException):
                return data
            payload = {"data": {"repository": {"nameWithOwner": REPO, **data}}}
            if "errors" in data:
                payload["errors"] = data["errors"]
            return subprocess.CompletedProcess([], 0, json.dumps(payload).encode())

        self.run_gh.side_effect = [fake(data) for data in responses]
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(prs.main(["--repo", REPO, *args.split()]), code)
        self.assertNotIn("privado", output.getvalue())
        for call in self.run_gh.call_args_list:
            cmd = call.args[0]
            if "GET" in cmd:
                self.assertIn(f"repos/{REPO}/actions/workflows/ci.yml/runs", cmd)
                self.assertIn("head_sha=" + OTHER, cmd)
                self.assertIn("branch=main", cmd)
                self.assertIn("event=push", cmd)
                continue
            self.assertEqual(cmd[:3], ["gh", "api", "graphql"])
            body = json.loads(call.kwargs["input"])
            self.assertTrue(body["query"].strip().startswith("query "))
            self.assertNotIn("mutation", body["query"].lower())
            self.assertEqual(body["variables"]["name"], "app")
        return json.loads(output.getvalue())

    def test_trees_of_reviewed_and_merged_commits(self):
        merge = dict(oid=OTHER, tree=dict(oid="f" * 40), statusCheckRollup=None)
        data = self.run_cli("--pr 7", detail(state="MERGED", mergeCommit=merge))
        row = data["prs"][0]
        self.assertEqual((row["head_tree"], row["merge_tree"]), ("e" * 40, "f" * 40))
        self.assertIsNone(row["merge_ci"])

    def test_author_scope_and_pagination(self):
        a = page([pr(1, "outra"), pr(2)], 3, "p2")
        b = page([pr(7)], 3)
        t1 = page([dict(id="t1", isResolved=False)], 2, "t2")
        t2 = page([dict(id="t2", isResolved=True)], 2)
        report = self.run_cli("--autor ANA --excluir 2", dict(pullRequests=a),
                              dict(pullRequests=b), detail(threads=t1), detail(threads=t2))
        row, = report["prs"]
        self.assertEqual((row["number"], row["threads"], row["unresolved"]), (7, 2, 1))
        variables = [json.loads(c.kwargs["input"])["variables"] for c in self.run_gh.call_args_list]
        self.assertEqual([v["after"] for v in variables], [None, "p2", None, "t2"])
        self.assertEqual([v.get("number") for v in variables], [None, None, 7, 7])

    def test_versions_and_destination_ci(self):
        merged = dict(oid="d" * 40, statusCheckRollup=dict(state="PENDING"))
        report = self.run_cli("--pr 7 7 9 --excluir 9 --rodadas 3 --intervalo 45",
                              detail(), detail(head=OTHER), detail(head=OTHER, base=OTHER,
                              state="MERGED", mergeCommit=merged))
        row, = report["prs"]
        self.assertEqual((row["state"], row["merge"], row["merge_ci"]), ("MERGED", "d"*40, "PENDING"))
        self.assertEqual([m["versao"] for m in report["mudancas"]], [True, True])
        self.assertIn("base", report["mudancas"][1]["campos"])
        self.assertEqual([c.args for c in self.sleep.call_args_list], [(45,), (45,)])

    def test_destination_workflow_is_not_a_pr_check(self):
        row = detail(state="MERGED", mergeCommit=dict(oid=OTHER, statusCheckRollup=None))
        run = dict(event="push", head_sha=OTHER, head_branch="main", id=15,
                   repository=dict(full_name=REPO), status="completed", conclusion="success")
        cmd = "--pr 7 --workflow ci.yml"
        runs = dict(total_count=2, workflow_runs=[run, dict(run, id=16, conclusion="failure")])
        result = self.run_cli(cmd + " --rodadas 2", detail(), row, runs)
        self.assertEqual(result["prs"][0]["destino"]["conclusion"], "failure")
        self.assertIn("destino", result["mudancas"][0]["campos"])
        missing = self.run_cli(cmd, row, dict(total_count=0, workflow_runs=[]))
        self.assertIsNone(missing["prs"][0]["destino"])
        for key, value in [("head_branch", "other"), ("event", "pull_request"), ("head_sha", BASE)]:
            invalid = dict(total_count=1, workflow_runs=[dict(run, **{key: value})])
            self.assertFalse(self.run_cli(cmd, row, invalid, code=1)["prs"])

    def test_no_matches_does_not_poll_forever(self):
        report = self.run_cli("--autor ana --rodadas 4", dict(pullRequests=page([pr(2, "bia")])))
        self.assertEqual((report["status"], report["prs"]), ("ok", []))
        self.sleep.assert_not_called()

    def test_incomplete_listing_does_not_expand_scope(self):
        listing = page([dict(number=2, author=None), pr(7)], total=3)
        report = self.run_cli("--autor ana", dict(pullRequests=listing), detail(), code=1)
        self.assertEqual([row["number"] for row in report["prs"]], [7])
        self.assertEqual([e["motivo"] for e in report["erros"]],
                         ["autor_ausente", "pagina_incompleta"])

    def test_missing_review_and_ci_never_imply_approval(self):
        row = detail(reviewDecision=None)
        row["pullRequest"]["commits"]["nodes"][0]["commit"]["statusCheckRollup"] = None
        report = self.run_cli("--pr 7", row)
        self.assertIsNone(report["prs"][0]["review"])
        self.assertIsNone(report["prs"][0]["ci"])

    def test_partial_errors_are_sanitized_and_independent(self):
        report = self.run_cli("--pr 7 8 9 10 --autor ana",
                              subprocess.CalledProcessError(1, "privado"), detail(8),
                              detail(9, author={"login": "outra"}), dict(errors=["privado"]), code=1)
        self.assertEqual(report["status"], "incompleto")
        self.assertEqual([p["number"] for p in report["prs"]], [8])
        self.assertEqual([e["motivo"] for e in report["erros"]],
                         ["falha_gh", "escopo_divergente", "erro_graphql"])

    def test_stale_or_incomplete_snapshot_is_discarded(self):
        thread = dict(id="a", isResolved=False)
        first = detail(threads=page([thread], 2, "c"))
        wrong = detail()
        wrong["pullRequest"]["headRefOid"] = OTHER
        for responses in [(first, detail(base=OTHER)), (first, first), (wrong,),
                          (detail(threads=page([], 1)),), (detail(state="MERGED"),),
                          (dict(pullRequest=None),), (FileNotFoundError(),)]:
            with self.subTest(responses=responses):
                report = self.run_cli("--pr 7", *responses, code=1)
                self.assertEqual((report["status"], report["prs"]), ("erro", []))

    def test_timeout_does_not_reuse_old_snapshot(self):
        report = self.run_cli("--pr 7 --rodadas 5", detail(),
                              subprocess.TimeoutExpired("privado", 45), code=1)
        self.assertEqual((report["rodadas"], report["prs"]), (2, []))

    def test_requires_explicit_scope_and_bounded_intervals(self):
        for args in ["", "--repo a/b", "--pr 7", "--repo a/b --pr 0",
                     "--repo a/b --pr 1 --rodadas 21", "--repo a/b --autor ana --intervalo 1"]:
            with self.subTest(args=args), redirect_stderr(StringIO()), self.assertRaises(SystemExit) as err:
                prs.main(args.split())
            self.assertEqual(err.exception.code, 2)
        self.run_gh.assert_not_called()


if __name__ == "__main__":
    unittest.main()

"""Planos reconhecidos pela estrutura do checkout. Sem comandos vindos de JSON."""
from dataclasses import dataclass
import json
import os
import sys

NPM = "npm.cmd" if os.name == "nt" else "npm"
GRADLE = r".\gradlew.bat" if os.name == "nt" else "./gradlew"
MAVEN = r".\mvnw.cmd" if os.name == "nt" else "./mvnw"
PWSH = ("pwsh", "-NoProfile", "-NonInteractive", "-File")
PY = (sys.executable, "-B", "-m")


@dataclass(frozen=True)
class Etapa:
    nome: str
    comando: tuple
    pasta: str = "."
    docker: bool = False
    alternativa_de: str = ""


def identificar(raiz):
    def tem(*arquivos):
        return all((raiz / item).is_file() for item in arquivos)

    if tem("scripts/verify.ps1", "backend/pom.xml", "scripts/backup/test_backup.py"):
        return "gastos"
    if tem("scripts/check.ps1", "backend/pom.xml", "frontend/package.json"):
        return "carteira"
    if tem("android-app/gradlew", "android-app/settings.gradle.kts"):
        return "android"
    if tem("gradlew", "app/build.gradle.kts", "domain/build.gradle.kts"):
        return "gradle"
    if tem("tools/studio/__main__.py", "docs/ROADMAP.md"):
        return "estudio"
    if tem("backend/requirements.lock", "frontend/package.json"):
        return "python-web"
    if tem("backend/mvnw", "frontend/package.json"):
        if tem("PROJECT_SPEC.md", "docker-compose.yml"):
            return "calendario"
        if tem("compose.yaml", ".java-version"):
            return "estudos"
    if tem("scripts/instalar.ps1", "tests/instalacao.ps1", "tests/inventario.py"):
        return "skills"
    raise ValueError("Projeto desconhecido. Confira as instruções e a CI local.")


def plano(raiz, perfil):
    if perfil == "gastos":
        yield Etapa("completa", PWSH + ("scripts/verify.ps1",), docker=True)
        # O verificador oficial para na primeira falha. Aproveite as verificações isoladas.
        demo = "backend/src/test/resources/review-demo/review.js"
        if (raiz / demo).is_file():
            yield Etapa("sintaxe_demo", ("node", "--check", demo), alternativa_de="completa")
        for nome, cmd in [
            ("sintaxe", ("node", "--check", "backend/src/main/resources/static/app.js")),
            ("js", ("node", "--test", *[p.relative_to(raiz).as_posix()
                                        for p in sorted((raiz / "backend/src/test/js").glob("*.test.cjs"))])),
            ("prontidao", PWSH + ("scripts/remote/readiness.Tests.ps1",)),
            ("backup", (sys.executable, "-B", "scripts/backup/test_backup.py")),
        ]:
            if nome != "js" or len(cmd) > 2:
                yield Etapa(nome, cmd, alternativa_de="completa")
    elif perfil == "carteira":
        cmd = PWSH + ("scripts/check.ps1",)
        yield Etapa("completa", cmd, docker=True)
        if "SkipDocker" in (raiz / "scripts/check.ps1").read_text(encoding="utf-8-sig"):
            yield Etapa("sem_docker", cmd + ("-SkipDocker",), alternativa_de="completa")
        yield Etapa("frontend", (NPM, "run", "check"), "frontend", alternativa_de="completa")
    elif perfil == "android":
        yield Etapa("android", (GRADLE, "--no-daemon", ":domain:test", ":app:testDebugUnitTest",
                                ":app:lintDebug", "assembleRelease"), "android-app")
    elif perfil == "gradle":
        yield Etapa("gradle", (GRADLE, "clean", "check", "pitest", "bootJar"))
    elif perfil == "estudio":
        for nome in ("doctor", "validate-project", "scan-secrets"):
            yield Etapa(nome, PY + ("tools.studio", nome))
        yield Etapa("testes", PY + ("unittest", "discover", "-s", "tests"))
    elif perfil == "skills":
        yield Etapa("instalacao", PWSH + ("tests/instalacao.ps1",))
        yield Etapa("inventario", (sys.executable, "-B", "tests/inventario.py"))
        yield Etapa("testes", PY + ("unittest", "discover", "-s", "tests", "-p", "test_*.py"))
        yield Etapa("catalogo", (sys.executable, "-B", "tests/descoberta.py"))
    else:
        scripts = json.loads((raiz / "frontend/package.json").read_text(encoding="utf-8-sig"))["scripts"]
        if perfil == "python-web":
            yield Etapa("ruff", PY + ("ruff", "check", "backend"))
            yield Etapa("pytest", PY + ("pytest", "backend/tests"))
            nomes = (["format:check"] if "format:check" in scripts else []) + ["lint", "test", "build"]
        else:
            yield Etapa("backend", (MAVEN, "-B", "--no-transfer-progress", "verify"), "backend", docker=True)
            yield Etapa("unitarios", (MAVEN, "-B", "--no-transfer-progress", "test"),
                        "backend", alternativa_de="backend")
            nomes = ["lint", "build"] if perfil == "estudos" else [
                "format:check", "lint", "typecheck", "test", "build"]
        for nome in nomes:
            extra = ("--", "--run") if nome == "test" and perfil == "python-web" else ()
            yield Etapa(nome, (NPM, "run", nome, *extra), "frontend")

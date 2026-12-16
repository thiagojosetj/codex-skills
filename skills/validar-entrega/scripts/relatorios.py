"""Resumo de relatórios gerados pela execução, sem registros de aplicação."""
from collections import Counter
from xml.etree import ElementTree as ET

LINT = "android-app/app/build/reports/lint-results-debug.xml"
PIT = "backend/target/pit-reports/mutations.xml"
PIT_GRADLE = "domain/build/reports/pitest/mutations.xml"


def arquivos(raiz, perfil):
    if perfil == "android":
        yield raiz / LINT
    if perfil in {"gastos", "carteira", "calendario", "estudos"}:
        yield from (raiz / "backend/target").glob("surefire-reports/TEST-*.xml")
        yield from (raiz / "backend/target").glob("failsafe-reports/TEST-*.xml")
    if perfil == "gastos":
        yield raiz / PIT
    if perfil == "gradle":
        yield raiz / PIT_GRADLE


def assinaturas(raiz, perfil):
    dados = {}
    for path in arquivos(raiz, perfil):
        if path.is_file():
            stat = path.stat()
            dados[path] = (stat.st_mtime_ns, stat.st_size, stat.st_ino)
    return dados


def resumir(raiz, perfil, antes):
    atuais = assinaturas(raiz, perfil)
    novos = {path for path, dados in atuais.items() if dados != antes.get(path)}
    resumo = {}
    falhas, pendencias = [], []
    if perfil in {"carteira", "gastos", "estudos", "calendario"}:
        for grupo in ("surefire", "failsafe"):
            fontes = [p for p in novos if p.parent.name == grupo + "-reports"]
            totais = Counter()
            for path in fontes:
                suite = ET.parse(path).getroot()
                for campo in ("tests", "errors", "failures", "skipped"):
                    totais[campo] += int(suite.attrib[campo])
            if totais:
                resumo[grupo] = dict(totais)
            if totais["failures"] or totais["errors"]:
                falhas.append(grupo + " com falhas")
            if totais["skipped"]:
                pendencias.append(grupo + " com testes ignorados")
            if not totais["tests"] and (grupo == "surefire" or perfil in {"estudos", "calendario"}):
                pendencias.append(grupo + " sem evidência nova de testes")
    if perfil in {"gastos", "gradle"}:
        pit = raiz / (PIT if perfil == "gastos" else PIT_GRADLE)
        detectadas = 0
        mutacoes = Counter()
        if pit in novos:
            for _, node in ET.iterparse(pit):
                if node.tag == "mutation":
                    mutacoes[node.attrib["status"]] += 1
                    detectadas += node.get("detected") == "true"
                    node.clear()
        resumo["pit"] = dict(mutacoes)
        if not mutacoes:
            pendencias.append("PIT sem mutações novas comprovadas")
        elif perfil == "gradle":
            # Gradle também exige mutationThreshold e failWhenNoMutations.
            total = sum(mutacoes.values())
            resumo["pit_detectadas"] = detectadas
            if 100 * detectadas < 95 * total:
                falhas.append("PIT abaixo do piso de 95% do perfil Gradle")
        if resumo.get("surefire", {}).get("skipped"):
            falhas.append("O projeto exige zero testes ignorados")
    if perfil == "android":
        lint = raiz / LINT
        if lint not in novos:
            pendencias.append("Lint sem relatório novo")
        else:
            tree = ET.parse(lint).getroot()
            if tree.tag != "issues":
                raise ValueError("Formato inesperado de lint")
            issues = tree.findall("issue")
            total = sum(issue.get("id") != "AndroidGradlePluginVersion" for issue in issues)
            resumo["lint"] = {"bloqueantes": total, "informativos": len(issues) - total}
            if total:
                falhas.append("Lint com ocorrências bloqueantes")
    return resumo, falhas, pendencias

"""검사 결과를 정리해 실행 요약과 알림(annotation)으로 남긴다.

저장소 루트에서 실행한다. 테스트 결과 XML, Kover XML, build/check-logs의 Gradle 로그를 읽는다.
"""
import os
import pathlib
import xml.etree.ElementTree as ET

ROOT = pathlib.Path.cwd()
LOGS = ROOT / "build/check-logs"
COVERAGE = ROOT / "build/reports/kover/report.xml"
TEST_TASKS = ("testDebugUnitTest", "test")
MAX_FAILURES = 30
MAX_LINE = 300


def test_results():
    """모듈마다 전체 수, 실행하지 않은 수, 걸린 시간(ms), 실패 목록을 돌려준다."""
    modules = {}
    for task in TEST_TASKS:
        for path in ROOT.glob(f"**/build/test-results/{task}/*.xml"):
            module = str(path.relative_to(ROOT)).split("/build/")[0]
            suite = ET.parse(path).getroot()
            result = modules.setdefault(module, {"total": 0, "skipped": 0, "ms": 0, "failures": []})
            result["ms"] += round(float(suite.get("time", "0").replace(",", "")) * 1000)
            for case in suite.iter("testcase"):
                result["total"] += 1
                result["skipped"] += case.find("skipped") is not None
                problem = case.find("failure")
                if problem is None:
                    problem = case.find("error")
                if problem is not None:
                    name = f"{case.get('classname', '').split('.')[-1]} > {case.get('name')}"
                    result["failures"].append((name, reason(problem.text or problem.get("message") or "")))
    return dict(sorted(modules.items()))


def reason(stack):
    """오류 내용의 첫 부분과, 이 저장소 코드의 위치를 고른다."""
    lines = [line.strip() for line in stack.splitlines() if line.strip()]
    message = [line for line in lines if not line.startswith("at ")][:4]
    place = [line for line in lines if line.startswith("at ") and "com.kguard" in line][:2]
    return [line[:MAX_LINE] for line in message + place]


def coverage():
    if not COVERAGE.exists():
        return "측정하지 못함"
    for counter in ET.parse(COVERAGE).getroot().findall("counter"):
        if counter.get("type") == "LINE":
            covered = int(counter.get("covered"))
            total = covered + int(counter.get("missed"))
            return f"{covered * 100 / total:.1f}% ({total:,}줄 중 {covered:,}줄)" if total else "대상 없음"
    return "측정하지 못함"


def build_errors():
    """Gradle 로그에서 컴파일 오류와 실패 원인을 고른다."""
    found = {}
    for log in sorted(LOGS.glob("*.log")):
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        picked = [line for line in lines if line.startswith(("e: ", "error: "))][:15]
        for index, line in enumerate(lines):
            if line.startswith("* What went wrong:"):
                picked += [text for text in lines[index + 1:index + 9] if text.strip() and not text.startswith("* ")]
        if picked:
            found[log.stem] = [line.strip()[:MAX_LINE] for line in picked[:40]]
    return found


def annotate(level, title, lines):
    message = "\n".join(lines).replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    print(f"::{level} title={title}::{message}")


def main():
    modules = test_results()
    total = sum(result["total"] for result in modules.values())
    failures = [failure for result in modules.values() for failure in result["failures"]]
    skipped = sum(result["skipped"] for result in modules.values())
    overview = [
        f"테스트 {total}개 중 {total - len(failures) - skipped}개 통과, {len(failures)}개 실패, {skipped}개 실행 안 함",
        f"테스트 실행 시간 {sum(result['ms'] for result in modules.values()):,}ms(debug, 컴파일 제외)",
        f"줄 커버리지 {coverage()}",
    ]
    by_module = [f"{name}: {result['total']}개, 실패 {len(result['failures'])}개" for name, result in modules.items()]
    annotate("notice", "검사 결과", overview + by_module)

    summary = ["## 검사 결과", ""] + [f"- {line}" for line in overview + by_module]
    if failures:
        lines = []
        for name, details in failures[:MAX_FAILURES]:
            lines += [name] + [f"    {detail}" for detail in details]
        annotate("error", "실패한 테스트", lines)
        summary += ["", "### 실패한 테스트", "", "```text"] + lines + ["```"]
    for step, lines in build_errors().items():
        annotate("error", f"Gradle 오류 {step}", lines)
        summary += ["", f"### Gradle 오류 {step}", "", "```text"] + lines + ["```"]

    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with open(target, "a", encoding="utf-8") as file:
            file.write("\n".join(summary) + "\n")


if __name__ == "__main__":
    main()

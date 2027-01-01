"""Kotlin과 Compose를 쓰는 안드로이드 프로젝트의 규칙. 프로젝트마다 다른 값은 project_values.py에서 받는다."""
import collections
import fnmatch
import glob
import os
import re
import subprocess

DRAWABLE = "/src/main/res/drawable"
KOREAN = re.compile("[가-힣]")
# 이 함수에 넘긴 한글은 화면에 보이지 않는다: 예외·검사 메시지, 로그, 정규식, 어노테이션
NOT_SHOWN = re.compile(r"(?:^|[^\w.])(?:require|requireNotNull|check|checkNotNull|error|TODO|Regex|println|@Deprecated)$|Exception$|\bLog\.\w+$")
COLOR = re.compile(r"\bColor\s*\(\s*(?:\w+\s*=\s*)?(?:0x|\d)|\bColor\.(?!Transparent\b)[A-Z]\w*")
TEXT_STYLE = re.compile(r"\b\d+(?:\.\d+)?f?\.sp\b|\bFont(?:Weight|Style|Family)\s*[.(]|\bTextStyle\s*\(")
SUPPRESS = re.compile(r"@(?:\w+:)?Suppress(?:Lint|Warnings)?\b|tools:ignore\b|tools:overrideLibrary\b|\b(?:i|isI)gnoreFailures(?:\s*=\s*|\.set\(\s*)true\b|\b(?:abortOnError|checkReleaseBuilds)(?:\s*=\s*|\.set\(\s*)false\b|\bdisable\s*(?:\+=|\.add)")
SUPPRESS_COMMENT = re.compile(r"\bCPD-OFF\b|\bnoinspection\b")
RESOURCE_NAME = re.compile(r"<(?!item\b|attr\b|declare-styleable\b)([\w-]+)\s[^>]*?\bname=\"([\w.]+)\"")

PRE_RELEASE = re.compile(r"\d[-.](?:alpha|beta|rc|cr|m|milestone|snapshot|dev|eap|canary|preview)[-.]?\d*\b", re.I)
SUPPRESS_MESSAGE = "경고를 숨기거나 검사를 끄려면 사용자 승인이 필요하다(quality-standards.md 5절)"


def problems(changes, project):
    """(경로, 줄 번호, 알릴 내용, 같은 위반인지 구분할 값)을 하나씩 돌려준다. 경로가 비면 알릴 내용만 보여 준다."""
    owners = None
    for path, lines in sorted(changes.added.items()):
        found = []
        if path.endswith((".kt", ".kts")):
            found = [*kotlin_problems(path, lines, project)]
            if path.startswith(project.DATABASE_DIR):
                found += version_problems(path, lines, changes, project)
        elif path.endswith(".xml") or DRAWABLE in path:
            if path.endswith(".xml"):
                shown = without_comments(read(path)).split("\n")
                lines = {n: shown[n - 1] for n in lines}
            if "/src/main/res/" in path:
                owners = owners or resource_owners(project)
                found = [*resource_problems(path, lines, owners, changes, project)]
            found += [(n, SUPPRESS_MESSAGE) for n, text in lines.items() if SUPPRESS.search(text)]
        found += version_line_problems(path, lines, project)
        for n, message in sorted(found):
            yield path, n, message, lines.get(n, "").strip()
    yield from schema_problems(changes, project)
    yield from removed_tests(changes)
    # 프로젝트 값에 Detekt 명령이 있을 때만 실행한다. CI에서만 실행하는 프로젝트는 적지 않는다
    if hasattr(project, "DETEKT") and any(path.endswith(".kt") for path in changes.added):
        yield from detekt_problems(changes.added, project)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def split_kotlin(text, keep_strings=False):
    """줄마다 (문자열·주석을 뺀 코드, 한글 문자열이 시작하는 (줄, 칸) 목록, 주석)으로 나눈다.

    keep_strings면 코드에 문자열을 그대로 남긴다. 여러 줄 문자열(큰따옴표 세 개)은 남기지 않는다.
    """
    code, korean, comments = [""], [[]], [""]
    start = (0, 0)  # 지금 읽는 문자열이 시작한 자리
    i, state, depth = 0, "code", 0
    quotes = '"' if keep_strings else '""'
    stack = []  # 문자열 템플릿 ${ } 안의 중괄호 깊이

    def put(target, ch):
        if keep_strings and state == "string" and target is korean and ch != "\n":
            code[-1] += ch
        if ch == "\n":
            code.append(""); korean.append([]); comments.append("")
        elif target is korean:
            if KOREAN.match(ch) and start not in korean[-1]:
                korean[-1].append(start)
        else:
            target[-1] += ch

    while i < len(text):
        ch, two, three = text[i], text[i:i + 2], text[i:i + 3]
        if state == "code":
            if two == "//":
                state = "line"; i += 2; continue
            if two == "/*":
                state, depth = "block", 1; i += 2; continue
            if three == '"""':
                state = "raw"; i += 3; start = (len(code) - 1, len(code[-1])); code[-1] += quotes; continue
            if ch == '"':
                state = "string"; i += 1; start = (len(code) - 1, len(code[-1])); code[-1] += quotes; continue
            if ch == "'":
                end = re.match(r"'(\\u[0-9a-fA-F]{4}|\\.|[^\\\n])'", text[i:])
                if end:
                    i += end.end(); code[-1] += "''"; continue
            if stack and ch == "{":
                stack[-1][1] += 1
            elif stack and ch == "}":
                if stack[-1][1] == 0:
                    state, _, start = stack.pop(); i += 1; continue
                stack[-1][1] -= 1
            put(code, ch)
        elif state == "line":
            put(comments, ch)
            if ch == "\n":
                state = "code"
        elif state == "block":
            if two == "*/":
                depth -= 1; i += 2
                if depth == 0:
                    state = "code"
                continue
            if two == "/*":
                depth += 1; i += 2; continue
            put(comments, ch)
        else:
            if two == "${":
                stack.append([state, 0, start]); state = "code"; i += 2; continue
            if state == "string" and ch == "\\":
                put(korean, "\\"); i += 2; continue
            if state == "raw" and three == '"""':
                state = "code"; i += 3; code[-1] += '"' * keep_strings; continue
            if state == "string" and ch in '"\n':
                state = "code"
                code[-1] += '"' * keep_strings
                if ch == "\n":
                    put(code, ch)
                i += 1; continue
            put(korean, ch)
        i += 1
    return code, korean, comments


def without_kotlin_comments(text):
    """주석만 뺀 Kotlin 코드. 문자열은 남긴다."""
    return split_kotlin(text, keep_strings=True)[0]


def preview_lines(code, annotations):
    """미리보기 함수에 속한 줄 번호. 어노테이션부터 함수 본문이 끝나는 곳까지다."""
    lines, i = set(), 0
    while i < len(code):
        if not re.search(rf"@(?:{'|'.join(annotations)})\b", code[i]) or "annotation class" in code[i]:
            i += 1
            continue
        start, state, parens, braces = i, "head", 0, 0
        while i < len(code) and state != "end":
            text = code[i]
            if state == "head" and re.search(r"\bannotation class\b", text):
                state = "end"  # 미리보기 어노테이션을 정의하는 클래스
            position = 0
            if state == "head":
                fun = re.search(r"\bfun\b", text)
                if fun:
                    state, position = "signature", fun.end()
            for ch in text[position:] if state in ("signature", "block") else "":
                if ch in "()":
                    parens += 1 if ch == "(" else -1
                elif state == "signature" and parens == 0 and ch == "=":
                    state = "expression"
                    break
                elif ch in "{}" and (state == "block" or parens == 0):
                    state = "block"
                    braces += 1 if ch == "{" else -1
            if state == "block" and braces <= 0:
                state = "end"
            elif state == "expression" and (i + 1 >= len(code) or not code[i + 1].strip()):
                state = "end"  # `fun P() = ...`은 빈 줄에서 끝난 것으로 본다
            i += 1
        lines.update(range(start + 1, i + 1))
    return lines


def not_shown(code, start):
    """이 자리에서 시작하는 문자열이 `requireNotNull(x) { "..." }`나 `Exception("...")`처럼 화면에 보이지 않는 곳에 쓰였는지."""
    line, column = start
    if code[line][column + 2:].startswith(".toRegex"):
        return True
    before = "\n".join([*code[max(0, line - 30):line], code[line][:column]])
    opened = unclosed(before)
    if opened < 0:
        return False
    callee = before[:opened].rstrip()
    if before[opened] == "{" and callee.endswith(")"):
        callee = callee[:unclosed(callee[:-1])].rstrip()  # 람다 앞의 (인자)를 뺀다
    return bool(NOT_SHOWN.search(callee))


def unclosed(text):
    """뒤에서부터 찾아 아직 닫히지 않은 괄호의 위치. 없으면 -1."""
    depth = 0
    for i in range(len(text) - 1, -1, -1):
        if text[i] in ")}":
            depth += 1
        elif text[i] in "({":
            if depth == 0:
                return i
            depth -= 1
    return -1


def kotlin_problems(path, numbers, project):
    code, korean, comments = split_kotlin(read(path))
    main, test = "/src/main/" in path, "/src/test/" in path or "/src/androidTest/" in path
    ui = main and path.startswith(project.UI_MODULES)
    preview = preview_lines(code, project.PREVIEW_ANNOTATIONS) if main else set()
    for n in sorted(numbers):
        if n > len(code):
            continue
        c, m = code[n - 1], comments[n - 1]
        if main and "!!" in c:
            yield n, "`!!`를 쓰지 않는다. null을 처리하거나 메시지를 넣은 `requireNotNull`을 쓴다(development-rules.md 7절)"
        if main and re.search(r"\brunBlocking\b", c) and not c.lstrip().startswith("import "):
            yield n, "앱 코드에서 `runBlocking`을 쓰지 않는다(development-rules.md 5절)"
        if main and re.search(r"\.collectAsState\s*\(", c):
            yield n, "Flow는 `collectAsStateWithLifecycle()`로 수집한다(development-rules.md 6절)"
        if main and re.search(r"\bprivate\s+var\s+\w+[^=]*=\s*MutableStateFlow\b", c):
            yield n, "ViewModel의 내부 상태는 `private val`로 둔다(development-rules.md 5절)"
        if ui and project.THEME_DIR not in path and TEXT_STYLE.search(c) and not c.lstrip().startswith("import "):
            yield n, "글자 모양은 `MaterialTheme`에서 가져온다(development-rules.md 6절)"
        name = re.search(r"\bfun\s+(\w+)", c)
        above = code[n - 2].strip() if n > 1 else ""
        annotated = c.lstrip().startswith("@") or above.startswith("@") or above == ")"  # 미리보기 안에 있는 함수는 뺀다
        if n in preview and name and annotated and not re.search(project.PREVIEW_NAME, name.group(1)):
            yield n, f"미리보기 함수의 이름이 규칙과 다르다({project.NAME_RULE})"
        if ui and project.THEME_DIR not in path and COLOR.search(c):
            yield n, "색은 `MaterialTheme`에서 가져온다. 새 색은 테마에 추가한다(development-rules.md 6절)"
        if ui and n not in preview and any(not not_shown(code, start) for start in korean[n - 1]):
            yield n, "화면 문자열은 문자열 리소스를 쓴다(development-rules.md 6절)"
        if test and re.search(r"@(?:org\.junit\.)?Ignore\b", c):
            yield n, "테스트를 실행하지 않게 하려면 사용자 승인이 필요하다(quality-standards.md 5절)"
        if SUPPRESS.search(c) and not c.lstrip().startswith("import ") or SUPPRESS_COMMENT.search(m):
            yield n, SUPPRESS_MESSAGE


def database_version(text):
    """`@Database(...)` 안에 적힌 버전의 (줄 번호, 버전). 없으면 None."""
    code = "\n".join(split_kotlin(text)[0])  # 주석과 문자열은 뺀다
    for opened in re.finditer(r"@Database\s*\(", code):
        for found in re.finditer(r"\bversion\s*=\s*(\d+)", code[opened.end():]):
            before = code[opened.end():opened.end() + found.start()]
            if before.count("(") == before.count(")"):  # 이 어노테이션의 인자일 때만
                return code.count("\n", 0, opened.end() + found.start(1)) + 1, found.group(1)
    return None


def version_problems(path, lines, changes, project):
    line, version = database_version(read(path)) or (0, "")
    if line not in lines or version in [(database_version(text) or (0, ""))[1] for text in changes.before(path)]:
        return
    sources = "\n".join("\n".join(split_kotlin(read(f))[0]) for f in glob.glob(f"{project.DATABASE_DIR}src/main/**/*.kt", recursive=True))
    missing = []
    if not glob.glob(f"{project.DATABASE_DIR}schemas/**/{version}.json", recursive=True):
        missing.append("스키마 JSON")
    if not re.search(rf"Migration\s*\(\s*\d+\s*,\s*{version}\s*[,)]|Migration\s*\([^()]*\b(?:to|endVersion)\s*=\s*{version}\b", sources):
        missing.append("마이그레이션")
    if missing:
        yield line, (f"DB 버전을 {version}(으)로 올렸는데 {', '.join(missing)}이 없다. "
                     f"{project.DATABASE_RISK}. 마이그레이션은 개발자 승인을 받는다({project.DATABASE_RULE})")


def database_versions(read_all):
    """DB 클래스마다 적힌 버전."""
    return sorted(version[1] for version in map(database_version, read_all) if version)


def entities(text):
    """Entity마다 {클래스: (테이블 설정, {열 이름: (어노테이션과 타입, 생성자 기본값이 있는지, 줄 번호)})}."""
    code = "\n".join(without_kotlin_comments(text))
    found = {}
    for start in re.finditer(r"@Entity\b", code):
        end, settings = start.end(), ""
        if code[end:].lstrip().startswith("("):
            opened = code.index("(", end)
            end = closed(code, opened) + 1
            settings = compact(code[opened:end])
        name = re.compile(r"\bclass\s+(\w+)[^({]*").search(code, end)
        if not name:
            continue
        columns, after = {}, name.end()
        if code[after:after + 1] == "(":
            stop = closed(code, after)
            for offset, text_of in arguments(code[after + 1:stop]):
                columns.update(column(text_of, code.count("\n", 0, after + 1 + offset) + 1))
            after = stop + 1
        body = re.compile(r"[^{}@]*?\{").match(code, after)
        if body:  # 본문에 선언한 속성도 저장되는 열이다. 저장할 값이 없는 `get()` 속성은 뺀다
            inside = code[body.end():closed(code, body.end() - 1)]
            for item in re.finditer(r"^[ \t]*((?:@\w+(?:\([^)]*\))?\s*)*(?:lateinit\s+)?va[lr]\s+\w+[^\n]*)", inside, re.M):
                if not re.search(r"\bget\s*\(", item.group(1)) and ("=" in item.group(1) or "lateinit" in item.group(1)):
                    columns.update({k: (kind, False, n) for k, (kind, _, n) in
                                    column(item.group(1), code.count("\n", 0, body.end() + item.start(1)) + 1).items()})
        found[name.group(1)] = (settings, columns)
    return found


def compact(code):
    """빈칸, 줄바꿈, 끝에 붙인 쉼표처럼 뜻과 상관없는 차이를 없앤다."""
    return re.sub(r",(?=[)\]])", "", "".join(code.split()))


def closed(code, opened):
    """code[opened]에서 연 괄호가 닫히는 위치."""
    depth, i = 0, opened
    while i < len(code):
        if code[i] == '"':
            i = re.compile(r'"(?:\\.|[^"\\\n])*"?').match(code, i).end()
            continue
        depth += (code[i] in "({[") - (code[i] in ")}]")
        if depth == 0:
            return i
        i += 1
    return len(code)


def arguments(text):
    """괄호 안을 바깥쪽 쉼표로 나눠 (처음 글자의 위치, 내용)을 돌려준다."""
    depth = start = i = 0
    while i <= len(text):
        ch = text[i] if i < len(text) else ","
        if ch == '"':
            i = re.compile(r'"(?:\\.|[^"\\\n])*"?').match(text, i).end()
            continue
        depth += (ch in "({[<") - (ch in ")}]" or ch == ">" and text[i - 1] != "-")
        if ch == "," and (depth == 0 or i == len(text)):
            item = text[start:i]
            if item.strip():
                yield start + len(item) - len(item.lstrip()), item.strip()
            start = i + 1
        i += 1


def column(declaration, line):
    """속성 선언 하나를 {열 이름: (어노테이션과 타입, 기본값이 있는지, 줄 번호)}로 바꾼다. 저장하지 않는 것은 뺀다."""
    declared = re.search(r"\bva[lr]\s+(\w+)\s*:?\s*([^=]*)(=?)", declaration)
    if not declared or "@Ignore" in declaration:
        return {}
    annotations = compact(declaration[:declared.start()])
    named = re.search(r"@ColumnInfo\([^)]*?\bname=\"([^\"]*)\"", annotations)
    line += declaration.count("\n", 0, declared.start())
    kind = re.sub(r"@\w+:", "@", re.sub(r"\b(?:private|internal|public|override|lateinit|protected)$", "", annotations))
    return {named.group(1) if named else declared.group(1): (kind + "".join(declared.group(2).split()), bool(declared.group(3)), line)}


def schema(found):
    """기본값과 줄 번호처럼 스키마와 상관없는 것을 뺀 모양."""
    return {name: (settings, {k: kind for k, (kind, _, _) in columns.items()}) for name, (_, settings, columns) in found.items()}


def database_sources(tree, changes, project):
    """그 상태의 DB 모듈 코드 {경로: 내용}."""
    return {path: changes.text(tree, path) for path in sorted(changes.files(tree))
            if path.startswith(project.DATABASE_DIR + "src/main/") and path.endswith(".kt")}


def schema_problems(changes, project):
    """Entity가 어느 파일에 있든 DB 전체를 모아 비교한다."""
    changed = [*changes.added, *changes.deleted]
    for path in changed:
        if path.startswith(project.DATABASE_DIR + "schemas/") and (path in changes.deleted or changes.before(path)):
            yield path, 1, f"이미 있던 버전의 스키마 JSON이 바뀌거나 없어졌다. 스키마를 바꾸면 DB 버전을 올리고 마이그레이션을 넣는다({project.DATABASE_RULE})", ""
    if not any(path.startswith(project.DATABASE_DIR + "src/main/") and path.endswith(".kt") for path in changed):
        return

    def read_database(tree):
        sources = database_sources(tree, changes, project)
        found = {name: (path, *entity) for path, text in sources.items() if "@Entity" in text for name, entity in entities(text).items()}
        return found, database_versions(sources.values())

    now, versions = read_database(changes.now)
    before = [read_database(tree) for tree in changes.known]
    for name, (path, _, columns) in now.items():
        old = [found[name][2] for found, _ in before if name in found]
        for key, (_, default, line) in columns.items():
            if old and default and not any(key in known for known in old):
                yield path, line, f"Entity에 추가한 항목에는 생성자 기본값을 넣지 않는다. 저장할 때 빠뜨려도 컴파일된다({project.DATABASE_RULE})", key
    if schema(now) in [schema(found) for found, _ in before] or versions not in [known for _, known in before]:
        return
    first, start = schema(now), schema(before[0][0])
    for name in sorted({*first, *start}):
        if first.get(name) != start.get(name):
            path, _, columns = now.get(name) or before[0][0][name]
            lines = [line for _, _, line in columns.values() if line in changes.added.get(path, {})]
            yield path, min(lines or [1]), (f"DB 스키마(`{name}`)가 바뀌었는데 DB 버전이 그대로다. 버전을 올리고 마이그레이션과 새 스키마 JSON을 함께 넣는다. "
                                            f"이미 올렸고 아직 배포하지 않은 버전이면 그대로 둔다({project.DATABASE_RULE})"), ""


def module_of(path):
    return path.split("/src/")[0]


def without_comments(xml):
    """XML 주석을 지운다. 줄 번호는 그대로 둔다."""
    return re.sub(r"<!--.*?-->", lambda found: "\n" * found.group().count("\n"), xml, flags=re.S)


def resource_owners(project):
    owners = collections.defaultdict(set)
    for pattern in project.RESOURCE_DIRS:
        for root in glob.glob(pattern):
            for path in glob.glob(f"{root}/values*/*.xml"):
                for kind, name in RESOURCE_NAME.findall(without_comments(read(path))):
                    owners[(kind, name)].add(module_of(path))
            for path in glob.glob(f"{root}/drawable*/*"):
                owners[("drawable", os.path.basename(path).split(".")[0])].add(module_of(path))
    return owners


def resource_problems(path, lines, owners, changes, project):
    message = "`{}` 이름이 다른 모듈({})에도 있다. 하나만 앱에 쓰이므로 이름을 겹치지 않게 한다(" + project.RESOURCE_RULE + ")"
    if "/src/main/res/values" in path:
        existing = set(RESOURCE_NAME.findall(without_comments("\n".join(changes.before(path)))))
        for n, text in sorted(lines.items()):
            for kind, name in RESOURCE_NAME.findall(text):
                if kind in ("string", "string-array", "plurals") and (kind, name) not in existing and not re.fullmatch(project.STRING_NAME, name):
                    yield n, f"문자열 리소스 `{name}`의 이름이 규칙과 다르다({project.NAME_RULE})"
                others = sorted(owners[(kind, name)] - {module_of(path)})
                if others and (kind, name) in existing:
                    yield n, (f"`{name}`은 다른 모듈({', '.join(others)})에도 있고 하나만 앱에 쓰인다. 실제로 쓰이는 쪽을 고쳤는지 "
                              f"확인한다({project.RESOURCE_RULE})")
                elif others:
                    yield n, message.format(name, ", ".join(others))
    elif DRAWABLE in path and not changes.before(path):
        name = os.path.basename(path).split(".")[0]
        if not re.fullmatch(project.DRAWABLE_NAME, name):
            yield 1, f"이미지 리소스 `{name}`의 이름이 규칙과 다르다({project.NAME_RULE})"
        others = sorted(owners[("drawable", name)] - {module_of(path)})
        if others:
            yield 1, message.format(name, ", ".join(others))


def version_line_problems(path, lines, project):
    if path.endswith((".kt", ".kts")):
        shown = without_kotlin_comments(read(path))
        lines = {n: shown[n - 1] for n in lines if n <= len(shown)}
    elif path.endswith((".toml", ".properties")):
        lines = {n: re.sub(r"^\s*[#!].*|\s#[^\"']*$", "", text) for n, text in lines.items()}
    else:
        return []
    build_file = path.endswith((".toml", ".properties", ".kts")) or path.startswith("build-logic/")
    found = []
    for n, text in lines.items():
        if build_file and PRE_RELEASE.search(text):
            found.append((n, "사전 출시 버전(alpha, beta, rc 등)은 개발자 승인 없이 쓰지 않는다(AGENTS.md 4절)"))
        if build_file and any(fnmatch.fnmatch(path, pattern) and re.search(line, text) for pattern, line in project.BUILD_VERSIONS):
            found.append((n, "빌드 도구나 플랫폼 버전이 바뀌었다. 의존성 작업에서 함께 바꾸지 않고 개발자에게 알린다(AGENTS.md 4절)"))
    return found


def tests_in(text):
    """{테스트 함수 이름: 본문}. 실행되는 테스트만 센다."""
    code = "\n".join(without_kotlin_comments(text))
    found = {}
    for test in re.finditer(r"@(?:org\.junit\.|kotlin\.test\.)?Test\b(?:\s*\([^)]*\))?((?:\s*@[\w.]+(?:\([^)]*\))?)*)\s*(?:\w+\s+)*?fun\s+(`[^`]+`|\w+)", code):
        following = re.compile(r"\n\s*(?:@\w|(?:\w+\s+)*fun\b|\}\s*$)").search(code, test.end())
        found[test.group(2)] = "".join(code[test.end():following.start() if following else len(code)].split())
    return found


def removed_tests(changes):
    is_test = lambda path: path.endswith(".kt") and ("/src/test/" in path or "/src/androidTest/" in path)
    before = {path: tests_in(changes.text(changes.start, path)) for path in [*changes.added, *changes.deleted] if is_test(path)}
    now = {path: tests_in(read(path)) if path in changes.added else {} for path in before}
    # 새로 생긴 테스트. 없어진 테스트를 여기로 옮기거나 이름을 바꾼 것일 수 있다
    new = [(name, body) for path, tests in now.items() for name, body in tests.items() if name not in before[path]]
    for path, tests in sorted(before.items()):
        for name, body in tests.items():
            if name in now[path] or not changes.removed(path, lambda tree: name in tests_in(changes.text(tree, path))):
                continue
            moved = next((item for item in new if item[0] == name or item[1] == body), None)
            if moved:
                new.remove(moved)  # 새 테스트 하나는 없어진 테스트 하나와만 짝짓는다
                continue
            yield path, 1, f"테스트 `{name.strip('`')}`이(가) 없어졌다. 테스트를 지우거나 실행하지 않게 하려면 사용자 승인이 필요하다(quality-standards.md 5절)", ""


def detekt_problems(paths, project):
    env = dict(os.environ)
    if os.access("/usr/libexec/java_home", os.X_OK):
        home = subprocess.run(["/usr/libexec/java_home", "-v", project.JDK_VERSION], capture_output=True, text=True)
        if home.returncode == 0:
            env["JAVA_HOME"] = home.stdout.strip()
    failed = "Detekt를 실행하지 못했다. 원인을 확인하고, 해결할 수 없으면 실행하지 못했다고 답에 적는다(development-rules.md 3절)"
    try:
        result = subprocess.run(project.DETEKT, capture_output=True, encoding="utf-8", errors="replace", env=env, stdin=subprocess.DEVNULL,
                                timeout=project.DETEKT_TIMEOUT_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as error:
        yield "", 0, f"{failed}: {error}", ""
        return
    if result.returncode == 0:
        return
    output = result.stdout + result.stderr
    root = os.path.realpath(os.getcwd()) + "/"
    found = sorted(set(re.findall(r"^(/\S.*?:\d+):\d+: (.*\[\w+\])\s*$", output, re.M)))
    if not found:
        reason = " ".join(re.findall(r"^> (.+)$", output, re.M)[-1:]) or output.strip()[-300:]
        yield "", 0, f"{failed}: {reason}", ""
        return
    for place, message in found:
        place, message = place.replace(root, ""), message.replace(root, "")
        if place.rsplit(":", 1)[0] not in paths:
            continue  # 개발자가 고친 다른 파일
        path, n = place.rsplit(":", 1)
        yield path, n, message, ""

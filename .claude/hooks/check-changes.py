#!/usr/bin/env python3
"""Claude Code hook: 작업을 마칠 때 Claude가 이번에 바꾼 내용이 규칙을 지키는지 검사한다.

이 파일은 프로젝트와 프레임워크에 상관없이 그대로 쓴다. 규칙은 규칙 파일(android_rules.py 등)에,
프로젝트마다 다른 값은 project_values.py에 있다.

- UserPromptSubmit: 작업을 시작할 때의 파일 상태를 저장소 밖 임시 폴더에 저장한다.
- Stop: 지금 파일을 그 상태, 그리고 이번 작업 전에 만들어진 커밋과 비교해 이번에 바꾼 것만 검사한다.
  그래서 기존 코드, 개발자가 미리 고쳐 둔 코드, 병합해 온 코드, 옮기기만 한 줄은 알리지 않는다.
- 위반이 있으면 Claude에게 알려 고치게 한다. 같은 위반으로 두 번 막지 않는다.
  그래도 남은 위반은 사용자에게 보여 준다.
"""
import collections
import fnmatch
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True  # 저장소에 __pycache__를 만들지 않는다

PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
OBJECTS = {}  # 파일 상태를 저장소가 아니라 임시 폴더에 저장하게 하는 환경 변수. main에서 정한다


def git(*args, **env):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", **OBJECTS, **env)
    result = subprocess.run(["git", "-c", "core.quotepath=off", "-c", "core.safecrlf=false", *args], capture_output=True, env=env)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip().split("\n")[0])
    return result.stdout.decode("utf-8", "replace")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def snapshot(folder):
    """지금 파일 상태를 Git 트리로 저장하고 그 ID를 돌려준다. 저장소의 스테이지와 객체는 건드리지 않는다."""
    index, copy = git("rev-parse", "--git-path", "index").strip(), os.path.join(folder, "index")
    if os.path.isfile(index):
        shutil.copyfile(index, copy)
    elif os.path.isfile(copy):
        os.remove(copy)
    git("add", "-A", GIT_INDEX_FILE=copy)
    return git("write-tree", GIT_INDEX_FILE=copy).strip()


def head_moves():
    """HEAD가 거쳐 온 커밋. 최근 것이 앞에 온다."""
    return git("log", "--walk-reflogs", "--format=%H", "HEAD").split()


def earlier_commits(state):
    """지금 코드의 바탕이 된 커밋 중 이번 작업에서 만들지 않은 것. 병합해 온 브랜치의 커밋도 들어간다."""
    moves = head_moves()
    # 병합했다가 되돌린 것처럼 작업 중에 거쳐 간 커밋도 본다
    tips = {git("rev-parse", "HEAD").strip(), *moves[:max(len(moves) - state["moves"], 0)]}
    parents = {}
    for line in git("log", "-n", "500", "--format=%H %ct %P", *sorted(tips), "--not", *state["commits"]).splitlines():
        commit, created, *before = line.split()
        if int(created) >= state["started"]:
            parents[commit] = before
    return sorted((tips | {p for before in parents.values() for p in before}) - set(parents))


def added_lines(old, new):
    """old 뒤로 추가된 줄 {경로: {줄 번호: 내용}}과, 지워진 줄의 개수."""
    options = ["-r", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames"]
    paths = git("diff-tree", *options, "--name-only", "--diff-filter=AMT", old, new).splitlines()
    added, removed, path = {p: {} for p in paths}, collections.Counter(), None
    number = old_left = new_left = 0
    patch = git("diff-tree", *options, "-p", "-U0", "--inter-hunk-context=0", "--src-prefix=a/", "--dst-prefix=b/", old, new)
    for line in patch.split("\n"):
        # 조각(@@)에 적힌 줄 수만큼은 내용이고, 나머지는 머리글이다. "++ i" 같은 코드를 머리글로 착각하지 않는다.
        if old_left and line.startswith("-"):
            old_left -= 1
            removed[line[1:].strip()] += 1
        elif new_left and line.startswith("+"):
            new_left -= 1
            if path in added:
                added[path][number] = line[1:]
            number += 1
        elif line.startswith("+++ "):
            path = line[6:].rstrip("\t")
        elif line.startswith("@@"):
            old_count, number, new_count = re.match(r"@@ -\d+(,\d+)? \+(\d+)(,\d+)? @@", line).groups()
            old_left, number, new_left = int((old_count or ",1")[1:]), int(number), int((new_count or ",1")[1:])
    return added, removed


def changes(known, now):
    """known(이번 작업 전의 상태들) 어디에도 없던 줄 {경로: {줄 번호: 내용}}. 옮기거나 들여쓰기만 바꾼 줄은 뺀다."""
    results = [added_lines(old, now) for old in known]
    added, removed = results[0]
    for other, _ in results[1:]:
        added = {path: {n: text for n, text in lines.items() if n in other[path]} for path, lines in added.items() if path in other}
    for path in sorted(added):
        for n, text in sorted(added[path].items()):
            if text.strip() and removed[text.strip()] > 0:
                removed[text.strip()] -= 1
                del added[path][n]
    return added


class Changes:
    """이번 작업에서 바뀐 것. 규칙 파일은 이것만 보고 검사한다."""

    def __init__(self, state, now):
        self.start, self.head, self.now = state["start"], state["head"], now
        self.listed = {}  # 한 번 읽은 파일 목록
        self.known = [self.start, *earlier_commits(state)]
        self.added = changes(self.known, now)  # {경로: {줄 번호: 추가된 내용}}. 줄이 지워지기만 한 파일도 들어간다
        gone = git("diff-tree", "-r", "--no-renames", "--name-only", "--diff-filter=D", self.start, now).splitlines()
        self.deleted = [path for path in gone if self.removed(path, lambda tree: self.exists(tree, path))]

    def files(self, tree):
        if tree not in self.listed:
            self.listed[tree] = set(git("ls-tree", "-r", "--name-only", tree).splitlines())
        return self.listed[tree]

    def exists(self, tree, path):
        return path in self.files(tree)

    def text(self, tree, path):
        return git("show", f"{tree}:{path}") if self.exists(tree, path) else ""

    def before(self, path):
        """이번 작업 전의 상태들에 있던 이 파일의 내용."""
        return [self.text(tree, path) for tree in self.known if self.exists(tree, path)]

    def removed(self, path, present):
        """시작할 때 있던 것이 없어졌을 때, 병합해 온 쪽에서 지운 것이 아니라 이번 작업에서 지운 것인지."""
        return all(present(tree) or not present(self.head) for tree in self.known[1:])


def common_problems(changes, project):
    """어느 프로젝트에서나 하는 검사."""
    for path in sorted([*changes.added, *changes.deleted]):
        if any(fnmatch.fnmatch(path, pattern) for pattern in project.CHECK_SETTINGS):
            yield path, 1, "검사 설정이 바뀌었다. 검사 설정과 기존 경고 목록은 사용자 승인 없이 바꾸지 않는다(quality-standards.md 5절)", ""
    for path, lines in sorted(changes.added.items()):
        if any(fnmatch.fnmatch(os.path.basename(path), pattern) for pattern in project.SECRET_FILES) and not changes.before(path):
            yield path, 1, "인증 정보 파일은 저장소에 두지 않는다(AGENTS.md 3절)", ""
        for n, text in sorted(lines.items()):
            if PRIVATE_KEY.search(text):
                yield path, n, "비밀 키를 저장소에 두지 않는다(AGENTS.md 3절)", ""


def find_problems(changes, project):
    """[(같은 위반인지 비교할 값, 알릴 내용)]"""
    problems, digits = [], re.compile(r"\d+")
    for check in [common_problems, *[importlib.import_module(name).problems for name in project.RULES]]:
        for path, n, message, detail in check(changes, project):
            # 함수 길이처럼 고치는 동안 바뀌는 숫자는 비교할 때 뺀다
            problems.append((f"{path}|{digits.sub("", message)}|{detail}", f"{path}:{n} {message}" if path else message))
    return problems


def main(event):
    os.chdir(os.environ.get("CLAUDE_PROJECT_DIR") or event["cwd"])
    os.chdir(git("rev-parse", "--show-toplevel").strip())
    folder = os.path.join(tempfile.gettempdir(), "claude-check-changes", re.sub(r"[^\w-]", "_", event.get("session_id", "none")))
    objects, state_path = os.path.join(folder, "objects"), os.path.join(folder, "state.json")
    os.makedirs(objects, mode=0o700, exist_ok=True)
    repository = os.path.abspath(git("rev-parse", "--git-path", "objects").strip())
    OBJECTS.update(GIT_OBJECT_DIRECTORY=objects, GIT_ALTERNATE_OBJECT_DIRECTORIES=repository)
    state = {"working": False, "reported": []}
    if os.path.isfile(state_path):
        state.update(json.loads(read(state_path)))
    else:
        begin(state, git("rev-parse", "HEAD^{tree}").strip())  # 시작할 때의 기록이 없으면 마지막 커밋과 비교한다

    output = None
    if event.get("hook_event_name") == "UserPromptSubmit":
        # 앞 작업이 중간에 끊겼으면 그때 바꾼 코드를 아직 검사하지 않았으므로 처음 상태를 그대로 둔다.
        if not state["working"]:
            shutil.rmtree(objects)
            os.mkdir(objects)
            begin(state, snapshot(folder))
        state["working"] = True
    else:
        now = snapshot(folder)
        state["working"], output = check(state, now)
        if not state["working"]:
            begin(state, now)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f)
    if output:
        print(json.dumps(output))


def begin(state, tree):
    """지금부터를 새 작업으로 본다."""
    # 시작할 때 있던 커밋, 거쳐 온 횟수, 시각(초). 이번 작업에서 만든 커밋을 가려낼 때 쓴다.
    commits = git("rev-parse", "HEAD", "--branches", "--remotes").split()
    state.update(start=tree, head=git("rev-parse", "HEAD").strip(), commits=sorted(set(commits)), moves=len(head_moves()), started=int(time.time()))


def check(state, now):
    """(작업을 이어 가는지, 출력할 내용)을 돌려준다."""
    if now == state["start"]:
        return False, None
    changed = Changes(state, now)
    if not changed.added and not changed.deleted:
        return False, None  # Claude가 바꾼 것이 없다

    problems = find_problems(changed, importlib.import_module("project_values"))
    new = [text for key, text in problems if key not in state["reported"]]
    state["reported"] = sorted({key for key, _ in problems})
    if new:
        reason = ("이번에 바꾼 내용에 규칙과 다른 곳이 있다. 고친 뒤 마친다. 사용자가 이미 승인한 것이면 그대로 두고, "
                  "고치지 않은 것은 이유를 답에 적는다.\n" + "\n".join(f"- {text}" for text in new[:30]))
        if len(new) > 30:
            reason += f"\n- 그 밖에 {len(new) - 30}개"
        return True, {"decision": "block", "reason": reason}
    if problems:
        return False, {"systemMessage": "규칙 검사에서 남은 항목:\n" + "\n".join(f"- {text}" for _, text in problems)}
    return False, None


if __name__ == "__main__":
    try:
        main(json.loads(sys.stdin.buffer.read().decode("utf-8")))
    except Exception as error:  # 검사 스크립트의 오류로 작업을 막지 않되, 검사하지 못한 것은 알린다
        print(json.dumps({"systemMessage": f"규칙 검사를 실행하지 못했다: {type(error).__name__}: {error}"}))

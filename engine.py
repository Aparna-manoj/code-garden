"""Starts runner.py for each run and checks the learner's answer."""
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

from data import SETUP

RUNNER = str(Path(__file__).with_name("runner.py"))


def _run(job):
    fail = dict(ok=False, output="", steps=[], columns=[], rows=[], check=None, story=[], error="")
    if len(job["code"]) > 5000:
        return {**fail, "error": "That code is too long for this lesson."}
    try:
        done = subprocess.run([sys.executable, "-I", RUNNER], input=json.dumps(job),
                              capture_output=True, text=True, timeout=6)
        return json.loads(done.stdout)
    except subprocess.TimeoutExpired:
        return {**fail, "error": "Your code ran too long. Check your loop."}
    except (ValueError, OSError):
        return {**fail, "error": "The code could not finish. Try a smaller step."}


def run_python(code, inputs=()):
    return _run(dict(kind="python", code=code, inputs=list(inputs)))


def run_sql(code, check=None, setup=SETUP):
    return _run(dict(kind="sql", code=code, check=check, setup=setup))


def used(code):
    """Names and building blocks found in Python code."""
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return set()
    found = set()
    for node in ast.walk(tree):
        found.add(type(node).__name__)
        for field in ("id", "name", "attr", "module"):
            value = getattr(node, field, None)
            if isinstance(value, str):
                found.add(value)
    return found


def tidy(text):
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def check_python(code, level):
    mine = run_python(code, level["inputs"])
    goal = run_python(level["answer"], level["inputs"])
    good = mine["ok"] and goal["ok"] and tidy(mine["output"]) == tidy(goal["output"])
    good = good and set(level["need"]) <= used(code)
    if good and level["hidden"]:  # a second, secret input stops typed-in answers
        a = run_python(code, level["hidden"])
        b = run_python(level["answer"], level["hidden"])
        good = a["ok"] and tidy(a["output"]) == tidy(b["output"])
    return good, mine


def no_comments(sql):
    return re.sub(r"--[^\n]*|/\*.*?\*/", " ", sql, flags=re.S)


def check_sql(code, level):
    mine = run_sql(code, level["check"])
    goal = run_sql(level["answer"], level["check"])
    if not (mine["ok"] and goal["ok"]):
        return False, mine
    if level["check"]:
        good = mine["check"]["rows"] == goal["check"]["rows"]
    else:
        a, b = mine["rows"], goal["rows"]
        if not re.search(r"\border\s+by\b", level["answer"], re.I):
            a, b = sorted(a, key=repr), sorted(b, key=repr)
        good = a == b and len(mine["columns"]) == len(goal["columns"])
    text = no_comments(code)
    good = good and all(re.search(p, text, re.I) for p in level["need"])
    return good, mine


def sql_story(code):
    """A teaching picture for one simple SELECT on one table (logical order only)."""
    text = no_comments(code).strip().rstrip(";")
    match = re.search(r"\bfrom\s+(\w+)", text, re.I)
    if (not match or not text.lower().startswith("select") or ";" in text
            or len(re.findall(r"\bselect\b", text, re.I)) != 1
            or re.search(r"\b(join|union)\b|,\s*\w+\s+where\b", text, re.I)):
        return []
    name = match.group(1)
    start = run_sql(f"SELECT * FROM {name}")
    if not start["ok"]:
        return []
    steps = [(f"1. FROM: open {name}", start)]
    where = re.search(r"\bwhere\b(.*?)(?=\bgroup\s+by\b|\border\s+by\b|\blimit\b|$)", text, re.I | re.S)
    if where:
        kept = run_sql(f"SELECT * FROM {name} WHERE {where.group(1)}")
        if kept["ok"]:
            steps.append(("2. WHERE: keep matching rows", kept))
    return steps

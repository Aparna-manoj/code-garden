"""Run:  python tests.py"""
import tempfile
from pathlib import Path

import auth
import engine
from content_python import LEVELS
from content_sql import SQL, SQLITE

problems = []
for name, levels, check in [("Python", LEVELS, engine.check_python), ("SQL", SQL, engine.check_sql),
                            ("SQLite", SQLITE, engine.check_sql)]:
    for number, lv in enumerate(levels, 1):
        if len(set(lv["options"])) != 3:
            problems.append(f"{name} {number}: quiz choices")
        if lv["answer"] and (not check(lv["answer"], lv)[0] or check(lv["starter"], lv)[0]):
            problems.append(f"{name} {number}: {lv['title']}")

attacks = ["import os", "from os import system", "import json\njson.codecs.open('x')",
           "open('/etc/passwd').read()", "().__class__.__base__.__subclasses__()",
           "eval('1')", "exec('x=1')", "getattr(1, 'real')", "__import__('os')",
           "x=(i for i in [1])\nx.gi_frame.f_back", "'{0.__class__}'.format(1)",
           "match 1:\n    case object(__class__=c):\n        print(c)",
           "import collections\ncollections._sys", "while True:\n    pass", "x = 'a' * 10**11"]
for code in attacks:
    if engine.run_python(code)["ok"]:
        problems.append("Python not blocked: " + code)
for code in ["ATTACH 'x.db' AS x;", "VACUUM INTO 'x.db';", "SELECT load_extension('x');",
             "PRAGMA writable_schema=ON;",
             "WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c) SELECT sum(x) FROM c;"]:
    if engine.run_sql(code)["ok"]:
        problems.append("SQL not blocked: " + code)

with tempfile.TemporaryDirectory() as folder:
    auth.DB = Path(folder) / "test.db"
    mail, word = "Test@Example.com", "correct-horse-9"
    assert auth.sign_up("T", mail, word) == ""
    assert auth.sign_up("T", mail, word)                      # no duplicate account
    assert auth.sign_up("T", "b@example.com", "short")        # weak password refused
    assert auth.log_in(mail, word)[0]
    assert auth.log_in("' OR 1=1 --", word)[0] is None        # SQL injection text
    auth.save_level("test@example.com", "Python:0")
    assert auth.load_progress("test@example.com") == {"Python:0"}
    assert auth.load_progress("other@example.com") == set()
    assert word.encode() not in auth.DB.read_bytes()          # no plain password
    for _ in range(5):
        auth.log_in(mail, "wrong-password")
    assert auth.log_in(mail, word)[0] is None                 # locked for a minute

print("ALL TESTS PASSED" if not problems else "\n".join(problems))
raise SystemExit(bool(problems))

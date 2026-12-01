"""Runs learner code in a separate, short-lived Python process.

This blocks file, network and system access through a small allow-list. It lowers
risk, but it is NOT a professional sandbox. Keep this app on your own computer.
"""
import ast
import builtins
import io
import json
import sqlite3
import sys
import types

MAX_STEPS = 250
MAX_LINES = 200_000
MODULES = {
    "math": "sqrt floor ceil pi factorial gcd isqrt",
    "random": "randint choice shuffle seed random",
    "collections": "Counter defaultdict deque namedtuple",
    "functools": "reduce",
    "itertools": "chain product permutations combinations",
    "datetime": "date datetime timedelta",
    "re": "search match findall sub split fullmatch",
    "abc": "ABC abstractmethod",
    "json": "dumps loads",
}
SAFE = """print len sum min max range list dict str int float round sorted enumerate zip abs
bool set tuple frozenset isinstance issubclass type map filter reversed any all iter next chr ord
divmod pow hash id repr super property staticmethod classmethod object slice
Exception ValueError TypeError KeyError IndexError ZeroDivisionError FileNotFoundError
AttributeError NameError RuntimeError ArithmeticError LookupError OSError StopIteration""".split()
DUNDER_METHODS = {"__init__", "__str__", "__repr__", "__len__", "__eq__", "__lt__", "__add__",
                  "__enter__", "__exit__"}
BAD_PREFIX = ("_", "gi_", "cr_", "ag_", "f_", "tb_", "co_")
BAD_ATTR = {"format", "format_map", "mro"}


class StopRun(BaseException):
    pass


def check_safe(tree):
    for node in ast.walk(tree):
        if hasattr(ast, "Match") and isinstance(node, ast.Match):
            return "match is not used in these lessons."
        if isinstance(node, ast.Attribute):
            name = node.attr
            if name not in ("__init__", "__name__") and (name.startswith(BAD_PREFIX) or name in BAD_ATTR):
                return f"'.{name}' is not allowed here. (Use f-strings for formatting.)"
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.ImportFrom):
                if node.module not in MODULES or node.level:
                    return "That module is not allowed here."
                allowed = MODULES[node.module].split()
                if any(a.name not in allowed for a in node.names):
                    return "That import is not allowed here."
            elif any(a.name not in MODULES for a in node.names):
                return "Allowed modules: " + ", ".join(MODULES)
        # Every other place where code can create or use a name.
        for field in ("id", "name", "asname", "arg", "rest"):
            value = getattr(node, field, None)
            if isinstance(value, str) and value.startswith("__"):
                is_method = isinstance(node, ast.FunctionDef) and value in DUNDER_METHODS
                is_main = isinstance(node, ast.Name) and value == "__name__"
                if not (is_method or is_main):
                    return "Names starting with __ are not allowed here."
        if isinstance(node, (ast.Global, ast.Nonlocal)) and any(n.startswith("__") for n in node.names):
            return "That name is not allowed here."
    return None


def friendly(error):
    tips = {"SyntaxError": "Check quotes, brackets and the : sign.",
            "IndentationError": "Check the spaces at the start of each line.",
            "NameError": "A name is not known. Check spelling and quotes.",
            "IndexError": "That position is not there. Counting starts at 0.",
            "TypeError": "Two kinds of things did not fit together.",
            "KeyError": "That key is not in the dictionary.",
            "ValueError": "A value has the wrong form.",
            "ZeroDivisionError": "We cannot divide by zero.",
            "EOFError": "The code asked for more input than we have."}
    kind = type(error).__name__
    return f"{tips.get(kind, 'Read the message and try one small change.')} ({kind}: {error})"


def run_python(code, inputs):
    result = dict(ok=False, output="", error="", steps=[])
    try:
        tree = ast.parse(code)
        problem = check_safe(tree)
        if problem:
            result["error"] = problem
            return result
        compiled = compile(tree, "<learner>", "exec")
    except (SyntaxError, ValueError, RecursionError) as e:
        result["error"] = friendly(e)
        return result

    out = io.StringIO()
    size = [0]
    waiting = list(inputs)
    files = {}  # pretend files, kept only in memory

    def safe_print(*args, sep=" ", end="\n", **_):
        text = str(sep).join(str(a) for a in args) + str(end)
        size[0] += len(text)
        if size[0] > 20000:
            raise StopRun("Too much output. Check your loop.")
        out.write(text)

    def safe_input(prompt=""):
        if not waiting:
            raise EOFError("no more input")
        return waiting.pop(0)

    class PretendFile(io.StringIO):
        def __init__(self, name, mode):
            old = files.get(name, "") if mode in ("r", "a") else ""
            super().__init__(old)
            self.label, self.mode = name, mode
            if mode == "a":
                self.seek(0, 2)
            elif mode == "w":
                files[name] = ""

        def write(self, text):
            if self.mode == "r":
                raise OSError("This file is open for reading only.")
            if self.tell() + len(text) > 20000:
                raise StopRun("The pretend file is too big.")
            count = super().write(text)
            files[self.label] = self.getvalue()
            return count

    def safe_open(name, mode="r", encoding=None, newline=None):
        if mode not in ("r", "w", "a"):
            raise ValueError("Use mode r, w or a.")
        if mode == "r" and name not in files:
            raise FileNotFoundError(f"No file called {name}")
        return PretendFile(str(name), mode)

    def safe_import(name, globs=None, locs=None, fromlist=(), level=0):
        if name not in MODULES or level:
            raise ImportError("That module is not allowed here.")
        real = __import__(name)
        # Hand over only the listed tools, never the whole module.
        return types.SimpleNamespace(**{n: getattr(real, n) for n in MODULES[name].split()})

    allowed = {n: getattr(builtins, n) for n in SAFE}
    allowed.update(print=safe_print, input=safe_input, open=safe_open, __import__=safe_import,
                   __build_class__=builtins.__build_class__)
    space = {"__builtins__": allowed, "__name__": "__main__"}
    last, count = [None], [0]

    def show(frame):
        items = {}
        for k, v in list(frame.f_locals.items()):
            if k.startswith("__") or isinstance(v, (types.SimpleNamespace, types.FunctionType, type)):
                continue
            try:
                items[k] = repr(v)[:100]
            except Exception:
                items[k] = "..."
        return items

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != "<learner>":
            return None
        if event == "line":
            count[0] += 1
            if count[0] > MAX_LINES:
                raise StopRun("Too many steps. Check your loop.")
        if frame.f_code.co_name == "<module>" and event in ("line", "return"):
            if last[0] is not None and len(result["steps"]) < MAX_STEPS:
                result["steps"].append(dict(line=last[0], variables=show(frame),
                                            output=out.getvalue()[-1500:]))
            last[0] = frame.f_lineno if event == "line" else None
        return tracer

    try:
        sys.settrace(tracer)
        exec(compiled, space)
        result["ok"] = True
    except StopRun as e:
        result["error"] = str(e)
    except BaseException as e:
        result["error"] = friendly(e)
    finally:
        sys.settrace(None)
    result["output"] = out.getvalue()
    return result


def split_sql(text):
    parts, current = [], ""
    for char in text:
        current += char
        if char == ";" and sqlite3.complete_statement(current):
            parts.append(current)
            current = ""
    parts.append(current)
    # Drop pieces that hold only comments, spaces or semicolons.
    def real(p):
        lines = [l for l in p.splitlines() if not l.strip().startswith("--")]
        return "".join(lines).strip(" ;\t")
    return [p for p in parts if real(p)]


def guard(action, first, second, database, source):
    if action in (sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH):
        return sqlite3.SQLITE_DENY
    if action == sqlite3.SQLITE_PRAGMA and first not in ("table_info", "index_info", "foreign_keys"):
        return sqlite3.SQLITE_DENY
    if action == sqlite3.SQLITE_FUNCTION and second in ("load_extension", "randomblob", "zeroblob"):
        return sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_OK


def table(cursor):
    return dict(columns=[c[0] for c in cursor.description],
                rows=[list(r) for r in cursor.fetchmany(100)])


def run_sql(code, setup, check):
    result = dict(ok=False, columns=[], rows=[], error="", check=None, story=[])
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.executescript(setup)
    if hasattr(db, "setlimit"):
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 100_000)
    db.set_authorizer(guard)
    ticks = [0]

    def slow():
        ticks[0] += 1
        return int(ticks[0] > 500)

    db.set_progress_handler(slow, 1000)
    try:
        statements = split_sql(code)
        if not statements:
            result["error"] = "Type your SQL first."
            return result
        if len(statements) > 20:
            result["error"] = "Please use 20 statements or fewer."
            return result
        for statement in statements:
            cursor = db.execute(statement)
            if cursor.description:
                result.update(table(cursor))
        if check:
            result["check"] = table(db.execute(check))
        result["ok"] = True
    except (sqlite3.Error, sqlite3.Warning, ValueError) as e:
        result["error"] = f"Check spelling, commas and quotes. ({e})"
    finally:
        db.close()
    return result


if __name__ == "__main__":
    try:  # memory and CPU limits (not available on Windows)
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (512 * 2**20, 512 * 2**20))
        resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
    except (ImportError, ValueError, OSError):
        pass
    job = json.loads(sys.stdin.read())
    if job["kind"] == "python":
        answer = run_python(job["code"], job["inputs"])
    else:
        answer = run_sql(job["code"], job["setup"], job["check"])
    sys.__stdout__.write(json.dumps(answer, default=str))

import ast
import math
import re
import statistics
import subprocess
import sys
from decimal import Decimal, InvalidOperation
from typing import Set


_MAX_CODE_LENGTH = 8000
_MAX_AST_NODES = 300
_MATH_REQUEST = re.compile(
    r"\d\s*[+\-*/%^]\s*\d|\b(?:plus|minus|times|multiplied|divided|"
    r"square|squared|cube|cubed|square root|average|mean|median|"
    r"factorial|percentage|percent)\b",
    re.IGNORECASE,
)
_ALLOWED_BUILTINS = {
    "abs": abs,
    "all": all,
    "any": any,
    "dict": dict,
    "divmod": divmod,
    "enumerate": enumerate,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "pow": pow,
    "range": range,
    "reversed": reversed,
    "round": round,
    "set": set,
    "sorted": sorted,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
}
_ALLOWED_MATH = {
    name: getattr(math, name)
    for name in (
        "acos", "asin", "atan", "atan2", "ceil", "comb", "cos", "degrees",
        "dist", "e", "exp", "factorial", "floor", "fsum", "gcd", "hypot",
        "isclose", "lcm", "log", "log10", "log2", "perm", "pi", "prod",
        "radians", "sin", "sqrt", "tan", "tau",
    )
}
_ALLOWED_STATISTICS = {
    name: getattr(statistics, name)
    for name in ("mean", "median", "mode", "pstdev", "pvariance", "stdev", "variance")
}
_ALLOWED_CALLS = set(_ALLOWED_BUILTINS) | set(_ALLOWED_MATH) | set(_ALLOWED_STATISTICS) | {"print"}
_ALLOWED_NODES = {
    ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Return, ast.Assign,
    ast.AugAssign, ast.Expr, ast.If, ast.For, ast.While, ast.Break, ast.Continue,
    ast.Pass, ast.Name, ast.Load, ast.Store, ast.Constant, ast.BinOp, ast.UnaryOp,
    ast.BoolOp, ast.Compare, ast.IfExp, ast.Call, ast.keyword, ast.List, ast.Tuple,
    ast.Dict, ast.Set, ast.Subscript, ast.Slice, ast.ListComp, ast.SetComp,
    ast.DictComp, ast.GeneratorExp, ast.comprehension, ast.Add, ast.Sub, ast.Mult,
    ast.Div, ast.FloorDiv, ast.Mod, ast.Pow, ast.UAdd, ast.USub, ast.Not, ast.And,
    ast.Or, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.In,
    ast.NotIn, ast.Is, ast.IsNot,
}
_WORKER = r"""
import sys

def limited_range(*args):
    value = range(*args)
    if len(value) > 10000:
        raise ValueError("A loop may not iterate more than 10,000 times.")
    return value

def limited_print(*values):
    text = " ".join(str(value) for value in values)
    if len(text) > 4000:
        raise ValueError("Output is limited to 4,000 characters.")
    print(text)

safe = {
    "__builtins__": {},
    "abs": abs, "all": all, "any": any, "dict": dict, "divmod": divmod,
    "enumerate": enumerate, "len": len, "list": list, "max": max, "min": min,
    "pow": pow, "range": limited_range, "reversed": reversed, "round": round,
    "set": set, "sorted": sorted, "sum": sum, "tuple": tuple, "zip": zip,
    "print": limited_print,
}
for name in (
    "acos", "asin", "atan", "atan2", "ceil", "comb", "cos", "degrees",
    "dist", "e", "exp", "factorial", "floor", "fsum", "gcd", "hypot",
    "isclose", "lcm", "log", "log10", "log2", "perm", "pi", "prod",
    "radians", "sin", "sqrt", "tan", "tau",
):
    safe[name] = getattr(__import__("math"), name)
for name in ("mean", "median", "mode", "pstdev", "pvariance", "stdev", "variance"):
    safe[name] = getattr(__import__("statistics"), name)
source = sys.stdin.read()
exec(compile(source, "<generated-computation>", "exec"), safe, safe)
"""


def _validate_code(source: str) -> None:
    if not source.strip():
        raise ValueError("The computation model returned empty code.")
    if len(source) > _MAX_CODE_LENGTH:
        raise ValueError(
            f"Generated code exceeds the {_MAX_CODE_LENGTH:,}-character limit "
            f"({len(source):,} characters)."
        )
    try:
        tree = ast.parse(source, mode="exec")
    except SyntaxError as error:
        raise ValueError(f"Generated code has invalid Python syntax: {error}") from error

    nodes = list(ast.walk(tree))
    if len(nodes) > _MAX_AST_NODES:
        raise ValueError("Generated code is too complex to run.")
    if any(type(node) not in _ALLOWED_NODES for node in nodes):
        raise ValueError("Generated code contains a disallowed Python construct.")

    function_names: Set[str] = {
        node.name for node in nodes if isinstance(node, ast.FunctionDef)
    }
    for node in nodes:
        if isinstance(node, ast.FunctionDef):
            if (
                node.decorator_list
                or node.args.defaults
                or node.args.kw_defaults
                or node.args.vararg
                or node.args.kwarg
                or node.args.kwonlyargs
                or node.returns is not None
            ):
                raise ValueError("Generated functions must use simple positional arguments.")
        elif isinstance(node, ast.Name) and node.id.startswith("__"):
            raise ValueError("Names beginning with double underscores are not allowed.")
        elif isinstance(node, ast.Constant) and type(node.value) not in (
            int, float, str, bool, type(None)
        ):
            raise ValueError("Generated code contains an unsupported literal.")
        elif isinstance(node, ast.Call):
            if (
                not isinstance(node.func, ast.Name)
                or node.keywords
                or node.func.id not in _ALLOWED_CALLS | function_names
            ):
                raise ValueError("Generated code may only call approved functions.")


def _validate_math_result(question: str, code: str, output: str) -> str:
    if not _MATH_REQUEST.search(question):
        return ""
    tree = ast.parse(code, mode="exec")
    contains_operation = any(
        isinstance(node, ast.BinOp)
        or (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id != "print"
        )
        for node in ast.walk(tree)
    )
    if not contains_operation:
        return "The code did not perform a calculation."
    try:
        Decimal(output)
    except InvalidOperation:
        return "The code did not print a numeric result."
    return ""


def _execute_code(code: str) -> str:
    try:
        result = subprocess.run(
            [sys.executable, "-I", "-S", "-c", _WORKER],
            input=code,
            text=True,
            capture_output=True,
            timeout=5,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise ValueError("The computation exceeded the 5-second time limit.") from error
    if result.returncode:
        detail = result.stderr.strip().splitlines()
        message = detail[-1] if detail else "unknown execution error"
        raise ValueError(f"The generated computation failed: {message}")
    output = result.stdout.strip()
    if not output:
        raise ValueError("The generated computation returned no answer.")
    return output


def run_computation(client, model: str, question: str) -> str:
    system_prompt = (
        "Write a short Python program to solve the user's computation request. "
        "Return only Python code, with no Markdown fences or explanation. Do not "
        "use imports, attributes, file or network access, or any operations other "
        "than local computation. Use only arithmetic, variables, simple functions, "
        "conditionals, loops, lists, and the provided built-ins/math/statistics "
        "functions. Print only the computed final answer, never a placeholder or "
        "a hardcoded answer. For simple arithmetic, use one print(...) statement. "
        "For example, for 'What is 2+3?' write print(2 + 3); for '5 squared plus "
        "2 cubed' write print(5**2 + 2**3). Interpret square as power 2 and cube "
        "as power 3 in arithmetic. The program runs with a small time, code-size, "
        "loop, and output limit."
    )
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question},
    ]

    for attempt in range(2):
        response = client.chat.completions.create(model=model, messages=messages)
        code = response.choices[0].message.content
        if code is None:
            raise ValueError("The computation model returned no code.")
        code = re.sub(
            r"^\s*```(?:python)?\s*|\s*```\s*$",
            "",
            code.strip(),
            flags=re.IGNORECASE,
        )
        if code.strip():
            print("🧾 Generated code:")
            print(code[:_MAX_CODE_LENGTH])
            if len(code) > _MAX_CODE_LENGTH:
                print("... (truncated for display)")
        _validate_code(code)
        output = _execute_code(code)
        feedback = _validate_math_result(question, code, output)
        if not feedback:
            return output
        if attempt == 0:
            print("Generated code did not compute the requested result; retrying.")
            messages.extend(
                [
                    {"role": "assistant", "content": code},
                    {
                        "role": "user",
                        "content": (
                            f"That code was rejected: {feedback} Rewrite it to "
                            "compute the user's requested result and print that "
                            "result. Return code only."
                        ),
                    },
                ]
            )
        else:
            raise ValueError(f"Generated code is not a valid answer: {feedback}")

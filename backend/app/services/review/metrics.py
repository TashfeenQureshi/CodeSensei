import ast

from app.schemas.metrics import CodeMetrics

_BRANCH_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.IfExp,
    ast.comprehension,
)


def compute_metrics(code: str) -> CodeMetrics:
    lines = code.splitlines()
    total = len(lines)
    blank = sum(1 for line in lines if not line.strip())
    comments = sum(1 for line in lines if line.strip().startswith("#"))
    base = dict(
        total_lines=total,
        blank_lines=blank,
        comment_lines=comments,
        code_lines=total - blank - comments,
    )

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return CodeMetrics(
            **base,
            function_count=0,
            class_count=0,
            max_function_length=0,
            complexity=0,
            syntax_error=f"{exc.msg} (line {exc.lineno})",
        )

    functions = [
        n for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    lengths = [f.end_lineno - f.lineno + 1 for f in functions]

    complexity = 1
    for node in ast.walk(tree):
        if isinstance(node, _BRANCH_NODES):
            complexity += 1
        elif isinstance(node, ast.BoolOp):
            complexity += len(node.values) - 1

    return CodeMetrics(
        **base,
        function_count=len(functions),
        class_count=len(classes),
        max_function_length=max(lengths) if lengths else 0,
        complexity=complexity,
    )

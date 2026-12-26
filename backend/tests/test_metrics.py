from app.services.review.metrics import compute_metrics

SAMPLE = (
    "# comment\n"
    "import os\n"
    "\n"
    "\n"
    "class A:\n"
    "    def m(self):\n"
    "        if True:\n"
    "            return 1\n"
    "        return 2\n"
    "\n"
    "\n"
    "def f(x):\n"
    "    return x\n"
)


def test_line_counts():
    m = compute_metrics(SAMPLE)
    assert m.total_lines == 13
    assert m.blank_lines == 4
    assert m.comment_lines == 1
    assert m.code_lines == 8


def test_function_and_class_counts():
    m = compute_metrics(SAMPLE)
    assert m.function_count == 2
    assert m.class_count == 1


def test_complexity_if():
    assert compute_metrics(SAMPLE).complexity == 2


def test_complexity_boolop():
    assert compute_metrics("x = a and b and c\n").complexity == 3


def test_complexity_loop():
    assert compute_metrics("for i in range(3):\n    pass\n").complexity == 2


def test_max_function_length():
    assert compute_metrics(SAMPLE).max_function_length == 4


def test_async_function_counted():
    assert compute_metrics("async def g():\n    pass\n").function_count == 1


def test_syntax_error_reported():
    m = compute_metrics("def broken(:\n")
    assert m.syntax_error is not None
    assert "line 1" in m.syntax_error
    assert m.total_lines == 1
    assert m.function_count == 0


def test_empty_code():
    m = compute_metrics("")
    assert m.total_lines == 0
    assert m.complexity == 1
    assert m.syntax_error is None


def test_valid_code_has_no_syntax_error():
    assert compute_metrics(SAMPLE).syntax_error is None

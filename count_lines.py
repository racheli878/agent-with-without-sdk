# count_lines.py
# סופר שורות קוד בלבד (בלי הערות, docstrings ושורות ריקות). הרצה: python count_lines.py agent_raw.py agent_adk.py
import ast, sys, tokenize, io
def count(path):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src); doc = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            doc.update(range(n.body[0].lineno, n.body[0].end_lineno + 1))
    code = set()
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        if t.type not in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
            code.update(range(t.start[0], t.end[0] + 1))
    return len(code - doc)
for f in sys.argv[1:]: print(f, count(f), len(open(f, encoding="utf-8").read().splitlines()))

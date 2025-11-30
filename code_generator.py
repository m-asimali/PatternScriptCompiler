# ==========================================
#  CODE GENERATION (TARGET: PYTHON)
# ==========================================

class PythonCodeGenerator:
    """Generates Python code from the AST."""
    
    def __init__(self):
        self.indent_level = 0
        self.output = []

    def indent(self):
        """Return indentation string for current level."""
        return "    " * self.indent_level

    def emit(self, line):
        """Emit a line of code with proper indentation."""
        self.output.append(self.indent() + line)

    def generate(self, node):
        """Generate code for a node."""
        method_name = f'visit_{node[0]}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"No code generation logic for {node[0]}")

    def visit_PROGRAM(self, node):
        self.emit("import sys")
        self.emit("print('--- PROGRAM START ---')")
        for stmt in node[1]:
            self.generate(stmt)
        return "\n".join(self.output)

    def visit_VAR_DECL(self, node):
        val = self.visit_expr(node[2])
        self.emit(f"{node[1]} = {val}")

    def visit_FOR(self, node):
        var = node[1]
        start = self.visit_expr(node[2])
        end = self.visit_expr(node[3])
        # Python range is exclusive, PatternScript 'to' is inclusive
        self.emit(f"for {var} in range({start}, {end} + 1):")
        self.indent_level += 1
        for stmt in node[4]:
            self.generate(stmt)
        self.indent_level -= 1

    def visit_CMD_LINE(self, node):
        """Print: 1 2 3 ... val"""
        val = self.visit_expr(node[1])
        self.emit(f"print(' '.join(str(x) for x in range(1, {val} + 1)))")

    def visit_CMD_GRID(self, node):
        """Print a grid of rows x columns with the given character."""
        rows = self.visit_expr(node[1])
        cols = self.visit_expr(node[2])
        char = node[3]  # e.g., '"#"'
        self.emit(f"for _ in range({rows}):")
        self.indent_level += 1
        self.emit(f"print({char} * {cols})")
        self.indent_level -= 1

    def visit_IF(self, node):
        cond = self.visit_expr(node[1])
        self.emit(f"if {cond}:")
        self.indent_level += 1
        for stmt in node[2]:
            self.generate(stmt)
        self.indent_level -= 1
        if node[3]:
            self.emit("else:")
            self.indent_level += 1
            for stmt in node[3]:
                self.generate(stmt)
            self.indent_level -= 1

    def visit_expr(self, node):
        """Generate code for an expression."""
        if node[0] == 'INT':
            return str(node[1])
        if node[0] == 'ID':
            return node[1]
        if node[0] == 'STRING':
            return node[1]
        if node[0] == 'BIN_OP':
            op = node[1]
            if op == '/':
                op = '//'  # Integer division
            l = self.visit_expr(node[2])
            r = self.visit_expr(node[3])
            return f"({l} {op} {r})"
        return ""

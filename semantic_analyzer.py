# ==========================================
#  SEMANTIC ANALYSIS
# ==========================================

class SemanticError(Exception):
    """Exception raised for semantic errors during analysis."""
    pass

class SymbolTable:
    """Symbol table for tracking variable declarations and scopes."""
    def __init__(self):
        self.scopes = [{}]  # Stack of scopes (dictionaries)

    def enter_scope(self):
        """Enter a new scope."""
        self.scopes.append({})

    def exit_scope(self):
        """Exit the current scope."""
        self.scopes.pop()

    def declare(self, name, type_):
        """Declare a variable in the current scope."""
        if name in self.scopes[-1]:
            raise SemanticError(f"Variable '{name}' already declared in this scope.")
        self.scopes[-1][name] = type_

    def lookup(self, name):
        """Look up a variable in all active scopes."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

class SemanticAnalyzer:
    """Performs semantic analysis on the AST."""
    def __init__(self):
        self.symbol_table = SymbolTable()

    def analyze(self, node):
        """Analyze a node in the AST."""
        method_name = f'visit_{node[0]}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        raise Exception(f"No visit_{node[0]} method in SemanticAnalyzer")

    def visit_PROGRAM(self, node):
        for stmt in node[1]:
            self.analyze(stmt)

    def visit_VAR_DECL(self, node):
        _, name, expr = node
        self.analyze(expr)
        self.symbol_table.declare(name, 'INT')

    def visit_FOR(self, node):
        _, iterator, start, end, body = node
        self.analyze(start)
        self.analyze(end)
        self.symbol_table.enter_scope()
        self.symbol_table.declare(iterator, 'INT')
        for stmt in body:
            self.analyze(stmt)
        self.symbol_table.exit_scope()

    def visit_IF(self, node):
        _, cond, body, else_body = node
        self.analyze(cond)
        self.symbol_table.enter_scope()
        for stmt in body:
            self.analyze(stmt)
        self.symbol_table.exit_scope()
        if else_body:
            self.symbol_table.enter_scope()
            for stmt in else_body:
                self.analyze(stmt)
            self.symbol_table.exit_scope()

    def visit_CMD_LINE(self, node):
        self.analyze(node[1])

    def visit_CMD_GRID(self, node):
        self.analyze(node[1])  # rows
        self.analyze(node[2])  # columns

    def visit_BIN_OP(self, node):
        self.analyze(node[2])
        self.analyze(node[3])

    def visit_ID(self, node):
        name = node[1]
        if self.symbol_table.lookup(name) is None:
            raise SemanticError(f"Error: Variable '{name}' used before declaration.")

    def visit_INT(self, node):
        pass
    
    def visit_STRING(self, node):
        pass

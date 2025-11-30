# ==========================================
#  OPTIMIZATION (Constant Folding)
# ==========================================

class Optimizer:
    """Performs optimization on the AST, primarily constant folding."""
    
    def optimize(self, node):
        """Optimize a node in the AST."""
        method_name = f'visit_{node[0]}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        if isinstance(node, list):
            return [self.optimize(child) for child in node]
        return node

    def visit_PROGRAM(self, node):
        return ('PROGRAM', [self.optimize(stmt) for stmt in node[1]])

    def visit_VAR_DECL(self, node):
        return ('VAR_DECL', node[1], self.optimize(node[2]))

    def visit_FOR(self, node):
        return ('FOR', node[1], self.optimize(node[2]), self.optimize(node[3]), 
                [self.optimize(s) for s in node[4]])

    def visit_CMD_LINE(self, node):
        return ('CMD_LINE', self.optimize(node[1]))

    def visit_CMD_GRID(self, node):
        return ('CMD_GRID', self.optimize(node[1]), self.optimize(node[2]), node[3])

    def visit_IF(self, node):
        _, cond, body, else_body = node
        opt_else = [self.optimize(s) for s in else_body] if else_body else None
        return ('IF', self.optimize(cond), [self.optimize(s) for s in body], opt_else)

    def visit_BIN_OP(self, node):
        """Perform constant folding on binary operations."""
        op, left, right = node[1], self.optimize(node[2]), self.optimize(node[3])
        
        # Constant folding: if both operands are integers, compute result
        if left[0] == 'INT' and right[0] == 'INT':
            val1, val2 = left[1], right[1]
            if op == '+': 
                result = val1 + val2
            elif op == '-': 
                result = val1 - val2
            elif op == '*': 
                result = val1 * val2
            elif op == '/': 
                result = val1 // val2
            else: 
                return ('BIN_OP', op, left, right)
            return ('INT', result)
        
        return ('BIN_OP', op, left, right)

    def visit_ID(self, node):
        return node
    
    def visit_INT(self, node):
        return node
    
    def visit_STRING(self, node):
        return node

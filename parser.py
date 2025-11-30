# ==========================================
#  SYNTAX ANALYSIS (PARSER)
# ==========================================

class Parser:
    """
    Recursive descent parser for the PatternScript language.
    Converts tokens into an Abstract Syntax Tree (AST).
    """
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def parse_stmt_list(self):
        """Parse a list of statements until 'end' or 'else' is encountered."""
        stmts = []
        while self.pos < len(self.tokens) and self.tokens[self.pos][1] not in ('end', 'else'):
            stmts.append(self.parse_stmt())
        return stmts

    def parse_stmt(self):
        """Parse a single statement."""
        token_type, token_val = self.tokens[self.pos]
        
        # Rule: VarDecl -> "let" ID "=" Expr
        if token_val == 'let':
            self.consume('let')
            var_name = self.consume('ID')
            self.consume('=')
            expr = self.parse_expr()
            return ('VAR_DECL', var_name, expr)
        
        # Rule: ForStmt -> "for" ID "=" Expr "to" Expr ":" StmtList "end"
        elif token_val == 'for':
            self.consume('for')
            iter_var = self.consume('ID')
            self.consume('=')
            start_expr = self.parse_expr()
            self.consume('to')
            end_expr = self.parse_expr()
            self.consume(':')
            body = self.parse_stmt_list()
            self.consume('end')
            return ('FOR', iter_var, start_expr, end_expr, body)

        # Rule: IfStmt -> "if" Expr ":" StmtList ["else" ":" StmtList] "end"
        elif token_val == 'if':
            self.consume('if')
            cond = self.parse_expr()
            self.consume(':')
            body = self.parse_stmt_list()
            else_body = None
            if self.pos < len(self.tokens) and self.tokens[self.pos][1] == 'else':
                self.consume('else')
                self.consume(':')
                else_body = self.parse_stmt_list()
            self.consume('end')
            return ('IF', cond, body, else_body)

        # Rule: LineStmt -> "line" Expr
        elif token_val == 'line':
            self.consume('line')
            expr = self.parse_expr()
            return ('CMD_LINE', expr)

        # Rule: GridStmt -> "grid" Expr "," Expr "," STRING (rows, columns)
        elif token_val == 'grid':
            self.consume('grid')
            rows = self.parse_expr()
            self.consume(',')
            cols = self.parse_expr()
            self.consume(',')
            char = self.consume('STRING')
            return ('CMD_GRID', rows, cols, char)

        else:
            raise SyntaxError(f"Unexpected token: {token_val} at position {self.pos}")

    def parse_expr(self):
        """Parse comparison: Arith (('<'|'>'|'==') Arith)?"""
        left = self.parse_arith()
        if self.pos < len(self.tokens) and self.tokens[self.pos][1] in ('<', '>', '=='):
            op = self.consume('OP')
            right = self.parse_arith()
            return ('BIN_OP', op, left, right)
        return left
    
    def parse_arith(self):
        """Parse arithmetic: Term (('+'|'-') Term)*"""
        left = self.parse_term()
        while self.pos < len(self.tokens) and self.tokens[self.pos][1] in ('+', '-'):
            op = self.consume('OP')
            right = self.parse_term()
            left = ('BIN_OP', op, left, right)
        return left

    def parse_term(self):
        """Parse term: Factor (('*'|'/') Factor)*"""
        left = self.parse_factor()
        while self.pos < len(self.tokens) and self.tokens[self.pos][1] in ('*', '/'):
            op = self.consume('OP')
            right = self.parse_factor()
            left = ('BIN_OP', op, left, right)
        return left

    def parse_factor(self):
        """Parse factor: INT | ID | '(' Expr ')'"""
        token_type, token_val = self.tokens[self.pos]
        if token_type == 'INT':
            self.pos += 1
            return ('INT', int(token_val))
        elif token_type == 'ID':
            self.pos += 1
            return ('ID', token_val)
        elif token_val == '(':
            self.consume('(')
            expr = self.parse_expr()
            self.consume(')')
            return expr
        else:
            raise SyntaxError(f"Expected factor, got {token_val}")
        
    def consume(self, expected_val_or_type):
        """Consume a token if it matches the expected value or type."""
        if self.pos >= len(self.tokens):
             raise SyntaxError(f"Unexpected end of input, expected {expected_val_or_type}")
        current_type, current_val = self.tokens[self.pos]
        if current_val == expected_val_or_type or current_type == expected_val_or_type:
            self.pos += 1
            return current_val
        raise SyntaxError(f"Expected {expected_val_or_type}, got {current_val}")

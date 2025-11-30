# ==========================================
#  INTERMEDIATE CODE GENERATION (IR)
# ==========================================

class IRGenerator:
    """Generates three-address code from the AST."""
    
    def __init__(self):
        self.temp_counter = 0
        self.label_counter = 0
        self.code = [] 

    def new_temp(self):
        """Generate a new temporary variable name."""
        self.temp_counter += 1
        return f"t{self.temp_counter}"

    def new_label(self):
        """Generate a new label for jumps."""
        self.label_counter += 1
        return f"L{self.label_counter}"

    def emit(self, op, arg1='', arg2='', result=''):
        """Emit a three-address code instruction."""
        self.code.append(f"{result} = {arg1} {op} {arg2}" if result else f"{op} {arg1} {arg2}")

    def emit_label(self, label):
        """Emit a label."""
        self.code.append(f"{label}:")

    def generate(self, node):
        """Generate IR code for a node."""
        method_name = f'visit_{node[0]}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        pass

    def visit_PROGRAM(self, node):
        for stmt in node[1]:
            self.generate(stmt)
        return self.code

    def visit_VAR_DECL(self, node):
        expr_temp = self.generate(node[2])
        self.emit('', arg1=expr_temp, result=node[1]) 

    def visit_INT(self, node):
        return str(node[1])
    
    def visit_ID(self, node):
        return node[1]

    def visit_BIN_OP(self, node):
        t1 = self.generate(node[2])
        t2 = self.generate(node[3])
        result_temp = self.new_temp()
        self.emit(node[1], t1, t2, result_temp)
        return result_temp

    def visit_CMD_LINE(self, node):
        val = self.generate(node[1])
        self.emit('PARAM', val)
        self.emit('CALL', 'line', '', '')
        
    def visit_CMD_GRID(self, node):
        rows = self.generate(node[1])
        cols = self.generate(node[2])
        self.emit('PARAM', rows)
        self.emit('PARAM', cols)
        self.emit('PARAM', node[3])  # char
        self.emit('CALL', 'grid')

    def visit_FOR(self, node):
        iterator = node[1]
        start_val = self.generate(node[2])
        self.emit('', start_val, '', iterator)
        
        L_start = self.new_label()
        L_end = self.new_label()
        self.emit_label(L_start)
        
        end_val = self.generate(node[3])
        cond_temp = self.new_temp()
        self.emit('<=', iterator, end_val, cond_temp)
        self.emit('IF_FALSE', cond_temp, 'GOTO', L_end)
        
        for stmt in node[4]:
            self.generate(stmt)
            
        t_inc = self.new_temp()
        self.emit('+', iterator, '1', t_inc)
        self.emit('', t_inc, '', iterator)
        self.emit('GOTO', L_start)
        self.emit_label(L_end)
        
    def visit_IF(self, node):
        cond_val = self.generate(node[1])
        
        L_else = self.new_label()
        L_end = self.new_label()
        
        self.emit('IF_FALSE', cond_val, 'GOTO', L_else)
        
        for stmt in node[2]:
            self.generate(stmt)
        self.emit('GOTO', L_end)
        
        self.emit_label(L_else)
        if node[3]:
            for stmt in node[3]:
                self.generate(stmt)
        self.emit_label(L_end)

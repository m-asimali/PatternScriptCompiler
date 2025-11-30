# ==========================================
#  PATTERN SCRIPT COMPILER - MAIN MODULE
# ==========================================

from lexer import tokenize
from parser import Parser
from semantic_analyzer import SemanticAnalyzer, SemanticError
from optimizer import Optimizer
from ir_generator import IRGenerator
from code_generator import PythonCodeGenerator


class PatternScriptCompiler:
    """
    Main compiler class that orchestrates all compilation phases.
    Compiles PatternScript source code to Python and executes it.
    """
    
    def compile_and_run(self, source_code):
        print(f"\n{'='*20} COMPILING {'='*20}")
        print("Source Code:")
        print(source_code.strip())
        print("-" * 50)

        # 1. Lexical Analysis
        try:
            tokens = tokenize(source_code)
            print("1. Lexical Analysis [OK]")
        except Exception as e:
            print(f"   [!] Lexer Error: {e}")
            return

        # 2. Syntax Analysis
        try:
            parser = Parser(tokens)
            ast_list = parser.parse_stmt_list()
            ast = ('PROGRAM', ast_list)
            print("2. Syntax Analysis [OK]")
        except Exception as e:
            print(f"   [!] Parser Error: {e}")
            return

        # 3. Semantic Analysis
        try:
            analyzer = SemanticAnalyzer()
            analyzer.analyze(ast)
            print("3. Semantic Analysis [OK]")
        except SemanticError as e:
            print(f"   [!] Semantic Error: {e}")
            return

        # 4. Optimization
        optimizer = Optimizer()
        optimized_ast = optimizer.optimize(ast)
        print("4. Optimization (Constant Folding) [OK]")

        # 5. IR Generation
        ir_gen = IRGenerator()
        ir_code = ir_gen.generate(optimized_ast)
        print("5. IR Generation [OK]")
        print("   --- 3-Address Code Preview ---")
        for i, line in enumerate(ir_code[:5]):
            print(f"   {i}: {line}")
        if len(ir_code) > 5:
            print("   ...")

        # 6. Code Generation
        codegen = PythonCodeGenerator()
        target_code = codegen.generate(optimized_ast)
        print("6. Code Generation (Python) [OK]")
        print("-" * 50)
        
        print(f"\n{'='*20} EXECUTING {'='*20}")
        try:
            exec(target_code)
        except Exception as e:
            print(f"Runtime Error: {e}")
        print("=" * 51)


if __name__ == "__main__":
    # Sample Program written in "PatternScript"
    source = """
    let max = 5 + 3
    let size = 4
    
    for i = 1 to max:
        line i
    end

    grid 3, size, "#"
    
    if max > 5:
        grid 2, 8, "@"
    end
    """
    
    compiler = PatternScriptCompiler()
    compiler.compile_and_run(source)
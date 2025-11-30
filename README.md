# PatternScript Compiler

A complete compiler implementation for **PatternScript**, a domain-specific language (DSL) designed for generating text-based patterns and grids. This project demonstrates all major phases of compilation including lexical analysis, parsing, semantic analysis, optimization, intermediate code generation, and final code generation.

## Table of Contents
- [Overview](#overview)
- [Language Features](#language-features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Installation & Usage](#installation--usage)
- [Compilation Phases](#compilation-phases)
- [Code Examples](#code-examples)
- [Implementation Details](#implementation-details)

---

## Overview

PatternScript is a simple, educational programming language that compiles to Python code. It supports:
- Variable declarations
- For loops
- Conditional statements (if/else)
- Pattern generation commands (line, grid)
- Arithmetic and comparison operators

The compiler implements a complete pipeline from source code to executable Python, showcasing fundamental compiler construction principles.

---

## Language Features

### 1. **Variable Declaration**
```
let x = 10
let y = 5 + 3
```

### 2. **For Loops**
```
for i = 1 to 10:
    line i
end
```

### 3. **Conditional Statements**
```
if x > 5:
    grid 3, 4, "#"
else:
    line 2
end
```

### 4. **Pattern Commands**

**Line Command:** Prints numbers from 1 to n
```
line 5
// Output: 1 2 3 4 5
```

**Grid Command:** Creates a grid of characters
```
grid 3, 4, "#"
// Output:
// ####
// ####
// ####
```
Syntax: `grid rows, columns, character`

### 5. **Operators**

**Arithmetic:** `+`, `-`, `*`, `/`
```
let result = 10 + 5 * 2
```

**Comparison:** `<`, `>`, `==`
```
if x > 10:
    ...
end
```

---

## Architecture

The compiler follows a classic multi-phase architecture:

```
Source Code
    ↓
[1. Lexical Analysis] → Tokens
    ↓
[2. Syntax Analysis] → Abstract Syntax Tree (AST)
    ↓
[3. Semantic Analysis] → Validated AST
    ↓
[4. Optimization] → Optimized AST
    ↓
[5. IR Generation] → 3-Address Code
    ↓
[6. Code Generation] → Python Code
    ↓
[Execution] → Output
```

---

## Project Structure

```
CC/Project/
├── compiler.py              # Main compiler orchestrator
├── lexer.py                 # Lexical analyzer (tokenization)
├── parser.py                # Syntax analyzer (parsing)
├── semantic_analyzer.py     # Semantic checker
├── optimizer.py             # Code optimizer (constant folding)
├── ir_generator.py          # Intermediate representation generator
├── code_generator.py        # Python code generator
└── README.md                # This file
```

### File Descriptions

| File | Purpose |
|------|---------|
| `compiler.py` | Entry point; orchestrates all compilation phases |
| `lexer.py` | Converts source code into tokens |
| `parser.py` | Builds Abstract Syntax Tree from tokens |
| `semantic_analyzer.py` | Validates variable declarations and scoping |
| `optimizer.py` | Performs constant folding optimization |
| `ir_generator.py` | Generates 3-address intermediate code |
| `code_generator.py` | Translates AST to executable Python code |

---

## Installation & Usage

### Prerequisites
- Python 3.7 or higher
- No external dependencies required (uses only standard library)

### Running the Compiler

1. **Clone or download the project files**

2. **Run the default example:**
```bash
python compiler.py
```

3. **Compile your own PatternScript code:**

Edit the `source` variable in `compiler.py`:
```python
if __name__ == "__main__":
    source = """
    let n = 10
    for i = 1 to n:
        line i
    end
    """
    
    compiler = PatternScriptCompiler()
    compiler.compile_and_run(source)
```

4. **Use as a library:**
```python
from compiler import PatternScriptCompiler

code = """
let size = 5
grid 3, size, "*"
"""

compiler = PatternScriptCompiler()
compiler.compile_and_run(code)
```

---

## Compilation Phases

### Phase 1: Lexical Analysis (`lexer.py`)

**Purpose:** Convert source code into tokens

**Token Types:**
- `KEYWORD`: `let`, `for`, `to`, `repeat`, `line`, `if`, `else`, `grid`, `end`
- `INT`: Integer literals (e.g., `10`, `42`)
- `STRING`: String literals (e.g., `"#"`, `"*"`)
- `ID`: Identifiers (variable names)
- `OP`: Operators (`=`, `+`, `-`, `*`, `/`, `<`, `>`, `==`)
- `SEPARATOR`: `:`, `,`

**Example:**
```
Input:  let x = 10
Output: [('KEYWORD', 'let'), ('ID', 'x'), ('OP', '='), ('INT', '10')]
```

### Phase 2: Syntax Analysis (`parser.py`)

**Purpose:** Build Abstract Syntax Tree (AST)

**Grammar Rules:**
```
Program   → StmtList
StmtList  → Stmt StmtList | ε
Stmt      → VarDecl | ForStmt | IfStmt | LineStmt | GridStmt
VarDecl   → "let" ID "=" Expr
ForStmt   → "for" ID "=" Expr "to" Expr ":" StmtList "end"
IfStmt    → "if" Expr ":" StmtList ["else" ":" StmtList] "end"
LineStmt  → "line" Expr
GridStmt  → "grid" Expr "," Expr "," STRING
Expr      → Arith (CompOp Arith)?
Arith     → Term (("+"|"-") Term)*
Term      → Factor (("*"|"/") Factor)*
Factor    → INT | ID | "(" Expr ")"
```

**Example AST:**
```
Input:  let x = 5
Output: ('VAR_DECL', 'x', ('INT', 5))
```

### Phase 3: Semantic Analysis (`semantic_analyzer.py`)

**Purpose:** Validate the program semantics

**Checks:**
- Variable declaration before use
- No redeclaration in the same scope
- Scope management (local variables in loops)

**Symbol Table:**
- Stack-based scope management
- Each scope is a dictionary mapping variable names to types

**Example Error:**
```
Code:  let x = y
Error: Variable 'y' used before declaration
```

### Phase 4: Optimization (`optimizer.py`)

**Purpose:** Improve code efficiency

**Optimization Technique: Constant Folding**
- Evaluates constant expressions at compile time
- Reduces runtime computation

**Example:**
```
Before: let x = 5 + 3
After:  let x = 8

Before: ('VAR_DECL', 'x', ('BIN_OP', '+', ('INT', 5), ('INT', 3)))
After:  ('VAR_DECL', 'x', ('INT', 8))
```

### Phase 5: Intermediate Code Generation (`ir_generator.py`)

**Purpose:** Generate 3-address code

**3-Address Code Format:**
- Each instruction has at most 3 operands
- Temporary variables store intermediate results
- Labels for control flow

**Example:**
```
Source:     let x = 5 + 3
IR Code:    t1 = 5 + 3
            x = t1

Source:     for i = 1 to 5: ... end
IR Code:    i = 1
            L1:
            t1 = i <= 5
            IF_FALSE t1 GOTO L2
            ...
            t2 = i + 1
            i = t2
            GOTO L1
            L2:
```

### Phase 6: Code Generation (`code_generator.py`)

**Purpose:** Translate AST to executable Python code

**Translation Rules:**
- `VAR_DECL` → Python variable assignment
- `FOR` → Python for loop with range
- `IF` → Python if/else statement
- `line` → Print statement with range
- `grid` → Nested loop for pattern printing

**Example:**
```
PatternScript:     grid 3, 4, "#"
Generated Python:  for _ in range(3):
                       print("#" * 4)
```

---

## Code Examples

### Example 1: Simple Pattern
```
let size = 5
line size
```
**Output:**
```
1 2 3 4 5
```

### Example 2: Grid Pattern
```
grid 4, 6, "*"
```
**Output:**
```
******
******
******
******
```

### Example 3: Loop with Pattern
```
let max = 8
for i = 1 to max:
    line i
end
```
**Output:**
```
1
1 2
1 2 3
1 2 3 4
1 2 3 4 5
1 2 3 4 5 6
1 2 3 4 5 6 7
1 2 3 4 5 6 7 8
```

### Example 4: Conditional Pattern
```
let n = 10

if n > 5:
    grid 3, 5, "#"
else:
    line 3
end
```
**Output:**
```
#####
#####
#####
```

### Example 5: Complex Program
```
let base = 3
let rows = 2 + 1
let cols = base * 2

for i = 1 to rows:
    line i
end

if cols > 5:
    grid rows, cols, "@"
end
```
**Output:**
```
1
1 2
1 2 3
@@@@@@
@@@@@@
@@@@@@
```

---

## Implementation Details

### Data Structures

**AST Node Format:**
- Tuples representing tree nodes
- First element is node type
- Remaining elements are children/data

```python
('VAR_DECL', 'x', ('INT', 10))
('BIN_OP', '+', ('INT', 5), ('INT', 3))
('FOR', 'i', ('INT', 1), ('INT', 5), [body_stmts])
('IF', condition, then_body, else_body)
```

### Symbol Table

```python
class SymbolTable:
    def __init__(self):
        self.scopes = [{}]  # Stack of dictionaries
    
    def declare(name, type):
        # Add variable to current scope
    
    def lookup(name):
        # Search all scopes (inner to outer)
```

### Visitor Pattern

All phases use the visitor pattern for AST traversal:

```python
class Analyzer:
    def analyze(self, node):
        method_name = f'visit_{node[0]}'
        visitor = getattr(self, method_name)
        return visitor(node)
    
    def visit_VAR_DECL(self, node):
        # Handle variable declaration
```

---

## Error Handling

The compiler provides detailed error messages for:

1. **Lexical Errors:**
   ```
   [!] Lexer Error: Illegal character at position 15
   ```

2. **Syntax Errors:**
   ```
   [!] Parser Error: Expected ':', got 'end'
   ```

3. **Semantic Errors:**
   ```
   [!] Semantic Error: Variable 'x' used before declaration
   ```

4. **Runtime Errors:**
   ```
   Runtime Error: division by zero
   ```

---

## Extending the Compiler

### Adding a New Statement Type

1. **Update Lexer:** Add keyword to token types
2. **Update Parser:** Add grammar rule and parsing method
3. **Update Semantic Analyzer:** Add validation logic
4. **Update Optimizer:** Add optimization rules (if applicable)
5. **Update IR Generator:** Add IR generation logic
6. **Update Code Generator:** Add Python code generation

### Example: Adding a `repeat` Statement

**Syntax:** `repeat n: statements end`

```python
# In parser.py
elif token_val == 'repeat':
    self.consume('repeat')
    count = self.parse_expr()
    self.consume(':')
    body = self.parse_stmt_list()
    self.consume('end')
    return ('REPEAT', count, body)

# In code_generator.py
def visit_REPEAT(self, node):
    count = self.visit_expr(node[1])
    self.emit(f"for _ in range({count}):")
    self.indent_level += 1
    for stmt in node[2]:
        self.generate(stmt)
    self.indent_level -= 1
```

---

## Testing

Run the compiler with various inputs to test:

```python
# Test constant folding
source = "let x = 10 + 20"

# Test semantic error
source = "let x = y"  # Should error: y not declared

# Test nested scopes
source = """
let x = 5
for i = 1 to 3:
    let y = i
end
"""

# Test all features
source = """
let size = 4 + 2
for i = 1 to size:
    line i
end
if size > 5:
    grid 3, size, "*"
end
```

---

## Learning Objectives

This compiler demonstrates:

**Lexical Analysis** - Regular expressions and tokenization  
**Lexical Analysis** - Regular expressions and tokenization  
**Syntax Analysis** - Recursive descent parsing, grammar design  
**Semantic Analysis** - Symbol tables, scope management  
**Optimization** - Constant folding, AST transformation  
**IR Generation** - 3-address code, temporaries, labels  
**Code Generation** - Target language translation  
**Visitor Pattern** - Clean AST traversal  
**Modular Design** - Separation of concerns  

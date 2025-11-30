import re

# ==========================================
#  LEXICAL ANALYSIS (TOKENIZER)
# ==========================================

# Token Types Definitions
TOKEN_TYPES = [
    ('KEYWORD', r'\b(let|for|to|repeat|line|if|else|grid|end)\b'),
    ('INT', r'\d+'),
    ('STRING', r'"[^"]*"'),
    ('ID', r'[a-zA-Z_]\w*'),
    ('OP', r'[=+\-*/<>]|=='),
    ('SEPARATOR', r'[:,]'),
    ('SKIP', r'[ \t\n]+'), # Skip whitespace
]

def tokenize(code):
    """
    Tokenizes the input source code into a list of tokens.
    
    Args:
        code (str): Source code to tokenize
        
    Returns:
        list: List of (token_type, token_value) tuples
        
    Raises:
        SyntaxError: If an illegal character is encountered
    """
    tokens = []
    pos = 0
    while pos < len(code):
        match = None
        for token_type, regex in TOKEN_TYPES:
            pattern = re.compile(regex)
            match = pattern.match(code, pos)
            if match:
                if token_type != 'SKIP':
                    tokens.append((token_type, match.group(0)))
                pos = match.end()
                break
        if not match:
            raise SyntaxError(f"Illegal character at position {pos}")
    return tokens

"""
scanner.py -- Stage 3: DFA simulation with maximal munch

OWNER:     Nawaf
TESTED BY: Abdulrahman (cross-test on Sat Nov 28)
DEADLINE:  Fri Nov 27

Tasks (Work_Split.pdf, Section 5):
  - Token(lexeme, name, line, col) and LexError(char, line, col)
  - A small stub DFA (for =, ==, [a-z]+ and spaces) to test before
    Yaser's build_dfa is ready
  - scan(dfa, text): maximal-munch loop. Step through the DFA, remember the
    LAST accepting (end position, token), stop when there is no transition,
    emit the last match, restart from its end. If nothing matched, raise LexError.
  - Line + column (bonus): position of the FIRST character of each lexeme,
    both starting at 1; a newline inside a match moves to the next line.
  - Output table: WS tokens are not printed; columns Lexeme / Token / Position
    like the brief ('if'  KW_IF  Line 1, col 1); end with "Lexing Completed".

Rules: Python standard library only, never import re.
Only scanner.py and lexer.py print.
"""


class Token:
    def __init__(self, lexeme, name, line, col):
        self.lexeme = lexeme
        self.name = name
        self.line = line
        self.col = col


class LexError(Exception):
    def __init__(self, char, line, col):
        super().__init__("unexpected %r at Line %d, col %d" % (char, line, col))
        self.char = char
        self.line = line
        self.col = col


def scan(dfa, text):
    """Return the list of Tokens for `text`. TODO (Nawaf)."""
    raise NotImplementedError


def print_tokens(tokens):
    """Print the Lexeme / Token / Position table. TODO (Nawaf)."""
    raise NotImplementedError

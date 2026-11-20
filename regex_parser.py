r"""
regex_parser.py -- Stage 1a: Regex parsing (regex string -> AST)

OWNER:     Abdulrahman
TESTED BY: Yaser (cross-test on Sat Nov 28)
DEADLINE:  Fri Nov 27

Tasks (Work_Split.pdf, Section 3):
  - tokenize_regex: walk the regex left to right -> list of items.
    Each item is a char set (frozenset of characters) or an operator | * + ? ( )
  - Character classes [a-z], [0-9], [A-Za-z0-9_] -> ONE char set.
    Escapes \+ \* \( \) \. \? \| \\ -> literal char; \t \n \r -> tab, LF, CR.
  - Implicit concatenation: insert an explicit concat operator.
    Example: ab(c)*d -> a.b.(c)*.d
  - parse with precedence (recursive descent):  * + ?  >  concat  >  |
        union   := concat ('|' concat)*
        concat  := postfix ('.' postfix)*
        postfix := atom ('*' | '+' | '?')*
        atom    := charset | '(' union ')'
    Output AST nodes: Sym, Concat, Union, Star, Plus, Opt
  - RegexError checks: '(' without ')', stray ')', '[' without ']', empty [],
    reversed range [z-a], trailing '\', operator with nothing before it (*a, a||b)

Rules: Python standard library only, never import re. This file does not print.
"""


class RegexError(Exception):
    """Raised for a bad regular expression."""


# ---- AST nodes (TODO: Abdulrahman) ----
class Sym:
    pass


class Concat:
    pass


class Union:
    pass


class Star:
    pass


class Plus:
    pass


class Opt:
    pass


def tokenize_regex(regex):
    """Regex string -> list of items. TODO (Abdulrahman)."""
    raise NotImplementedError


def insert_concat(items):
    """Insert explicit concat operators. TODO (Abdulrahman)."""
    raise NotImplementedError


def parse(regex):
    """Return the AST of `regex`. TODO (Abdulrahman)."""
    raise NotImplementedError

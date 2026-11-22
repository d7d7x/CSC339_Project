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


# The explicit concat operator that insert_concat puts between items.
CONCAT = "·"   # the dot  ·
OPERATORS = ("|", "*", "+", "?", "(", ")", CONCAT)


class RegexError(Exception):
    """Raised for a bad regular expression."""


# ---- AST nodes ----
# These shapes are fixed so thompson.py can use them now.

class Sym:
    """One char set, e.g. Sym(frozenset('abc'))."""

    def __init__(self, chars):
        self.chars = chars          # frozenset of characters

    def __repr__(self):
        return "Sym(%r)" % (sorted(self.chars),)


class Concat:
    """left followed by right."""

    def __init__(self, left, right):
        self.left = left
        self.right = right

    def __repr__(self):
        return "Concat(%r, %r)" % (self.left, self.right)


class Union:
    """left | right."""

    def __init__(self, left, right):
        self.left = left
        self.right = right

    def __repr__(self):
        return "Union(%r, %r)" % (self.left, self.right)


class Star:
    """child*"""

    def __init__(self, child):
        self.child = child

    def __repr__(self):
        return "Star(%r)" % (self.child,)


class Plus:
    """child+"""

    def __init__(self, child):
        self.child = child

    def __repr__(self):
        return "Plus(%r)" % (self.child,)


class Opt:
    """child?"""

    def __init__(self, child):
        self.child = child

    def __repr__(self):
        return "Opt(%r)" % (self.child,)


# ---- Stage 1a: regex string -> items ----

def tokenize_regex(regex):
    """Regex string -> list of items.

    Each item is a frozenset of characters (a char set) or one of the
    operator strings | * + ? ( ).
    Example: "a[0-9]*" -> [frozenset({'a'}), frozenset('0123456789'), '*']

    TODO (Abdulrahman): walk the string, use read_escape after a backslash
    and read_char_class for '['. Raise RegexError for a trailing backslash.
    """
    # TODO (Abdulrahman)
    return []


def read_char_class(regex, i):
    """Read a class that starts at regex[i] == '['.

    Return (charset, next_index), where next_index is the position just
    after the closing ']'. Expands ranges like a-z.
    Raise RegexError for a missing ']', an empty [] or a reversed range [z-a].

    TODO (Abdulrahman)
    """
    # TODO (Abdulrahman)
    return frozenset(), i + 1


def read_escape(c):
    """Character after a backslash -> the literal character it stands for.

    't' -> tab, 'n' -> newline, 'r' -> CR; anything else (+ * ( ) . ? | and
    backslash) -> that same character.

    TODO (Abdulrahman)
    """
    # TODO (Abdulrahman)
    return c


def insert_concat(items):
    """Insert CONCAT between two items when the left one is a char set, ),
    *, + or ? and the right one is a char set or (.

    Example: ab(c)*d -> a · b · ( c ) * · d

    TODO (Abdulrahman)
    """
    # TODO (Abdulrahman)
    return list(items)


# ---- Stage 1a: items -> AST (recursive descent) ----

class _Parser:
    """Holds the item list and the current position while parsing.

        union   := concat ('|' concat)*
        concat  := postfix (CONCAT postfix)*
        postfix := atom ('*' | '+' | '?')*
        atom    := charset | '(' union ')'
    """

    def __init__(self, items):
        self.items = items
        self.pos = 0

    def peek(self):
        """Return the current item, or None at the end. TODO (Abdulrahman)."""
        # TODO (Abdulrahman)
        return None

    def take(self):
        """Return the current item and move forward. TODO (Abdulrahman)."""
        # TODO (Abdulrahman)
        return None

    def parse_union(self):
        """union := concat ('|' concat)*   TODO (Abdulrahman)."""
        # TODO (Abdulrahman)
        return Sym(frozenset())

    def parse_concat(self):
        """concat := postfix (CONCAT postfix)*   TODO (Abdulrahman)."""
        # TODO (Abdulrahman)
        return Sym(frozenset())

    def parse_postfix(self):
        """postfix := atom ('*' | '+' | '?')*   TODO (Abdulrahman)."""
        # TODO (Abdulrahman)
        return Sym(frozenset())

    def parse_atom(self):
        """atom := charset | '(' union ')'

        Raise RegexError for a missing ')' or an operator with nothing
        before it (*a, a||b).
        TODO (Abdulrahman)
        """
        # TODO (Abdulrahman)
        return Sym(frozenset())


def parse(regex):
    """Return the AST of `regex` (a Sym/Concat/Union/Star/Plus/Opt node).

    Steps: tokenize_regex -> insert_concat -> _Parser(items).parse_union(),
    then raise RegexError if items are left over (a stray ')').

    TODO (Abdulrahman). The placeholder returns an empty char set so
    callers get a real node.
    """
    # TODO (Abdulrahman)
    return Sym(frozenset())

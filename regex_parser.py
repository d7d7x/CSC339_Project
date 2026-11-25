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
    output = []
    i = 0
    while i < len(regex):
        ch = regex[i]
        if ch == "[":
            char, i = read_char_class(regex, i)
            output.append(char)
        elif ch == "\\":
            if i + 1 >= len(regex):
                raise RegexError("trailing \\ at end of regex")
            output.append(frozenset(read_escape(regex[i + 1])))
            i += 2
        elif ch in "|*+?()":
            output.append(ch)
            i += 1
        else:
            output.append(frozenset(regex[i]))
            i += 1
    return output


def read_char_class(regex, i):
    chars = set()
    j = i + 1
    while j < len(regex) and regex[j] != "]":
        if j + 2 < len(regex) and regex[j + 1] == "-" and regex[j + 2] != "]": # check if it's range ?
            start = regex[j]
            end = regex[j + 2]
            if start > end:
                raise RegexError("reversed range [%s-%s]" % (start, end))
            for n in range(ord(start), ord(end) + 1):
                chars.add(chr(n)) # n is number (n = 48) so we put chr(n) (chr(n) = '0')
            j += 3
        else:
            chars.add(regex[j])
            j += 1
    if j >= len(regex):
        raise RegexError("missing ] for [ at position %d" % i)
    if not chars: # mean the set is empty
        raise RegexError("empty [] at position %d" % i)
    return frozenset(chars), j + 1


def read_escape(c):
    escapes = {"t": "\t", "n": "\n", "r": "\r"}
    return escapes.get(c, c)


def insert_concat(items):
    # we put CONCAT between two pieces when the one before is finished
    # and the current one starts something new
    result = []
    for k in range(len(items)):
        current = items[k]
        if k > 0:
            before = items[k - 1]

            before_ends = False
            if type(before) == frozenset:
                before_ends = True
            if before == ")" or before == "*" or before == "+" or before == "?":
                before_ends = True

            current_starts = False
            if type (current) == frozenset:
                current_starts = True
            if current == "(":
                current_starts = True

            if before_ends and current_starts:
                result.append(CONCAT)

        result.append(current)
    return result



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
        # return the current item or None at the end
        if self.pos < len(self.items):
            return self.items[self.pos]
        return None

    def take(self):
        # return the current item and move forward
        item = self.peek()
        self.pos += 1
        return item

    def parse_union(self):
        left = self.parse_concat()
        while self.peek() == "|":
            self.take()
            right = self.parse_concat()
            left = Union(left, right)
        return left

    def parse_concat(self):
        left = self.parse_postfix()
        while self.peek() == CONCAT:
            self.take()
            right = self.parse_postfix()
            left = Concat(left, right)
        return left

    def parse_postfix(self):
        node = self.parse_atom()
        while self.peek() == "*" or self.peek() == "+" or self.peek() == "?":
            op = self.take()
            if op == "*":
                node = Star(node)
            elif op == "+":
                node = Plus(node)
            else:
                node = Opt(node)
        return node

    def parse_atom(self):
        """atom := charset | '(' union ')'

        Raise RegexError for a missing ')' or an operator with nothing
        before it (*a, a||b).
        """
        item = self.peek()

        if item is None:
            raise RegexError("regex ends where a character was expected")

        if type(item) == frozenset:
            self.take()
            return Sym(item)

        if item == "(":
            self.take()
            node = self.parse_union()
            if self.peek() != ")":
                raise RegexError("( without )")
            self.take()
            return node

        raise RegexError("operator '%s' with nothing before it" % item)


def parse(regex):
    """Return the AST of `regex` (a Sym/Concat/Union/Star/Plus/Opt node).

    Steps: tokenize_regex -> insert_concat -> _Parser(items).parse_union(),
    then raise RegexError if items are left over (a stray ')').
    """
    items = tokenize_regex(regex)
    items = insert_concat(items)
    if len(items) == 0:
        raise RegexError("empty regex")
    parser = _Parser(items)
    tree = parser.parse_union()
    if parser.peek() is not None:
        raise RegexError("stray ) at item %d" % parser.pos)
    return tree

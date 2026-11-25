"""
thompson.py -- Stage 1b: Thompson's construction (AST -> epsilon-NFA)

OWNER:     Abdulrahman
TESTED BY: Yaser (cross-test on Sat Nov 28)
DEADLINE:  Fri Nov 27 (Yaser needs regex_to_nfa)

Tasks (Work_Split.pdf, Section 3):
  - class NFA (start, accept, trans) + a global counter for unique state ids
    -> agree on the shape at the Nov 21/22 meeting
  - print_nfa(nfa) helper for debugging
  - Thompson basic rules: char set, concat, union, star
  - Thompson for + (a.a*) and ? (a|eps)
  - regex_to_nfa(regex): build the NFA from the AST bottom-up.
    Every NFA has exactly ONE start and ONE accept state.

Agreed NFA shape (Abdulrahman -> Yaser):
  NFA.start : int
  NFA.accept: int
  NFA.trans : dict[int, list[tuple[frozenset | None, int]]]   (None = epsilon edge)

Rules: Python standard library only, never import re.
This file returns values or raises errors (print_nfa is only for debugging).
"""


from regex_parser import parse, RegexError  # noqa: F401
from regex_parser import Sym, Concat, Union, Star, Plus, Opt  # noqa: F401


class NFA:
    """One start state, one accept state."""

    def __init__(self, start, accept, trans):
        self.start = start
        self.accept = accept
        self.trans = trans


# Global counter so every state in every NFA gets a different id.
_next_state = 0


def new_state():
    """Return a fresh unique integer state id (0, 1, 2, ...)."""
    global _next_state
    s = _next_state
    _next_state += 1
    return s


def add_edge(trans, src, label, dst):
    """Add an edge src --label--> dst to `trans`.

    label is a frozenset of characters, or None for an epsilon edge.
    """
    if src not in trans:
        trans[src] = []
    if dst not in trans:
        trans[dst] = []
    trans[src].append((label, dst))


def copy_edges(trans, other):
    """Copy every edge of the NFA `other` into `trans`."""
    for state in other.trans:
        if state not in trans:
            trans[state] = []
        for edge in other.trans[state]:
            trans[state].append(edge)


def print_nfa(nfa):
    """Debug helper: print start, accept and every edge."""
    print("start:", nfa.start, "  accept:", nfa.accept)
    for state in sorted(nfa.trans):
        for label, target in nfa.trans[state]:
            if label is None:
                text = "eps"
            else:
                text = "".join(sorted(label))
            print("  ", state, "--", text, "-->", target)


# ---- Thompson rules: each returns a new NFA ----

def nfa_charset(chars):
    """2 states, one edge labelled with the char set.

        start --chars--> accept
    """
    start = new_state()
    accept = new_state()
    trans = {}
    add_edge(trans, start, chars, accept)
    return NFA(start, accept, trans)


def nfa_concat(a, b):
    """Epsilon from a.accept to b.start.

        a.start ... a.accept --eps--> b.start ... b.accept
    """
    trans = {}
    copy_edges(trans, a)
    copy_edges(trans, b)
    add_edge(trans, a.accept, None, b.start)
    return NFA(a.start, b.accept, trans)


def nfa_union(a, b):
    """New start with epsilon to both; both accepts epsilon to a new accept.

               --eps--> a --eps--
        start                     accept
               --eps--> b --eps--
    """
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    copy_edges(trans, b)
    add_edge(trans, start, None, a.start)
    add_edge(trans, start, None, b.start)
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, b.accept, None, accept)
    return NFA(start, accept, trans)


def nfa_star(a):
    """New start/accept, epsilon to skip, epsilon to loop back.

        start --eps--> a --eps--> accept
        start --eps------------->  accept   (skip: zero times)
        a.accept --eps--> a.start           (loop: again)
    """
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    add_edge(trans, start, None, a.start)
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, start, None, accept)
    add_edge(trans, a.accept, None, a.start)
    return NFA(start, accept, trans)


def nfa_plus(a):
    """a+ : like star but without the skip edge (must go through a once)."""
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    add_edge(trans, start, None, a.start)
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, a.accept, None, a.start)
    return NFA(start, accept, trans)


def nfa_opt(a):
    """a? : a | epsilon (epsilon edge from start to accept)."""
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    add_edge(trans, start, None, a.start)
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, start, None, accept)
    return NFA(start, accept, trans)


def build(node):
    """AST node -> NFA, bottom-up. Calls the nfa_* rule for the node type."""
    if type(node) == Sym:
        return nfa_charset(node.chars)

    if type(node) == Concat:
        left = build(node.left)
        right = build(node.right)
        return nfa_concat(left, right)

    if type(node) == Union:
        left = build(node.left)
        right = build(node.right)
        return nfa_union(left, right)

    if type(node) == Star:
        return nfa_star(build(node.child))

    if type(node) == Plus:
        return nfa_plus(build(node.child))

    if type(node) == Opt:
        return nfa_opt(build(node.child))

    raise RegexError("unknown AST node %r" % (node,))


def regex_to_nfa(regex):
    """Parse `regex` and build its epsilon-NFA: build(parse(regex)).

    Raises RegexError for a bad regex (from parse).
    """
    tree = parse(regex)
    return build(tree)

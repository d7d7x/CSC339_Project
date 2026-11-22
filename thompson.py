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
    """Return a fresh unique integer state id (0, 1, 2, ...).

    Already working: Yaser joins all NFAs into one, so ids must never repeat.
    """
    global _next_state
    s = _next_state
    _next_state += 1
    return s


def add_edge(trans, src, label, dst):
    """Add an edge src --label--> dst to `trans`.

    label is a frozenset of characters, or None for an epsilon edge.
    TODO (Abdulrahman)
    """
    # TODO (Abdulrahman)
    pass


def print_nfa(nfa):
    """Debug helper: print start, accept and every edge. TODO (Abdulrahman)."""
    # TODO (Abdulrahman)
    pass


# ---- Thompson rules: each returns a new NFA ----

def nfa_charset(chars):
    """2 states, one edge labelled with the char set. TODO (Abdulrahman)."""
    # TODO (Abdulrahman)
    return _placeholder_nfa()


def nfa_concat(a, b):
    """Epsilon from a.accept to b.start. TODO (Abdulrahman)."""
    # TODO (Abdulrahman)
    return _placeholder_nfa()


def nfa_union(a, b):
    """New start with epsilon to both; both accepts epsilon to a new accept.
    TODO (Abdulrahman)
    """
    # TODO (Abdulrahman)
    return _placeholder_nfa()


def nfa_star(a):
    """New start/accept, epsilon to skip, epsilon to loop back.
    TODO (Abdulrahman)
    """
    # TODO (Abdulrahman)
    return _placeholder_nfa()


def nfa_plus(a):
    """a+ : like star but without the skip edge. TODO (Abdulrahman)."""
    # TODO (Abdulrahman)
    return _placeholder_nfa()


def nfa_opt(a):
    """a? : a | epsilon (epsilon edge from start to accept).
    TODO (Abdulrahman)
    """
    # TODO (Abdulrahman)
    return _placeholder_nfa()


def build(node):
    """AST node -> NFA, bottom-up. Calls the nfa_* rule for the node type.
    TODO (Abdulrahman)
    """
    # TODO (Abdulrahman)
    return _placeholder_nfa()


def regex_to_nfa(regex):
    """Parse `regex` and build its epsilon-NFA: build(parse(regex)).

    Raises RegexError for a bad regex (from parse).
    TODO (Abdulrahman). The placeholder returns a valid NFA with no edges
    (it matches nothing), so Yaser's build_dfa can call it now.
    """
    # TODO (Abdulrahman)
    return _placeholder_nfa()


def _placeholder_nfa():
    """Temporary: a correct-shape NFA that matches nothing.
    Delete it when the real rules are done.
    """
    start, accept = new_state(), new_state()
    return NFA(start, accept, {start: [], accept: []})

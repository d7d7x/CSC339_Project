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


class NFA:
    """One start state, one accept state."""

    def __init__(self, start, accept, trans):
        self.start = start
        self.accept = accept
        self.trans = trans


def new_state():
    """Return a fresh unique integer state id. TODO (Abdulrahman)."""
    raise NotImplementedError


def print_nfa(nfa):
    """Debug helper. TODO (Abdulrahman)."""
    raise NotImplementedError


def regex_to_nfa(regex):
    """Parse `regex` and build its epsilon-NFA. TODO (Abdulrahman)."""
    raise NotImplementedError

"""
dfa.py -- Stage 2: Combined NFA -> DFA (subset construction + priority)

OWNER:     Yaser
TESTED BY: Nawaf (cross-test on Sat Nov 28)
DEADLINE:  Fri Nov 27 (Nawaf needs build_dfa and dump_dfa)

Tasks (Work_Split.pdf, Section 4):
  - Combine the NFAs: call regex_to_nfa for each spec, create one new start
    state with an epsilon edge to every NFA start, and store
    tags[nfa.accept] = (index, name)   (index = line order, 0 = highest priority)
  - epsilon_closure: frozenset of every state reachable by epsilon edges
    (use a stack; include the starting states)
  - move(S, c) + alphabet (union of all char sets on all edges)
  - Subset construction: work-list, dict frozenset -> DFA id,
    skip empty sets (dead state is not stored)
  - Priority marking: an accepting DFA state gets the token with the SMALLEST index
    (e.g. after "if": KW_IF beats ID)
  - dump_dfa(dfa): readable text (state count, start, transitions grouped
    like a-z, accept labels). Used by --dfa and the report.
  - Until Abdulrahman's regex_to_nfa is ready, test with hand-made NFAs
    for "if" and "[a-z]+".

Agreed DFA shape (Yaser -> Nawaf):
  DFA.start : int
  DFA.trans : dict[int, dict[str, int]]   (a missing key means the dead state)
  DFA.accept: dict[int, str]              (priority already applied)

Rules: Python standard library only, never import re. This file does not print.
"""

from thompson import regex_to_nfa  # noqa: F401  (Abdulrahman)


class DFA:
    def __init__(self, start, trans, accept):
        self.start = start
        self.trans = trans
        self.accept = accept


def epsilon_closure(trans, states):
    """TODO (Yaser)."""
    raise NotImplementedError


def move(trans, states, c):
    """TODO (Yaser)."""
    raise NotImplementedError


def build_dfa(specs):
    """specs: list of (name, regex) from read_spec. TODO (Yaser)."""
    raise NotImplementedError


def dump_dfa(dfa):
    """Return a readable string of the DFA. TODO (Yaser)."""
    raise NotImplementedError

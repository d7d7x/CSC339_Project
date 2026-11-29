# thompson.py - syntax tree -> epsilon-NFA (Thompson construction)
# every NFA piece has one start and one accept state

from regex_parser import parse, RegexError
from regex_parser import Sym, Concat, Union, Star, Plus, Opt


class NFA:

    def __init__(self, start, accept, trans):
        self.start = start    # start state
        self.accept = accept  # accept state
        self.trans = trans    # trans[state] = list of (label, next state)


# global counter so every state in every NFA gets a different id
_next_state = 0


def new_state():
    # return a new state id (0, 1, 2, ...)
    global _next_state
    s = _next_state
    _next_state += 1
    return s


def add_edge(trans, src, label, dst):
    # add the edge src --label--> dst
    # label is a frozenset of chars, or None for an epsilon edge
    # trans looks like {src: [(label, dst), ...]}
    if src not in trans:
        trans[src] = []
    if dst not in trans:
        trans[dst] = []
    trans[src].append((label, dst))


def copy_edges(trans, other):
    # copy every edge of the NFA other into trans
    for state in other.trans:
        if state not in trans:
            trans[state] = []
        for edge in other.trans[state]:  # no need to check for duplicates
            trans[state].append(edge)


def print_nfa(nfa):
    # for debugging: print start, accept and every edge (states sorted)
    print("start:", nfa.start, "  accept:", nfa.accept)
    for state in sorted(nfa.trans):
        for label, target in nfa.trans[state]:
            if label is None:
                text = "eps"
            else:
                text = "".join(sorted(label))
            print("  ", state, "--", text, "-->", target)


# Thompson rules, each one returns a new NFA

def nfa_charset(chars):
    # start --chars--> accept
    start = new_state()
    accept = new_state()
    trans = {}
    add_edge(trans, start, chars, accept)
    return NFA(start, accept, trans)


def nfa_concat(a, b):
    # a.start ... a.accept --eps--> b.start ... b.accept
    trans = {}
    copy_edges(trans, a)
    copy_edges(trans, b)
    add_edge(trans, a.accept, None, b.start)
    return NFA(a.start, b.accept, trans)


def nfa_union(a, b):
    #        --eps--> a --eps--
    # start                     accept
    #        --eps--> b --eps--
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    copy_edges(trans, b)
    add_edge(trans, start, None, a.start)  # first branch
    add_edge(trans, start, None, b.start)  # second branch
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, b.accept, None, accept)
    return NFA(start, accept, trans)


def nfa_star(a):
    # start --eps--> a --eps--> accept
    # start --eps--> accept          (zero times)
    # a.accept --eps--> a.start      (loop again)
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
    # like star but no skip edge, a must happen at least once
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    add_edge(trans, start, None, a.start)
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, a.accept, None, a.start)
    return NFA(start, accept, trans)


def nfa_opt(a):
    # a | epsilon: like star but no loop edge
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    add_edge(trans, start, None, a.start)
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, start, None, accept)
    return NFA(start, accept, trans)


def build(node):
    # build the NFA bottom up, children first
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

    raise RegexError("unknown node %r" % (node,))


def regex_to_nfa(regex):
    # parse raises RegexError if the regex is bad
    tree = parse(regex)
    return build(tree)

from regex_parser import parse, RegexError
from regex_parser import Sym, Concat, Union, Star, Plus, Opt


class NFA:

    def __init__(self, start, accept, trans):
        self.start = start
        self.accept = accept
        self.trans = trans


_next_state = 0


def new_state():
    global _next_state
    s = _next_state
    _next_state += 1
    return s


def add_edge(trans, src, label, dst):
    if src not in trans:
        trans[src] = []
    if dst not in trans:
        trans[dst] = []
    trans[src].append((label, dst))


def copy_edges(trans, other):
    for state in other.trans:
        if state not in trans:
            trans[state] = []
        for edge in other.trans[state]:
            trans[state].append(edge)


def print_nfa(nfa):
    print("start:", nfa.start, "  accept:", nfa.accept)
    for state in sorted(nfa.trans):
        for label, target in nfa.trans[state]:
            if label is None:
                text = "eps"
            else:
                text = "".join(sorted(label))
            print("  ", state, "--", text, "-->", target)


def nfa_charset(chars):
    start = new_state()
    accept = new_state()
    trans = {}
    add_edge(trans, start, chars, accept)
    return NFA(start, accept, trans)


def nfa_concat(a, b):
    trans = {}
    copy_edges(trans, a)
    copy_edges(trans, b)
    add_edge(trans, a.accept, None, b.start)
    return NFA(a.start, b.accept, trans)


def nfa_union(a, b):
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
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    add_edge(trans, start, None, a.start)
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, a.accept, None, a.start)
    return NFA(start, accept, trans)


def nfa_opt(a):
    start = new_state()
    accept = new_state()
    trans = {}
    copy_edges(trans, a)
    add_edge(trans, start, None, a.start)
    add_edge(trans, a.accept, None, accept)
    add_edge(trans, start, None, accept)
    return NFA(start, accept, trans)


def build(node):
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
    tree = parse(regex)
    return build(tree)

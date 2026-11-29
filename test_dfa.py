# test_dfa.py - tests for spec.py and dfa.py
# run: python test_dfa.py
# the DFA tests use small NFAs made by hand so the state numbers are easy
# to follow (same shape as the ones thompson.py gives)

import os
import tempfile

import dfa
from dfa import build_dfa, dump_dfa, epsilon_closure, move, delta_star
from spec import read_spec
from thompson import NFA, new_state, add_edge
from regex_parser import RegexError


# NFA for a plain word, "if" is  s -i-> a -eps-> b -f-> c
def word_nfa(word):
    trans = {}
    start = new_state()
    current = start
    for k in range(len(word)):
        if k > 0:
            nxt = new_state()
            add_edge(trans, current, None, nxt)
            current = nxt
        nxt = new_state()
        add_edge(trans, current, frozenset(word[k]), nxt)
        current = nxt
    return NFA(start, current, trans)


# NFA for [chars]+   s -eps-> a -[chars]-> b -eps-> f  and  b -eps-> a
def plus_nfa(chars):
    trans = {}
    s, a, b, f = new_state(), new_state(), new_state(), new_state()
    add_edge(trans, s, None, a)
    add_edge(trans, a, frozenset(chars), b)
    add_edge(trans, b, None, f)
    add_edge(trans, b, None, a)      # loop back
    return NFA(s, f, trans)


LOWER = "abcdefghijklmnopqrstuvwxyz"


# used instead of regex_to_nfa in the last tests, only knows the regexes below
def fake_regex_to_nfa(regex):
    if regex == "[a-z]+":
        return plus_nfa(LOWER)
    return word_nfa(regex)           # "if", "==", "="


# run the DFA on the whole text, gives the token name or None
def run(d, text):
    state = d.start
    for c in text:
        if c not in d.trans[state]:
            return None              # dead state
        state = d.trans[state][c]
    return d.accept.get(state)


failed = 0


def check(name, got, expected):
    global failed
    if got == expected:
        print("  ok   ", name)
    else:
        print("  FAIL ", name, "got", repr(got), "expected", repr(expected))
        failed += 1


def test_read_spec():
    print("read_spec on tokens.spec")
    specs = read_spec("tokens.spec")
    names = [name for name, regex in specs]
    check("30 tokens", len(specs), 30)
    check("first is WS", specs[0], ("WS", "( |\\t|\\n|\\r)+"))
    check("KW_IF is 2nd", names[1], "KW_IF")
    check("ID regex", specs[11], ("ID", "[A-Za-z][A-Za-z0-9_]*"))
    check("NUM regex", specs[12], ("NUM", "[0-9]+(\\.[0-9]+)?"))
    check("OP_PLUS regex", dict(specs)["OP_PLUS"], "\\+")
    check("last is COMMA", specs[-1], ("COMMA", ","))

    print("read_spec on a small file with comments and a bad line")
    path = os.path.join(tempfile.gettempdir(), "test_tokens.spec")
    with open(path, "w") as f:
        f.write("# comment\n\n   # indented comment\nA    a b\nB\n")
    try:
        read_spec(path)
        check("line without regex raises RegexError", "no error", "RegexError")
    except RegexError as e:
        check("line without regex raises RegexError", "RegexError", "RegexError")
        print("        message:", e)

    with open(path, "w") as f:
        f.write("# comment\n\nA    a b\nB  x\nC\t\ty\n")
    check("regex keeps inner spaces, tab also splits", read_spec(path),
          [("A", "a b"), ("B", "x"), ("C", "y")])
    os.remove(path)


def test_closure_and_move():
    print("epsilon_closure / move / delta* on the NFA of [a-z]+")
    n = plus_nfa(LOWER)
    s = n.start
    a, b, f = s + 1, s + 2, s + 3
    check("closure({s}) = {s, a}", epsilon_closure(n.trans, {s}), frozenset([s, a]))
    check("closure({b}) = {a, b, f}", epsilon_closure(n.trans, {b}), frozenset([a, b, f]))
    check("move({s, a}, 'x') = {b}", move(n.trans, {s, a}, "x"), {b})
    check("move({s, a}, '1') = {}", move(n.trans, {s, a}, "1"), set())
    check("delta*({s}, 'x') = {a, b, f}", delta_star(n.trans, {s}, "x"), frozenset([a, b, f]))


def test_if_vs_id():
    print("build_dfa with KW_IF before ID (the brief's tie-break example)")
    d = build_dfa([("KW_IF", "if"), ("ID", "[a-z]+")])
    check("'if'  -> KW_IF", run(d, "if"), "KW_IF")
    check("'i'   -> ID", run(d, "i"), "ID")
    check("'iff' -> ID", run(d, "iff"), "ID")
    check("'ifx' -> ID", run(d, "ifx"), "ID")
    check("'x'   -> ID", run(d, "x"), "ID")
    check("''    -> not accepted", run(d, ""), None)
    check("'1'   -> dead state", run(d, "1"), None)
    check("start state is 0", d.start, 0)
    print()
    print(dump_dfa(d))
    print()

    print("build_dfa with ID before KW_IF (order changes the winner)")
    d = build_dfa([("ID", "[a-z]+"), ("KW_IF", "if")])
    check("'if' -> ID", run(d, "if"), "ID")


def test_longest():
    print("build_dfa with EQ (==) before ASSIGN (=)")
    d = build_dfa([("EQ", "=="), ("ASSIGN", "=")])
    check("'='   -> ASSIGN", run(d, "="), "ASSIGN")
    check("'=='  -> EQ", run(d, "=="), "EQ")
    check("'===' -> dead state", run(d, "==="), None)
    check("3 DFA states", len(d.trans), 3)


def test_real_spec_runs():
    print("build_dfa on the real tokens.spec (with the current regex_to_nfa)")
    d = build_dfa(read_spec("tokens.spec"))
    check("returns a DFA with start 0", d.start, 0)
    print("        states:", len(d.trans), " accepting:", len(d.accept))


if __name__ == "__main__":
    test_read_spec()
    test_closure_and_move()
    test_real_spec_runs()

    # from here on use the hand made NFAs
    dfa.regex_to_nfa = fake_regex_to_nfa
    test_if_vs_id()
    test_longest()

    print()
    if failed == 0:
        print("All tests passed")
    else:
        print(failed, "test(s) failed")

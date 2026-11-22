# dfa.py - stage 2: combined NFA -> DFA
# same steps as the NFA to DFA conversion in lectures 4.1 and 4.2:
#   the DFA starts at {q0}
#   for each DFA state and each char c, the next state is the union of delta*(q, c)
#   for every q in it, keep going until no new states show up
#   empty set = dead state, we don't store it
#   a state is final if it has a final state of the NFA, and if it has more
#   than one token the one written first in tokens.spec wins

from thompson import regex_to_nfa, new_state


class DFA:
    def __init__(self, start, trans, accept, nfa_sets=None):
        self.start = start          # start state number
        self.trans = trans          # trans[state][char] = next state, missing char = dead state
        self.accept = accept        # accept[state] = token name
        self.nfa_sets = nfa_sets    # nfa_sets[state] = NFA states inside it, only for printing


# new start state q0 with an epsilon edge to the start of every token NFA
# tags[accept state] = (index, name), index is the line order so smaller = higher priority
def combine_nfas(specs):
    start = new_state()
    trans = {start: []}
    tags = {}

    for index, (name, regex) in enumerate(specs):
        nfa = regex_to_nfa(regex)

        for state in nfa.trans:
            trans[state] = nfa.trans[state]

        trans[start].append((None, nfa.start))    # None = epsilon
        tags[nfa.accept] = (index, name)

    return start, trans, tags


# all states reachable from states using only epsilon edges (they are included too)
def epsilon_closure(trans, states):
    closure = set(states)
    stack = list(states)

    while len(stack) > 0:
        q = stack.pop()
        for label, target in trans.get(q, []):
            if label is None and target not in closure:
                closure.add(target)
                stack.append(target)

    return frozenset(closure)


# states reached from states with one edge that has c in its char set
def move(trans, states, c):
    result = set()

    for q in states:
        for label, target in trans.get(q, []):
            if label is not None and c in label:
                result.add(target)

    return result


# delta* from the slides: epsilon moves, then c, then epsilon moves again
def delta_star(trans, states, c):
    before = epsilon_closure(trans, states)
    after = move(trans, before, c)
    return epsilon_closure(trans, after)


# every char that is on some edge, no need to try any other char
def get_alphabet(trans):
    alphabet = set()

    for q in trans:
        for label, target in trans[q]:
            if label is not None:
                alphabet.update(label)

    return sorted(alphabet)


def subset_construction(start, trans):
    alphabet = get_alphabet(trans)

    nfa_sets = []     # Q' in the slides, nfa_sets[i] = NFA states of DFA state i
    state_id = {}     # NFA set -> DFA state number
    dfa_trans = {}    # T' in the slides

    first = frozenset([start])     # DFA starts at {q0}
    nfa_sets.append(first)
    state_id[first] = 0
    todo = [first]

    while len(todo) > 0:
        S = todo.pop(0)
        i = state_id[S]
        dfa_trans[i] = {}

        for c in alphabet:
            U = delta_star(trans, S, c)
            if len(U) == 0:
                continue    # dead state

            if U not in state_id:    # new state
                state_id[U] = len(nfa_sets)
                nfa_sets.append(U)
                todo.append(U)

            dfa_trans[i][c] = state_id[U]

    return dfa_trans, nfa_sets


# if a DFA state has final states of more than one token, the smaller index wins
# e.g. after "if" the set has KW_IF (1) and ID (11) so it's KW_IF
def mark_accepting(nfa_sets, tags):
    accept = {}

    for i in range(len(nfa_sets)):
        best = None
        for q in nfa_sets[i]:
            if q in tags:
                if best is None or tags[q][0] < best[0]:
                    best = tags[q]
        if best is not None:
            accept[i] = best[1]

    return accept


def build_dfa(specs):
    start, trans, tags = combine_nfas(specs)
    dfa_trans, nfa_sets = subset_construction(start, trans)
    accept = mark_accepting(nfa_sets, tags)
    return DFA(0, dfa_trans, accept, nfa_sets)


def show_char(c):
    if c == " ":
        return "' '"
    if c == "\t":
        return "\\t"
    if c == "\n":
        return "\\n"
    if c == "\r":
        return "\\r"
    return c


# ['a', 'b', 'c', 'x'] -> "a-c x"
def chars_to_text(chars):
    chars = sorted(chars)
    parts = []
    i = 0

    while i < len(chars):
        j = i
        while j + 1 < len(chars) and ord(chars[j + 1]) == ord(chars[j]) + 1:
            j += 1

        if j == i:
            parts.append(show_char(chars[i]))
        elif j == i + 1:
            parts.append(show_char(chars[i]) + " " + show_char(chars[j]))
        else:
            parts.append(show_char(chars[i]) + "-" + show_char(chars[j]))
        i = j + 1

    return " ".join(parts)


def dump_dfa(dfa):
    lines = []
    lines.append(f"Number of states: {len(dfa.trans)}")
    lines.append(f"Start state: {dfa.start}")
    lines.append(f"Accepting states: {len(dfa.accept)}")

    for s in sorted(dfa.trans):
        title = f"State {s}"
        if s in dfa.accept:
            title += f"  accepts {dfa.accept[s]}"
        if dfa.nfa_sets is not None:
            members = ", ".join(str(q) for q in sorted(dfa.nfa_sets[s]))
            title += f"  (NFA states {{{members}}})"
        lines.append(title)

        # chars that go to the same state are printed together
        groups = {}
        for c in dfa.trans[s]:
            target = dfa.trans[s][c]
            if target not in groups:
                groups[target] = []
            groups[target].append(c)

        for target in sorted(groups):
            lines.append(f"    {chars_to_text(groups[target])} -> {target}")

    return "\n".join(lines)

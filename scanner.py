

from dataclasses import dataclass
from typing import Mapping, Protocol, Sequence


class DFA(Protocol):
    """The interface agreed with Yaser; token priority is already resolved."""

    start: int
    trans: Mapping[int, Mapping[str, int]]
    accept: Mapping[int, str]


@dataclass(frozen=True)
class Token:
    lexeme: str
    name: str
    line: int
    col: int


class LexError(Exception):
    def __init__(
        self,
        char: str,
        line: int,
        col: int,
        *,
        tokens: Sequence[Token] = (),
    ) -> None:
        self.char = char
        self.line = line
        self.col = col
        # Keep successful matches so the main program can print partial output.
        self.tokens = list(tokens)
        # Keep the exception text compatible with the repository's skeleton.
        super().__init__(f"unexpected {char!r} at Line {line}, col {col}")


def scan(dfa: DFA, text: str) -> list[Token]:
    """Return all matched tokens, including WS, or raise LexError.

    Positions start at 1. Tabs occupy one column. CRLF counts as one newline;
    LF and standalone CR also start a new line. Only committed matches change
    the position, so looking ahead and backing up cannot corrupt it.
    """
    if dfa.start in dfa.accept:
        raise ValueError("The DFA start state must not accept an empty token.")

    tokens: list[Token] = []
    i = 0
    line = col = 1
    after_cr = False

    while i < len(text):
        state = dfa.start
        j = i
        last_match: tuple[int, str] | None = None

        while j < len(text):
            next_state = dfa.trans.get(state, {}).get(text[j])
            if next_state is None:  # A missing transition is the dead state.
                break
            state = next_state
            j += 1
            if state in dfa.accept:
                last_match = (j, dfa.accept[state])

        if last_match is None:
            raise LexError(text[i], line, col, tokens=tokens)

        last_end, last_name = last_match
        lexeme = text[i:last_end]
        tokens.append(Token(lexeme, last_name, line, col))

        # Advance over the accepted lexeme, not all the characters inspected.
        for char in lexeme:
            if char == "\r":
                line += 1
                col = 1
                after_cr = True
            elif char == "\n":
                if not after_cr:
                    line += 1
                col = 1
                after_cr = False
            else:
                col += 1
                after_cr = False
        i = last_end

    return tokens


def format_tokens(tokens: Sequence[Token]) -> str:
    """Build the token table; WS tokens are hidden but still tracked by scan."""
    rows = [
        (repr(token.lexeme), token.name, f"Line {token.line}, col {token.col}")
        for token in tokens if token.name != "WS"
    ]
    lexeme_width = max([len("Lexeme")] + [len(row[0]) for row in rows])
    token_width = max([len("Token")] + [len(row[1]) for row in rows])
    header = f"{'Lexeme':<{lexeme_width}}  {'Token':<{token_width}}  Position"
    return "\n".join([header] + [
        f"{lexeme:<{lexeme_width}}  {name:<{token_width}}  {position}"
        for lexeme, name, position in rows
    ])


def print_tokens(tokens: Sequence[Token]) -> None:
    """Print the table. lexer.main prints the success/error message separately."""
    print(format_tokens(tokens))

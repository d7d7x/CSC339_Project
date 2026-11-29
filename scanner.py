class Token:
    def __init__(self, lexeme, name, line, col):
        self.lexeme = lexeme
        self.name = name
        self.line = line
        self.col = col


class LexError(Exception):
    def __init__(self, char, line, col, tokens):
        self.char = char
        self.line = line
        self.col = col
        self.tokens = list(tokens)
        super().__init__(f"unexpected {char!r} at Line {line}, col {col}")


def scan(dfa, text):
    tokens = []
    i = 0
    line = 1
    col = 1
    after_cr = False

    while i < len(text):
        state = dfa.start
        j = i
        last_match = None

        while j < len(text):
            next_state = dfa.trans.get(state, {}).get(text[j])
            if next_state is None:
                break
            state = next_state
            j += 1
            if state in dfa.accept:
                last_match = (j, dfa.accept[state])

        if last_match is None:
            raise LexError(text[i], line, col, tokens)

        last_end, last_name = last_match
        lexeme = text[i:last_end]
        tokens.append(Token(lexeme, last_name, line, col))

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


def format_tokens(tokens):
    rows = []
    for token in tokens:
        if token.name != "WS":
            rows.append((repr(token.lexeme), token.name,
                         f"Line {token.line}, col {token.col}"))

    lexeme_width = len("Lexeme")
    token_width = len("Token")
    for lexeme, name, position in rows:
        lexeme_width = max(lexeme_width, len(lexeme))
        token_width = max(token_width, len(name))

    lines = [f"{'Lexeme':<{lexeme_width}}  {'Token':<{token_width}}  Position"]
    for lexeme, name, position in rows:
        lines.append(f"{lexeme:<{lexeme_width}}  {name:<{token_width}}  {position}")
    return "\n".join(lines)


def print_tokens(tokens):
    print(format_tokens(tokens))

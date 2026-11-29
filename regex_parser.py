CONCAT = "."


class RegexError(Exception):
    pass


class Sym:
    def __init__(self, chars):
        self.chars = chars

    def __repr__(self):
        return "Sym(%r)" % (sorted(self.chars),)


class Concat:
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def __repr__(self):
        return "Concat(%r, %r)" % (self.left, self.right)


class Union:
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def __repr__(self):
        return "Union(%r, %r)" % (self.left, self.right)


class Star:
    def __init__(self, child):
        self.child = child

    def __repr__(self):
        return "Star(%r)" % (self.child,)


class Plus:
    def __init__(self, child):
        self.child = child

    def __repr__(self):
        return "Plus(%r)" % (self.child,)


class Opt:
    def __init__(self, child):
        self.child = child

    def __repr__(self):
        return "Opt(%r)" % (self.child,)


def tokenize_regex(regex):
    output = []
    i = 0
    while i < len(regex):
        ch = regex[i]
        if ch == "[":
            char, i = read_char_class(regex, i)
            output.append(char)
        elif ch == "\\":
            if i + 1 >= len(regex):
                raise RegexError("trailing \\ at end of regex")
            output.append(frozenset(read_escape(regex[i + 1])))
            i += 2
        elif ch in "|*+?()":
            output.append(ch)
            i += 1
        else:
            output.append(frozenset(regex[i]))
            i += 1
    return output


def read_char_class(regex, i):
    chars = set()
    j = i + 1
    while j < len(regex) and regex[j] != "]":
        if j + 2 < len(regex) and regex[j + 1] == "-" and regex[j + 2] != "]":
            start = regex[j]
            end = regex[j + 2]
            if start > end:
                raise RegexError("reversed range [%s-%s]" % (start, end))
            for n in range(ord(start), ord(end) + 1):
                chars.add(chr(n))
            j += 3
        else:
            chars.add(regex[j])
            j += 1
    if j >= len(regex):
        raise RegexError("missing ] for [ at position %d" % i)
    if not chars:
        raise RegexError("empty [] at position %d" % i)
    return frozenset(chars), j + 1


def read_escape(c):
    escapes = {"t": "\t", "n": "\n", "r": "\r"}
    return escapes.get(c, c)


def insert_concat(items):
    result = []
    for k in range(len(items)):
        current = items[k]
        if k > 0:
            before = items[k - 1]

            before_ends = False
            if type(before) == frozenset:
                before_ends = True
            if before == ")" or before == "*" or before == "+" or before == "?":
                before_ends = True

            current_starts = False
            if type(current) == frozenset:
                current_starts = True
            if current == "(":
                current_starts = True

            if before_ends and current_starts:
                result.append(CONCAT)

        result.append(current)
    return result


class Parser:
    def __init__(self, items):
        self.items = items
        self.pos = 0

    def peek(self):
        if self.pos < len(self.items):
            return self.items[self.pos]
        return None

    def take(self):
        item = self.peek()
        self.pos += 1
        return item

    def parse_union(self):
        left = self.parse_concat()
        while self.peek() == "|":
            self.take()
            right = self.parse_concat()
            left = Union(left, right)
        return left

    def parse_concat(self):
        left = self.parse_postfix()
        while self.peek() == CONCAT:
            self.take()
            right = self.parse_postfix()
            left = Concat(left, right)
        return left

    def parse_postfix(self):
        node = self.parse_atom()
        while self.peek() in ("*", "+", "?"):
            op = self.take()
            if op == "*":
                node = Star(node)
            elif op == "+":
                node = Plus(node)
            else:
                node = Opt(node)
        return node

    def parse_atom(self):
        item = self.peek()

        if item is None:
            raise RegexError("regex ends where a character was expected")

        if type(item) == frozenset:
            self.take()
            return Sym(item)

        if item == "(":
            self.take()
            node = self.parse_union()
            if self.peek() != ")":
                raise RegexError("( without )")
            self.take()
            return node
        raise RegexError("operator '%s' with nothing before it" % item)


def parse(regex):
    items = tokenize_regex(regex)
    items = insert_concat(items)
    if len(items) == 0:
        raise RegexError("empty regex")
    parser = Parser(items)
    tree = parser.parse_union()
    if parser.peek() is not None:
        raise RegexError("stray ) at item %d" % parser.pos)
    return tree

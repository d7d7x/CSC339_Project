# spec.py - reads the token list from tokens.spec
# each line is:  NAME   regex
# empty lines and lines starting with # are skipped

from regex_parser import RegexError


def read_spec(path):
    specs = []
    line_number = 0

    with open(path, "r") as f:
        for line in f:
            line_number += 1
            line = line.rstrip("\r\n")

            if line.strip() == "" or line.strip().startswith("#"):
                continue

            # name is everything before the first space or tab
            i = 0
            while i < len(line) and line[i] not in " \t":
                i += 1
            name = line[:i]

            # skip the spaces, the rest of the line is the regex
            # (don't split on every space, the WS regex has a space in it)
            while i < len(line) and line[i] in " \t":
                i += 1
            regex = line[i:]

            if regex == "":
                raise RegexError("tokens.spec line %d: %s has no regex" % (line_number, name))

            specs.append((name, regex))

    return specs

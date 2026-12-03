import string

from entities.reference import Reference

# Somewhat based on https://www.bibtex.org/Format/

class BibtexError(Exception):
    """An error that happened while parsing bibtex."""


class _Reader():
    def __init__(self, text: str) -> None:
        self.string = text
        self.index = 0

    @property
    def at_end(self) -> bool:
        return self.index >= len(self.string)

    def next(self, n=1) -> str:
        """Return the n next characters and move forward that amount."""
        if self.index + n > len(self.string):
            raise BibtexError("Unexpected end of input.")
        res = self.string[self.index:self.index+n]
        self.index += n
        return res

    def peek(self, n: int = 1) -> str:
        """Return the next n characters without moving forward."""
        if self.at_end:
            raise BibtexError("Unexpected end of input.")
        return self.string[self.index:self.index+n]

    def match(self, tgt: str) -> bool:
        """If next character matches tgt, move forward and return true"""
        if self.at_end:
            raise BibtexError("Unexpected end of input.")
        if self.string[self.index] == tgt:
            self.index += 1
            return True
        return False

    def consume(self, tgt: str) -> None:
        """Either match tgt or error."""
        if not self.match(tgt):
            wrong = self.peek()
            raise BibtexError(f"Expected '{tgt}', instead got '{wrong}'.")


def parse_entry(s: str) -> Reference:
    s = s.strip()
    return _parse_entry(_Reader(s))

def _parse_entry(r: _Reader) -> Reference:
    r.consume("@")
    citation_type = _parse_name(r).lower()
    r.consume("{")
    citation_key = _parse_name(r)

    fields = {}
    while r.match(","):
        _parse_whitespace(r)
        name = _parse_name(r)
        _parse_whitespace(r)
        r.consume("=")
        _parse_whitespace(r)
        value = _parse_value(r)
        _parse_whitespace(r)

        fields[name] = value

    r.consume("}")

    return Reference(citation_type, citation_key, fields)

def _parse_whitespace(r: _Reader) -> None:
    while r.peek() in string.whitespace:
        r.next()

def _parse_name(r: _Reader) -> str:
    stop_chars = {"@", "{", "}", ",", "=", "\"", *string.whitespace}
    name = ""
    while r.peek() not in stop_chars:
        name += r.next()
    return name

def _parse_value(r: _Reader) -> str:
    res = ""
    if r.match("{"):
        balance = 1
        while balance > 0:
            char = r.next()
            if char == "{":
                balance += 1
            elif char == "}":
                balance -= 1
            if balance > 0:
                res += char
    elif r.match("\""):
        while not r.match("\""):
            if r.peek(3) == "{\"}":
                r.next(3)
                res += "\""
            else:
                char = r.next()
                res += char
    elif r.peek() in string.digits:
        while r.peek() in string.digits:
            res += r.next()
    else:
        raise BibtexError("Invalid value format.")
    return res

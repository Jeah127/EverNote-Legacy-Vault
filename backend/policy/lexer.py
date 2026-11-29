"""Tokenizer / Lexer for the EverNote Legacy Policy Language (ISO/IEC 14977 EBNF)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re
from typing import List


class TokenType(str, Enum):
    KEYWORD = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    STRING = "STRING"
    DATE = "DATE"
    NUMBER = "NUMBER"
    SEMICOLON = "SEMICOLON"
    COMMA = "COMMA"
    OP = "OP"
    EOF = "EOF"


KEYWORDS: frozenset[str] = frozenset(
    {
        # Statement heads & structural clauses
        "BENEFICIARY",
        "ROLE",
        "RELATION",
        "PROTOCOL",
        "ALLOW",
        "FOR",
        "RELEASE",
        "LETTER",
        "TO",
        "TRANSFER",
        "CUSTODY",
        "WHEN",
        "REQUIRE",
        "DEFAULT",
        "MODE",
        "SENSITIVITY",
        "DENY",
        "ACCESS",
        "ON",
        "AFTER",
        "IF",
        "STATE",
        "IS",
        "AGE",
        "DATE",
        "VERIFIED",
        "BY",
        "ALL",
        "MEMORIES",
        "TAG",
        "ENTRY",
        "ALL_BENEFICIARIES",
        # Protocol states
        "NORMAL",
        "CHECKIN_OVERDUE",
        "EMERGENCY",
        "MEMORIAL",
        # Role types
        "ASKER",
        "TRUSTEE",
        "EXECUTOR",
        # Action types
        "READ_MEMORIES",
        "ASK_AI",
        "UNLOCK_LETTERS",
        "CONFIRM_STATUS",
        # Writing modes
        "PRIVATE",
        "FAMILY_SHARED",
        "AI_INDEXED",
        # Sensitivity levels
        "LOW",
        "MEDIUM",
        "HIGH",
        "SEALED",
        # Verification methods
        "FACE_ID",
        "TWO_TRUSTEES",
        "DEATH_CERTIFICATE",
        # Trigger events
        "INACTIVITY_90_DAYS",
        "TRUSTEE_CONSENSUS",
        "MEMORIAL_ACTIVATED",
        # Logical operators & duration units
        "AND",
        "OR",
        "DAYS",
        "MONTHS",
        "YEARS",
    }
)

_DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}(?![A-Za-z0-9_-])")
_TWO_CHAR_OPS = {"==", "!=", ">=", "<="}
_ONE_CHAR_OPS = {">", "<"}


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: str
    line: int
    column: int


class LexerError(SyntaxError):
    """Raised when the policy input contains an unknown character or malformed literal."""

    def __init__(self, message: str, line: int, column: int) -> None:
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"LexerError at line {line}, column {column}: {message}")


class Lexer:
    """Scans EverNote Legacy Policy Language source text into positioned tokens."""

    def __init__(self, source: str) -> None:
        self.source = source
        self.length = len(source)
        self.pos = 0
        self.line = 1
        self.column = 1

    def _peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        if idx >= self.length:
            return ""
        return self.source[idx]

    def _advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def _skip_whitespace_and_comments(self) -> None:
        while self.pos < self.length:
            ch = self._peek()
            if ch in (" ", "\t", "\r", "\n"):
                self._advance()
            elif ch == "#" or (ch == "/" and self._peek(1) == "/"):
                while self.pos < self.length and self._peek() != "\n":
                    self._advance()
            elif ch == "(" and self._peek(1) == "*":
                start_line, start_col = self.line, self.column
                self._advance()
                self._advance()
                while self.pos < self.length and not (
                    self._peek() == "*" and self._peek(1) == ")"
                ):
                    self._advance()
                if self.pos >= self.length:
                    raise LexerError(
                        "Unterminated block comment '(*'", start_line, start_col
                    )
                self._advance()
                self._advance()
            else:
                break

    def _scan_string(self) -> Token:
        start_line, start_col = self.line, self.column
        self._advance()  # opening quote
        chars: List[str] = []
        escapes = {'"': '"', "\\": "\\", "n": "\n", "t": "\t", "r": "\r"}

        while self.pos < self.length:
            ch = self._peek()
            if ch == '"':
                self._advance()  # closing quote
                return Token(
                    type=TokenType.STRING,
                    value="".join(chars),
                    line=start_line,
                    column=start_col,
                )
            if ch == "\n":
                raise LexerError(
                    "Unterminated string literal before end of line",
                    start_line,
                    start_col,
                )
            if ch == "\\":
                self._advance()
                esc = self._peek()
                if not esc or esc == "\n":
                    raise LexerError(
                        "Unterminated escape sequence in string literal",
                        start_line,
                        start_col,
                    )
                chars.append(escapes.get(esc, esc))
                self._advance()
            else:
                chars.append(self._advance())

        raise LexerError("Unterminated string literal", start_line, start_col)

    def _scan_date_or_number(self) -> Token:
        start_line, start_col = self.line, self.column
        remaining = self.source[self.pos :]
        date_match = _DATE_PATTERN.match(remaining)
        if date_match:
            lexeme = date_match.group(0)
            for _ in lexeme:
                self._advance()
            return Token(
                type=TokenType.DATE,
                value=lexeme,
                line=start_line,
                column=start_col,
            )

        digits: List[str] = []
        while self.pos < self.length and self._peek().isdigit():
            digits.append(self._advance())

        if self.pos < self.length and (
            self._peek().isalpha() or self._peek() == "_"
        ):
            bad_tail = "".join(digits) + self._peek()
            raise LexerError(
                f"Invalid numeric literal or identifier starting with digit: '{bad_tail}'",
                start_line,
                start_col,
            )

        return Token(
            type=TokenType.NUMBER,
            value="".join(digits),
            line=start_line,
            column=start_col,
        )

    def _scan_word(self) -> Token:
        start_line, start_col = self.line, self.column
        chars: List[str] = []
        while self.pos < self.length and (
            self._peek().isalnum() or self._peek() == "_"
        ):
            chars.append(self._advance())

        lexeme = "".join(chars)
        token_type = TokenType.KEYWORD if lexeme in KEYWORDS else TokenType.IDENTIFIER
        return Token(
            type=token_type,
            value=lexeme,
            line=start_line,
            column=start_col,
        )

    def tokenize(self) -> List[Token]:
        tokens: List[Token] = []
        while True:
            self._skip_whitespace_and_comments()
            if self.pos >= self.length:
                tokens.append(
                    Token(
                        type=TokenType.EOF,
                        value="",
                        line=self.line,
                        column=self.column,
                    )
                )
                return tokens

            start_line, start_col = self.line, self.column
            ch = self._peek()
            two_char = ch + self._peek(1)

            if ch == '"':
                tokens.append(self._scan_string())
            elif ch.isdigit():
                tokens.append(self._scan_date_or_number())
            elif ch.isalpha():
                tokens.append(self._scan_word())
            elif ch == ";":
                self._advance()
                tokens.append(Token(TokenType.SEMICOLON, ";", start_line, start_col))
            elif ch == ",":
                self._advance()
                tokens.append(Token(TokenType.COMMA, ",", start_line, start_col))
            elif two_char in _TWO_CHAR_OPS:
                self._advance()
                self._advance()
                tokens.append(Token(TokenType.OP, two_char, start_line, start_col))
            elif ch in _ONE_CHAR_OPS:
                self._advance()
                tokens.append(Token(TokenType.OP, ch, start_line, start_col))
            else:
                raise LexerError(
                    f"Unexpected character {ch!r}",
                    start_line,
                    start_col,
                )


def tokenize(source: str) -> List[Token]:
    """Convenience function to tokenize a policy program string."""
    return Lexer(source).tokenize()

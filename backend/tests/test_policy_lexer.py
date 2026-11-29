"""Unit tests for the EverNote Legacy Policy Language lexer."""

import unittest

from backend.policy.lexer import KEYWORDS, LexerError, Token, TokenType, tokenize


HANDOUT_SAMPLE_POLICY = """DEFAULT MODE PRIVATE SENSITIVITY MEDIUM;
BENEFICIARY maria ROLE ASKER RELATION "Daughter";
BENEFICIARY carlos ROLE TRUSTEE RELATION "Brother";
PROTOCOL NORMAL ALLOW READ_MEMORIES, ASK_AI FOR maria IF STATE IS NORMAL;
ALLOW ACCESS TO ENTRY entry_01 FOR maria;
ALLOW ACCESS TO ENTRY entry_02 FOR maria;
DENY ACCESS TO ENTRY entry_03 FOR maria;
"""


class TestPolicyLexer(unittest.TestCase):
    def test_tokenizes_handout_sample_policy_with_exact_positions(self) -> None:
        tokens = tokenize(HANDOUT_SAMPLE_POLICY)

        self.assertEqual(tokens[-1].type, TokenType.EOF)
        non_eof = tokens[:-1]
        self.assertEqual(len(non_eof), 57)

        # Line 1: DEFAULT MODE PRIVATE SENSITIVITY MEDIUM;
        self.assertEqual(
            non_eof[:6],
            [
                Token(TokenType.KEYWORD, "DEFAULT", 1, 1),
                Token(TokenType.KEYWORD, "MODE", 1, 9),
                Token(TokenType.KEYWORD, "PRIVATE", 1, 14),
                Token(TokenType.KEYWORD, "SENSITIVITY", 1, 22),
                Token(TokenType.KEYWORD, "MEDIUM", 1, 34),
                Token(TokenType.SEMICOLON, ";", 1, 40),
            ],
        )

        # Line 2: BENEFICIARY maria ROLE ASKER RELATION "Daughter";
        self.assertEqual(
            non_eof[6:13],
            [
                Token(TokenType.KEYWORD, "BENEFICIARY", 2, 1),
                Token(TokenType.IDENTIFIER, "maria", 2, 13),
                Token(TokenType.KEYWORD, "ROLE", 2, 19),
                Token(TokenType.KEYWORD, "ASKER", 2, 24),
                Token(TokenType.KEYWORD, "RELATION", 2, 30),
                Token(TokenType.STRING, "Daughter", 2, 39),
                Token(TokenType.SEMICOLON, ";", 2, 49),
            ],
        )

        # Line 4 comma & condition: PROTOCOL NORMAL ALLOW READ_MEMORIES, ASK_AI FOR maria IF STATE IS NORMAL;
        line4_tokens = [t for t in non_eof if t.line == 4]
        self.assertEqual(
            [(t.type, t.value, t.column) for t in line4_tokens],
            [
                (TokenType.KEYWORD, "PROTOCOL", 1),
                (TokenType.KEYWORD, "NORMAL", 10),
                (TokenType.KEYWORD, "ALLOW", 17),
                (TokenType.KEYWORD, "READ_MEMORIES", 23),
                (TokenType.COMMA, ",", 36),
                (TokenType.KEYWORD, "ASK_AI", 38),
                (TokenType.KEYWORD, "FOR", 45),
                (TokenType.IDENTIFIER, "maria", 49),
                (TokenType.KEYWORD, "IF", 55),
                (TokenType.KEYWORD, "STATE", 58),
                (TokenType.KEYWORD, "IS", 64),
                (TokenType.KEYWORD, "NORMAL", 67),
                (TokenType.SEMICOLON, ";", 73),
            ],
        )

        # Line 7: DENY ACCESS TO ENTRY entry_03 FOR maria;
        line7_tokens = [t for t in non_eof if t.line == 7]
        self.assertEqual(
            line7_tokens,
            [
                Token(TokenType.KEYWORD, "DENY", 7, 1),
                Token(TokenType.KEYWORD, "ACCESS", 7, 6),
                Token(TokenType.KEYWORD, "TO", 7, 13),
                Token(TokenType.KEYWORD, "ENTRY", 7, 16),
                Token(TokenType.IDENTIFIER, "entry_03", 7, 22),
                Token(TokenType.KEYWORD, "FOR", 7, 31),
                Token(TokenType.IDENTIFIER, "maria", 7, 35),
                Token(TokenType.SEMICOLON, ";", 7, 40),
            ],
        )

    def test_recognizes_dates_numbers_strings_keywords_and_operators(self) -> None:
        policy = (
            'RELEASE LETTER "Final Note" TO ALL_BENEFICIARIES ON 2030-05-15;\n'
            'RELEASE LETTER "Backup" TO carlos AFTER 90 DAYS;\n'
            'ALLOW ACCESS TO TAG "family" FOR maria IF AGE >= 18 AND DATE != 2025-01-01;\n'
            'TRANSFER CUSTODY TO carlos WHEN INACTIVITY_90_DAYS REQUIRE TWO_TRUSTEES;\n'
        )
        tokens = [t for t in tokenize(policy) if t.type != TokenType.EOF]

        dates = [t for t in tokens if t.type == TokenType.DATE]
        self.assertEqual(
            dates,
            [
                Token(TokenType.DATE, "2030-05-15", 1, 53),
                Token(TokenType.DATE, "2025-01-01", 3, 65),
            ],
        )

        numbers = [t for t in tokens if t.type == TokenType.NUMBER]
        self.assertEqual(
            numbers,
            [
                Token(TokenType.NUMBER, "90", 2, 41),
                Token(TokenType.NUMBER, "18", 3, 50),
            ],
        )

        ops = [t for t in tokens if t.type == TokenType.OP]
        self.assertEqual(
            ops,
            [
                Token(TokenType.OP, ">=", 3, 47),
                Token(TokenType.OP, "!=", 3, 62),
            ],
        )

        strings = [t for t in tokens if t.type == TokenType.STRING]
        self.assertEqual([s.value for s in strings], ["Final Note", "Backup", "family"])

        # Lowercase words matching keyword spelling remain IDENTIFIER (EBNF is case-sensitive)
        lower_tokens = tokenize("maria normal private;")
        self.assertEqual(lower_tokens[0], Token(TokenType.IDENTIFIER, "maria", 1, 1))
        self.assertEqual(lower_tokens[1], Token(TokenType.IDENTIFIER, "normal", 1, 7))
        self.assertEqual(lower_tokens[2], Token(TokenType.IDENTIFIER, "private", 1, 14))

    def test_all_grammar_keywords_recognized(self) -> None:
        source = " ".join(sorted(KEYWORDS))
        tokens = [t for t in tokenize(source) if t.type != TokenType.EOF]
        self.assertEqual(len(tokens), len(KEYWORDS))
        self.assertTrue(all(t.type == TokenType.KEYWORD for t in tokens))

    def test_unknown_character_raises_clear_error_with_location(self) -> None:
        source = "DEFAULT MODE PRIVATE;\nBENEFICIARY maria @ ROLE ASKER;"
        with self.assertRaises(LexerError) as ctx:
            tokenize(source)

        err = ctx.exception
        self.assertEqual(err.line, 2)
        self.assertEqual(err.column, 19)
        self.assertIn("line 2, column 19", str(err))
        self.assertIn("'@'", str(err))

    def test_unterminated_string_raises_clear_error_with_location(self) -> None:
        source = 'BENEFICIARY maria ROLE ASKER RELATION "Daughter;'
        with self.assertRaises(LexerError) as ctx:
            tokenize(source)

        err = ctx.exception
        self.assertEqual(err.line, 1)
        self.assertEqual(err.column, 39)
        self.assertIn("line 1, column 39", str(err))
        self.assertIn("Unterminated string", str(err))

    def test_unterminated_multiline_string_reports_opening_quote_position(self) -> None:
        source = 'DEFAULT MODE PRIVATE;\nBENEFICIARY maria ROLE ASKER RELATION "Daughter\n;'
        with self.assertRaises(LexerError) as ctx:
            tokenize(source)

        err = ctx.exception
        self.assertEqual(err.line, 2)
        self.assertEqual(err.column, 39)
        self.assertIn("line 2, column 39", str(err))

    def test_comments_do_not_corrupt_line_or_column_tracking(self) -> None:
        source = (
            "// Leading comment\n"
            "(* EBNF block comment *) BENEFIT_NAME;"
        )
        tokens = [t for t in tokenize(source) if t.type != TokenType.EOF]
        self.assertEqual(tokens[0], Token(TokenType.IDENTIFIER, "BENEFIT_NAME", 2, 26))
        self.assertEqual(tokens[1], Token(TokenType.SEMICOLON, ";", 2, 38))


if __name__ == "__main__":
    unittest.main()

"""Comprehensive QA test suite for the EverNote Legacy Policy Language lexer."""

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
    def test_01_tokenizes_handout_sample_policy_with_exact_positions(self) -> None:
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

    def test_02_all_grammar_keywords_recognized(self) -> None:
        source = " ".join(sorted(KEYWORDS))
        tokens = [t for t in tokenize(source) if t.type != TokenType.EOF]
        self.assertEqual(len(tokens), len(KEYWORDS))
        self.assertTrue(all(t.type == TokenType.KEYWORD for t in tokens))

    def test_03_identifiers_and_case_sensitivity(self) -> None:
        tokens = [t for t in tokenize("maria entry_01 beneficiary normal;") if t.type != TokenType.EOF]
        self.assertEqual(
            tokens,
            [
                Token(TokenType.IDENTIFIER, "maria", 1, 1),
                Token(TokenType.IDENTIFIER, "entry_01", 1, 7),
                Token(TokenType.IDENTIFIER, "beneficiary", 1, 16),
                Token(TokenType.IDENTIFIER, "normal", 1, 28),
                Token(TokenType.SEMICOLON, ";", 1, 34),
            ],
        )

    def test_04_valid_date_literals_and_numbers(self) -> None:
        policy = (
            'RELEASE LETTER "Final Note" TO ALL_BENEFICIARIES ON 2030-05-15;\n'
            'RELEASE LETTER "Backup" TO carlos AFTER 90 DAYS;\n'
            'ALLOW ACCESS TO TAG "family" FOR maria IF AGE >= 18 AND DATE != 2025-01-01;\n'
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

    def test_05_quoted_strings_including_escapes_and_empty_string(self) -> None:
        policy = 'BENEFICIARY maria ROLE ASKER RELATION "Eldest \\"Daughter\\"";\nALLOW ACCESS TO TAG "" FOR maria;'
        tokens = [t for t in tokenize(policy) if t.type == TokenType.STRING]
        self.assertEqual(
            tokens,
            [
                Token(TokenType.STRING, 'Eldest "Daughter"', 1, 39),
                Token(TokenType.STRING, "", 2, 21),
            ],
        )

    def test_06_all_comparison_operators_and_punctuation(self) -> None:
        tokens = [t for t in tokenize("== != >= <= > < , ;") if t.type != TokenType.EOF]
        self.assertEqual(
            [(t.type, t.value) for t in tokens],
            [
                (TokenType.OP, "=="),
                (TokenType.OP, "!="),
                (TokenType.OP, ">="),
                (TokenType.OP, "<="),
                (TokenType.OP, ">"),
                (TokenType.OP, "<"),
                (TokenType.COMMA, ","),
                (TokenType.SEMICOLON, ";"),
            ],
        )

    def test_07_comments_and_blank_lines_preserve_exact_line_and_column(self) -> None:
        source = (
            "\n"
            "// Double-slash comment\n"
            "   \n"
            "# Hash comment\n"
            "\n"
            "(* EBNF block comment *)   BENEFICIARY maria ROLE TRUSTEE;\n"
            "\n"
            "DEFAULT MODE PRIVATE;\n"
        )
        tokens = [t for t in tokenize(source) if t.type != TokenType.EOF]
        self.assertEqual(
            tokens,
            [
                Token(TokenType.KEYWORD, "BENEFICIARY", 6, 28),
                Token(TokenType.IDENTIFIER, "maria", 6, 40),
                Token(TokenType.KEYWORD, "ROLE", 6, 46),
                Token(TokenType.KEYWORD, "TRUSTEE", 6, 51),
                Token(TokenType.SEMICOLON, ";", 6, 58),
                Token(TokenType.KEYWORD, "DEFAULT", 8, 1),
                Token(TokenType.KEYWORD, "MODE", 8, 9),
                Token(TokenType.KEYWORD, "PRIVATE", 8, 14),
                Token(TokenType.SEMICOLON, ";", 8, 21),
            ],
        )

    def test_08_blank_and_comment_only_policy_returns_only_eof(self) -> None:
        source = "\n   \n// Only comments\n# Another comment\n(* Block *)\n"
        tokens = tokenize(source)
        self.assertEqual(tokens, [Token(TokenType.EOF, "", 6, 1)])

    def test_09_unknown_symbol_raises_error_with_exact_location(self) -> None:
        source = "DEFAULT MODE PRIVATE;\nBENEFICIARY maria @ ROLE ASKER;"
        with self.assertRaises(LexerError) as ctx:
            tokenize(source)

        err = ctx.exception
        self.assertEqual(err.line, 2)
        self.assertEqual(err.column, 19)
        self.assertIn("line 2, column 19", str(err))
        self.assertIn("'@'", str(err))

    def test_10_lone_exclamation_or_dollar_symbol_raises_error(self) -> None:
        with self.assertRaises(LexerError) as ctx:
            tokenize("ALLOW ACCESS TO ENTRY entry_01 FOR $maria;")
        self.assertEqual((ctx.exception.line, ctx.exception.column), (1, 36))

    def test_11_unterminated_string_at_eof_raises_error(self) -> None:
        source = 'BENEFICIARY maria ROLE ASKER RELATION "Daughter;'
        with self.assertRaises(LexerError) as ctx:
            tokenize(source)

        err = ctx.exception
        self.assertEqual(err.line, 1)
        self.assertEqual(err.column, 39)
        self.assertIn("line 1, column 39", str(err))
        self.assertIn("Unterminated string", str(err))

    def test_12_unterminated_string_before_newline_reports_opening_quote(self) -> None:
        source = 'DEFAULT MODE PRIVATE;\nBENEFICIARY maria ROLE ASKER RELATION "Daughter\n;'
        with self.assertRaises(LexerError) as ctx:
            tokenize(source)

        err = ctx.exception
        self.assertEqual(err.line, 2)
        self.assertEqual(err.column, 39)
        self.assertIn("line 2, column 39", str(err))


if __name__ == "__main__":
    unittest.main()

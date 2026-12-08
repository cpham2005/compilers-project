"""Run from the repository root: python3 -B -m unittest discover -s tests -v."""

import unittest

from Lexer import Lexer, TokenT
from parser import Parser


SAMPLE = """! Assignment 3 sample !
@
integer i, max, sum;
@
sum = 0;
i = 1;
get(max);
while (i < max) {
    sum = sum + i;
    i = i + 1;
}
put(sum + max);
"""


class ParserBoundaryTests(unittest.TestCase):
    def assert_valid(self, source):
        with self.subTest(source=source):
            parser = Parser(Lexer(source))
            parser.rat26f()
            self.assertEqual(parser.current_token.type, TokenT.EOF)

    def assert_invalid(self, source, message=""):
        with self.subTest(source=source):
            with self.assertRaisesRegex(SyntaxError, message):
                Parser(Lexer(source)).rat26f()

    def test_boolean_global_declarations(self):
        self.assert_valid('@ boolean flag; @ flag=true;')
        self.assert_valid('@ integer x; boolean flag; @ flag=false;')

    def test_function_definitions_are_rejected(self):
        self.assert_invalid('function f() { return; } @ @ put(1);', 'Function definitions')
        self.assert_invalid('function f(flag boolean) { return flag; } @ @ put(1);', 'Function definitions')

    def test_function_calls_are_rejected(self):
        self.assert_invalid('@ integer x,y; @ x=y(x);', 'Function calls')
        self.assert_invalid('@ integer x; @ put(f(x));', 'Function calls')

    def test_reals_are_rejected(self):
        self.assert_invalid('@ real x; @ put(1);', 'Real types')
        self.assert_invalid('@ integer x; real y; @ put(1);', 'Real types')
        self.assert_invalid('@ @ put(1.5);', 'Real numbers')
        self.assert_invalid('@ integer x; @ x=.25;', 'Real numbers')
        self.assert_invalid('@ @ if(1.5==2.5) put(1); fi', 'Real numbers')

    def test_official_sample(self):
        self.assert_valid(SAMPLE)

    def test_all_statement_forms(self):
        self.assert_valid('@ integer x,y; @ get(x,y); {x=1+2*3;} if(x>=y) put(x); else return; fi while(x!=y) x=x-1; return x;')
        self.assert_valid('@ @ put(-(2+3)*4/5);')
        self.assert_valid('@ @ return;')

    def test_trailing_tokens_are_rejected(self):
        for suffix in ('@', '$', 'else', 'fi', '}', ';', '123', 'boolean', '! unfinished comment'):
            self.assert_invalid('@ integer x; @ x=1; ' + suffix)

    def test_unknown_tokens_inside_program(self):
        for source in ('@ integer x; @ x=$;', '@ integer x; @ $ x=1;', '@ integer $; @ put(1);'):
            self.assert_invalid(source)

    def test_empty_or_truncated_programs(self):
        for source in (
            '', ' ', '! comment !', '@', '@ @', 'function', 'function f',
            '@ boolean', '@ boolean flag', '@ boolean flag,',
            '@ integer x; @ x', '@ integer x; @ x=',
            '@ integer x; @ x=1', '@ integer x; @ x=1+',
            '@ integer x; @ x=(1',
            '@ @ get', '@ @ get(', '@ integer x; @ get(x', '@ integer x; @ get(x)',
            '@ @ put(', '@ @ put(1', '@ @ put(1)',
            '@ @ return', '@ @ return 1', '@ @ { return;',
            '@ integer x; @ if(x==1) return;', '@ integer x; @ if(x==1) return; else',
            '@ @ while', '@ integer x; @ while(x', '@ integer x; @ while(x<1',
            '@ integer x; @ while(x<1)', '@ integer x; @ while(x<1) x=1',
        ):
            self.assert_invalid(source)

    def test_missing_required_parts(self):
        for source in (
            '@ integer x; @ x=;', '@ @ put();', '@ @ if() return; fi',
            '@ @ while() return;', '@ @ get();', '@ @ {}',
        ):
            self.assert_invalid(source)

    def test_eof_is_stable_after_exhaustion(self):
        parser = Parser(Lexer('@ @ put(1);'))
        parser.rat26f()
        for _ in range(3):
            self.assertEqual(parser.next_token().type, TokenT.EOF)

    def test_empty_stream_returns_eof(self):
        parser = Parser(Lexer(''))
        self.assertEqual(parser.next_token().type, TokenT.EOF)
        self.assertEqual(parser.next_token().type, TokenT.EOF)

    def test_comments_and_complete_input(self):
        self.assert_valid('! start ! @ @ put(1); ! end !')
        self.assert_invalid('@ @ put(1); ! comment ! $')


if __name__ == '__main__':
    unittest.main()

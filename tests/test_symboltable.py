"""Tests for Assignment 3 symbol table handling and type checking."""

import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

from Lexer import Lexer
from main import main
from parser import Parser
from symboltable import SymbolTable


class SymbolTableTests(unittest.TestCase):
    def parse(self, source):
        parser = Parser(Lexer(source))
        parser.rat26f()
        return parser.symbols

    def test_addresses_and_types(self):
        symbols = self.parse('@ integer i, max, sum; boolean Ready; @ sum=0;')
        self.assertEqual(symbols.get_entry('i')['address'], 10000)
        self.assertEqual(symbols.get_entry('max')['address'], 10001)
        self.assertEqual(symbols.get_entry('sum')['address'], 10002)
        self.assertEqual(symbols.get_entry('ready')['address'], 10003)
        self.assertEqual(symbols.get_entry('ready')['type'], 'boolean')
        self.assertEqual(symbols.get_entry('ready')['lexeme'], 'Ready')
        self.assertEqual(symbols.get_entry('sum')['type'], 'integer')

    def test_addresses_reset_for_each_program(self):
        self.parse('@ integer a,b; @ a=1;')
        symbols = self.parse('@ integer c; @ c=2;')
        self.assertEqual(symbols.get_entry('c')['address'], 10000)
        self.assertFalse(symbols.lookup('a'))

    def test_case_insensitive_lookup_and_use(self):
        symbols = self.parse('@ integer Count; boolean Ready; @ get(COUNT); count=Count+1; READY=true; put(cOuNt); if(ready==true) put(READY); fi')
        self.assertTrue(symbols.lookup('count'))
        self.assertTrue(symbols.lookup('COUNT'))
        self.assertEqual(symbols.get_entry('COUNT'), symbols.get_entry('Count'))
        self.assertEqual(len(symbols.table), 2)

    def test_duplicate_identifiers(self):
        for source in (
            '@ integer x,x; @ put(1);',
            '@ integer x; boolean x; @ put(1);',
            '@ integer X,x; @ put(1);',
        ):
            with self.subTest(source=source):
                with self.assertRaisesRegex(SyntaxError, 'already in table'):
                    self.parse(source)

    def test_undeclared_identifiers(self):
        for source in (
            '@ @ x=1;',
            '@ integer x; @ x=y;',
            '@ @ put(x);',
            '@ integer x; @ get(x,y);',
            '@ @ if(x==1) put(2); fi',
        ):
            with self.subTest(source=source):
                with self.assertRaisesRegex(SyntaxError, 'used without being declared'):
                    self.parse(source)

    def test_type_mismatches(self):
        for source in (
            '@ integer x; @ x=true;',
            '@ boolean flag; @ flag=1;',
            '@ integer x; @ x=1+true;',
            '@ @ if(1==false) put(1); fi',
        ):
            with self.subTest(source=source):
                with self.assertRaisesRegex(SyntaxError, 'Type mismatch'):
                    self.parse(source)

    def test_boolean_arithmetic_is_rejected(self):
        for expression in ('true+false', 'true-false', 'true*false', 'true/false', '-true', '-(false)'):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(SyntaxError, 'only allowed on integers'):
                    self.parse('@ @ put(' + expression + ');')

    def test_valid_integer_and_boolean_expressions(self):
        self.parse('@ integer x,y; boolean a,b; @ x=-(2+3)*4/5; y=x-1; a=true; b=(a); if(a==b) put(b); fi')

    def test_printout(self):
        symbols = SymbolTable()
        symbols.insert('Count', 'integer')
        symbols.insert('Ready', 'boolean')

        output = StringIO()
        symbols.printout(output)
        lines = output.getvalue().splitlines()
        self.assertEqual(lines[0].split(), ['Identifier', 'Memory', 'Location', 'Type'])
        self.assertEqual(lines[1].split(), ['Count', '10000', 'integer'])
        self.assertEqual(lines[2].split(), ['Ready', '10001', 'boolean'])

        console = StringIO()
        with redirect_stdout(console):
            symbols.printout()
        self.assertEqual(console.getvalue(), output.getvalue())

    def test_main_writes_symbol_table_for_valid_programs(self):
        # Use temporary inputs so the group's checked-in outputs are not changed.
        original = os.getcwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                with open('test1.txt', 'w') as file:
                    file.write('@ integer Count; boolean Ready; @ Count=1; Ready=true;')
                with open('test2.txt', 'w') as file:
                    file.write('@ integer X; @ x=2;')
                with open('test3.txt', 'w') as file:
                    file.write('@ integer x; @ x=true;')

                main()

                with open('output1.txt', encoding='utf-8') as file:
                    output = file.read()
                self.assertIn('Assembly Code Listing', output)
                self.assertIn(['1', 'PUSHI', '1'], [line.split() for line in output.splitlines()])
                self.assertIn('Symbol Table', output)
                self.assertIn(['Count', '10000', 'integer'], [line.split() for line in output.splitlines()])
                self.assertIn(['Ready', '10001', 'boolean'], [line.split() for line in output.splitlines()])

                with open('output2.txt', encoding='utf-8') as file:
                    output = file.read()
                self.assertIn(['X', '10000', 'integer'], [line.split() for line in output.splitlines()])

                with open('output3.txt', encoding='utf-8') as file:
                    output = file.read()
                self.assertIn('Syntax Error: Type mismatch', output)
                self.assertNotIn('Assembly Code Listing', output)
                self.assertNotIn('Symbol Table', output)
            finally:
                os.chdir(original)


if __name__ == '__main__':
    unittest.main()

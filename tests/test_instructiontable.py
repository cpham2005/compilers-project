"""Tests for the instruction table and expression code generation."""

import unittest
from io import StringIO

from Lexer import Lexer, TokenT
from instructiontable import InstructionTable
from parser import Parser


class InstructionTableTests(unittest.TestCase):
    def test_instruction_addresses_and_printout(self):
        instructions = InstructionTable()
        self.assertEqual(instructions.next_address(), 1)
        self.assertEqual(instructions.emit("PUSHI", 0), 1)
        self.assertEqual(instructions.emit("POPM", 10000), 2)
        self.assertEqual(instructions.emit("PUSHM", 10000), 3)
        self.assertEqual(instructions.emit("STDOUT"), 4)

        output = StringIO()
        instructions.printout(output)
        self.assertEqual([line.split() for line in output.getvalue().splitlines()],
                         [["1", "PUSHI", "0"], ["2", "POPM", "10000"],
                          ["3", "PUSHM", "10000"], ["4", "STDOUT"]])

    def test_all_allowed_instructions(self):
        instructions = InstructionTable()
        for op, operand in (("PUSHI", 1), ("PUSHM", 10000), ("POPM", 10000),
                            ("JUMPZ", 1), ("JUMP", 1)):
            instructions.emit(op, operand)
        for op in ("STDOUT", "STDIN", "ADD", "SUB", "MUL", "DIV",
                   "GRT", "LES", "EQU", "NEQ", "GEQ", "LEQ", "LABEL"):
            instructions.emit(op)

        self.assertEqual(len(instructions.table), 18)
        instructions.printout(StringIO())

    def test_jump_backpatching(self):
        instructions = InstructionTable()
        start = instructions.emit("LABEL")
        jump = instructions.emit("JUMPZ")
        instructions.emit("JUMP", start)
        end = instructions.next_address()
        instructions.emit("LABEL")
        instructions.backpatch(jump, end)
        self.assertEqual(instructions.table[jump - 1]["operand"], 4)
        self.assertEqual(instructions.table[2]["operand"], 1)
        instructions.printout(StringIO())

    def test_invalid_instructions(self):
        instructions = InstructionTable()
        for op, operand in (("NEG", None), ("PUSHI", None), ("PUSHM", "x"),
                            ("ADD", 1), ("JUMP", 0)):
            with self.subTest(op=op):
                with self.assertRaises(ValueError):
                    instructions.emit(op, operand)
        self.assertEqual(instructions.next_address(), 1)

    def test_invalid_jumps(self):
        instructions = InstructionTable()
        instructions.emit("LABEL")
        jump = instructions.emit("JUMPZ")
        with self.assertRaises(ValueError):
            instructions.printout(StringIO())
        with self.assertRaises(ValueError):
            instructions.backpatch(1, 2)
        with self.assertRaises(ValueError):
            instructions.backpatch(3, 1)
        with self.assertRaises(ValueError):
            instructions.backpatch(jump, 0)
        instructions.backpatch(jump, 10)
        with self.assertRaises(ValueError):
            instructions.printout(StringIO())

    def test_capacity(self):
        instructions = InstructionTable()
        for i in range(1000):
            self.assertEqual(instructions.emit("PUSHI", i), i + 1)
        self.assertEqual(instructions.next_address(), 1001)
        output = StringIO()
        instructions.printout(output)
        self.assertEqual(len(output.getvalue().splitlines()), 1000)


class ExpressionTests(unittest.TestCase):
    def compile_expression(self, source, declarations=()):
        parser = Parser(Lexer(source))
        for lexeme, id_type in declarations:
            parser.symbols.insert(lexeme, id_type)
        parser.next_token()
        id_type = parser.expression()
        self.assertEqual(parser.current_token.type, TokenT.EOF)
        return id_type, [(entry["op"], entry["operand"]) for entry in parser.instructions.table]

    def test_constants(self):
        self.assertEqual(self.compile_expression("42"), ("integer", [("PUSHI", 42)]))
        self.assertEqual(self.compile_expression("true"), ("boolean", [("PUSHI", 1)]))
        self.assertEqual(self.compile_expression("false"), ("boolean", [("PUSHI", 0)]))

    def test_variables_and_precedence(self):
        self.assertEqual(self.compile_expression("a + B * 2", [("A", "integer"), ("b", "integer")]),
                         ("integer", [("PUSHM", 10000), ("PUSHM", 10001),
                                      ("PUSHI", 2), ("MUL", None), ("ADD", None)]))

    def test_parentheses(self):
        self.assertEqual(self.compile_expression("(2+3)*4"),
                         ("integer", [("PUSHI", 2), ("PUSHI", 3), ("ADD", None),
                                      ("PUSHI", 4), ("MUL", None)]))

    def test_subtraction_and_division(self):
        self.assertEqual(self.compile_expression("20-5-3"),
                         ("integer", [("PUSHI", 20), ("PUSHI", 5), ("SUB", None),
                                      ("PUSHI", 3), ("SUB", None)]))
        self.assertEqual(self.compile_expression("24/6/2"),
                         ("integer", [("PUSHI", 24), ("PUSHI", 6), ("DIV", None),
                                      ("PUSHI", 2), ("DIV", None)]))

    def test_unary_minus(self):
        self.assertEqual(self.compile_expression("-(2+3)*4"),
                         ("integer", [("PUSHI", 0), ("PUSHI", 2), ("PUSHI", 3),
                                      ("ADD", None), ("SUB", None), ("PUSHI", 4), ("MUL", None)]))
        self.assertEqual(self.compile_expression("5*-x", [("x", "integer")]),
                         ("integer", [("PUSHI", 5), ("PUSHI", 0), ("PUSHM", 10000),
                                      ("SUB", None), ("MUL", None)]))

    def test_expression_errors(self):
        for source in ("true+false", "1+true", "-false", "x+1", "3.5", "f(x)"):
            with self.subTest(source=source):
                with self.assertRaises(SyntaxError):
                    self.compile_expression(source)

    def test_large_expression(self):
        id_type, instructions = self.compile_expression("+".join(["1"] * 501))
        self.assertEqual(id_type, "integer")
        self.assertEqual(len(instructions), 1001)
        self.assertEqual(instructions[-1], ("ADD", None))

    def test_expression_in_program(self):
        parser = Parser(Lexer("@ integer a,b; @ put(a+b*2);"))
        parser.rat26f()
        instructions = [(entry["op"], entry["operand"]) for entry in parser.instructions.table]
        self.assertEqual(instructions[:5], [("PUSHM", 10000), ("PUSHM", 10001), ("PUSHI", 2),
                                           ("MUL", None), ("ADD", None)])


if __name__ == '__main__':
    unittest.main()

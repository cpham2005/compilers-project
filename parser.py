from Lexer import *
from symboltable import SymbolTable

class Parser:
    def __init__(self, lexer):
        self.lexer = lexer
        self.current_token = None
        self.output = []
        self.symbols = SymbolTable()

    def next_token(self):
        self.current_token = self.lexer.next_token()

        if self.current_token.type != TokenT.EOF:
            self.output.append(
                f"Token: {self.current_token.type.value} "
                f"Lexeme: {self.current_token.value}"
            )

        return self.current_token

    def production(self, text):
        self.output.append(f"   {text}")

    # R1
    def rat26f(self):
        self.next_token()
        self.production("<Rat26F> -> <Opt Function Definitions> @ <Opt Declaration List> @ <Statement List>")

        self.opt_function_definitions()

        if self.current_token is not None and self.current_token.value == "@":
            self.next_token()
        else:
            raise SyntaxError("Expected @")

        self.opt_declaration_list()

        if self.current_token is not None and self.current_token.value == "@":
            self.next_token()
        else:
            raise SyntaxError("Expected @")

        self.statement_list()

        if self.current_token.type != TokenT.EOF:
            raise SyntaxError("Expected end of input")

    # R2
    def opt_function_definitions(self):
        if self.current_token.value == "function":
            self.production("<Opt Function Definitions> -> <Function Definitions>")
            self.function_definitions()
        else:
            self.production("<Opt Function Definitions> -> <Empty>")
            self.empty()

    # R3
    def function_definitions(self):
        self.function()

        if self.current_token.value == "function":
            self.production("<Function Definitions> -> <Function> <Function Definitions>")
            self.function_definitions()
        else:
            self.production("<Function Definitions> -> <Function>")

    # R4
    def function(self):
        self.production("<Function> -> function <Identifier> ( <Opt Parameter List> ) <Opt Declaration List> <Body>")
        self.next_token()

        if self.current_token.type == TokenT.IDENTIFIER:
            self.next_token()
        else:
            raise SyntaxError("Expected identifier")

        if self.current_token.value == "(":
            self.next_token()
        else:
            raise SyntaxError("Expected (")

        self.opt_parameter_list()

        if self.current_token.value == ")":
            self.next_token()
        else:
            raise SyntaxError("Expected )")

        self.opt_declaration_list()
        self.body()

    # R5
    def opt_parameter_list(self):
        if self.current_token.type == TokenT.IDENTIFIER:
            self.production("<Opt Parameter List> -> <Parameter List>")
            self.parameter_list()
        else:
            self.production("<Opt Parameter List> -> <Empty>")
            self.empty()

    # R6
    def parameter_list(self):
        self.parameter()

        if self.current_token.value == ",":
            self.production("<Parameter List> -> <Parameter> , <Parameter List>")
            self.next_token()
            self.parameter_list()
        else:
            self.production("<Parameter List> -> <Parameter>")

    # R7
    def parameter(self):
        self.production("<Parameter> -> <IDs> <Qualifier>")
        self.ids()
        self.qualifier()

    # R8
    def qualifier(self):
        self.production("<Qualifier> -> integer | boolean | real")

        if self.current_token.value in ["integer", "boolean", "real"]:
            self.next_token()
        else:
            raise SyntaxError("Expected qualifier")

    # R9
    def body(self):
        self.production("<Body> -> { <Statement List> }")

        if self.current_token.value == "{":
            self.next_token()
        else:
            raise SyntaxError("Expected {")

        self.statement_list()

        if self.current_token.value == "}":
            self.next_token()
        else:
            raise SyntaxError("Expected }")

    # R10
    def opt_declaration_list(self):
        if self.current_token.value in ["integer", "boolean", "real"]:
            self.production("<Opt Declaration List> -> <Declaration List>")
            self.declaration_list()
        else:
            self.production("<Opt Declaration List> -> <Empty>")
            self.empty()

    # R11
    def declaration_list(self):
        self.declaration()

        if self.current_token.value == ";":
            self.next_token()
        else:
            raise SyntaxError("Expected ;")

        if self.current_token.value in ["integer", "boolean", "real"]:
            self.production("<Declaration List> -> <Declaration> ; <Declaration List>")
            self.declaration_list()
        else:
            self.production("<Declaration List> -> <Declaration> ;")

    # R12
    def declaration(self):
        self.production("<Declaration> -> <Qualifier> <IDs>")
        id_type = self.current_token.value      # integer or boolean
        self.qualifier()
        self.ids(declare = True, id_type = id_type)     # declare acts as a boolean to tell what it does to the identifier

    # R13
    def ids(self, declare = False, id_type = None):     # default
        if self.current_token.type == TokenT.IDENTIFIER:
            lexeme = self.current_token.value
            if declare:
                self.symbols.insert(lexeme, id_type)     # insert lexeme into table
            else:
                self.symbols.get_entry(lexeme)       # error if not declared
            self.next_token()
        else:
            raise SyntaxError("Expected identifier")

        if self.current_token.value == ",":
            self.production("<IDs> -> <Identifier> , <IDs>")
            self.next_token()
            self.ids(declare, id_type)
        else:
            self.production("<IDs> -> <Identifier>")

    # R14
    def statement_list(self):
        self.statement()

        if self.current_token is not None and (
            self.current_token.type == TokenT.IDENTIFIER or
            self.current_token.value in ["{", "if", "return", "put", "get", "while"]
        ):
            self.production("<Statement List> -> <Statement> <Statement List>")
            self.statement_list()
        else:
            self.production("<Statement List> -> <Statement>")

    # R15
    def statement(self):
        if self.current_token.type == TokenT.IDENTIFIER:
            self.production("<Statement> -> <Assign>")
            self.assign()
        elif self.current_token.value == "{":
            self.production("<Statement> -> <Compound>")
            self.compound()
        elif self.current_token.value == "if":
            self.production("<Statement> -> <If>")
            self.p_if()
        elif self.current_token.value == "return":
            self.production("<Statement> -> <Return>")
            self.p_return()
        elif self.current_token.value == "put":
            self.production("<Statement> -> <Print>")
            self.p_print()
        elif self.current_token.value == "get":
            self.production("<Statement> -> <Scan>")
            self.scan()
        elif self.current_token.value == "while":
            self.production("<Statement> -> <While>")
            self.p_while()
        else:
            raise SyntaxError("Expected Statement")

    # R16
    def compound(self):
        self.production("<Compound> -> { <Statement List> }")

        if self.current_token.value == "{":
            self.next_token()
        else:
            raise SyntaxError("Expected {")

        self.statement_list()

        if self.current_token.value == "}":
            self.next_token()
        else:
            raise SyntaxError("Expected }")

    # R17
    def assign(self):
        self.production("<Assign> -> <Identifier> = <Expression> ;")

        if self.current_token.type == TokenT.IDENTIFIER:
            target = self.current_token.value
            entry = self.symbols.get_entry(target)      # error if not declared
            token_type = entry["type"]
            self.next_token()
        else:
            raise SyntaxError("Expected identifier")

        if self.current_token.value == "=":
            self.next_token()
        else:
            raise SyntaxError("Expected =")

        expression_type = self.expression()
        if token_type != expression_type:
            raise SyntaxError(f"Type mismatch: cannot assign {expression_type} to {token_type} '{target}'")

        if self.current_token.value == ";":
            self.next_token()
        else:
            raise SyntaxError("Expected ;")

    # R18
    def p_if(self):
        if self.current_token.value == "if":
            self.next_token()
        else:
            raise SyntaxError("Expected if")

        if self.current_token.value == "(":
            self.next_token()
        else:
            raise SyntaxError("Expected (")

        self.condition()

        if self.current_token.value == ")":
            self.next_token()
        else:
            raise SyntaxError("Expected )")

        self.statement()

        if self.current_token.value == "else":
            self.production("<If> -> if ( <Condition> ) <Statement> else <Statement> fi")
            self.next_token()
            self.statement()
        else:
            self.production("<If> -> if ( <Condition> ) <Statement>")

        if self.current_token.value == "fi":
            self.next_token()
        else:
            raise SyntaxError("Expected fi")

    # R19
    def p_return(self):
        if self.current_token.value == "return":
            self.next_token()
        else:
            raise SyntaxError("Expected return")

        if self.current_token.value != ";":
            self.production("<Return> -> return <Expression> ;")
            self.expression()
        else:
            self.production("<Return> -> return ;")

        if self.current_token.value == ";":
            self.next_token()
        else:
            raise SyntaxError("Expected ;")

    # R20
    def p_print(self):
        self.production("<Print> -> put ( <Expression> ) ;")

        if self.current_token.value == "put":
            self.next_token()
        else:
            raise SyntaxError("Expected put")

        if self.current_token.value == "(":
            self.next_token()
        else:
            raise SyntaxError("Expected (")

        self.expression()

        if self.current_token.value == ")":
            self.next_token()
        else:
            raise SyntaxError("Expected )")

        if self.current_token.value == ";":
            self.next_token()
        else:
            raise SyntaxError("Expected ;")

    # R21
    def scan(self):
        self.production("<Scan> -> get ( <IDs> ) ;")

        if self.current_token.value == "get":
            self.next_token()
        else:
            raise SyntaxError("Expected get")

        if self.current_token.value == "(":
            self.next_token()
        else:
            raise SyntaxError("Expected (")

        self.ids()

        if self.current_token.value == ")":
            self.next_token()
        else:
            raise SyntaxError("Expected )")

        if self.current_token.value == ";":
            self.next_token()
        else:
            raise SyntaxError("Expected ;")

    # R22
    def p_while(self):
        self.production("<While> -> while ( <Condition> ) <Statement>")

        if self.current_token is not None and self.current_token.value == "while":
            self.next_token()
        else:
            raise SyntaxError("Expected while")

        if self.current_token is not None and self.current_token.value == "(":
            self.next_token()
        else:
            raise SyntaxError("Expected (")

        self.condition()

        if self.current_token is not None and self.current_token.value == ")":
            self.next_token()
        else:
            raise SyntaxError("Expected )")

        if self.current_token is None or self.current_token.type == TokenT.EOF:
            raise SyntaxError("Expected Statement")

        self.statement()

    # R23
    def condition(self):
        self.production("<Condition> -> <Expression> <Relop> <Expression>")
        left = self.expression()
        self.relop()
        right = self.expression()
        if left != right:
            raise SyntaxError(f"Type mismatch in condition: {left} and {right}")

    # R24
    def relop(self):
        if self.current_token is not None and self.current_token.value in ["==", "!=", ">", "<", "<=", ">="]:
            self.production("<Relop> -> == | != | > | < | <= | >=")
            self.next_token()
        else:
            raise SyntaxError("Expected relational operator")

    # left and right check for arithmetic
    def check_arithmetic(self, left, right):
        if left != right:
            raise SyntaxError(f"Type mismatch: {left} and {right}")
        if left != "integer":
            raise SyntaxError("Arithmetic is only allowed on integers")

    # R25a
    def expression(self):
        self.production("<Expression> -> <Term> <Expression Prime>")
        left = self.term()
        return self.expression_prime(left)

    # R25b
    def expression_prime(self, left):
        if self.current_token is not None and self.current_token.value in ("+", "-"):
            op = self.current_token.value
            self.production(f"<Expression Prime> -> {op} <Term> <Expression Prime>")
            self.next_token()
            right = self.term()
            self.check_arithmetic(left, right)
            return self.expression_prime(left)
        self.production("<Expression Prime> -> <Empty>")
        self.empty()
        return left

    # R26a
    def term(self):
        self.production("<Term> -> <Factor> <Term Prime>")
        left = self.factor()
        return self.term_prime(left)

    # R26b
    def term_prime(self, left):
        if self.current_token is not None and self.current_token.value in ("*", "/"):
            op = self.current_token.value
            self.production(f"<Term Prime> -> {op} <Factor> <Term Prime>")
            self.next_token()
            right = self.factor()
            self.check_arithmetic(left, right)
            return self.term_prime(left)
        self.production("<Term Prime> -> <Empty>")
        self.empty()
        return left

    # R27
    def factor(self):
        negative = False        # no minus
        if self.current_token is not None and self.current_token.value == "-":
            self.production("<Factor> -> - <Primary>")
            negative = True
            self.next_token()
        else:
            self.production("<Factor> -> <Primary>")

        
        t = self.primary()
        if negative and t != "integer":
            raise SyntaxError("'-' is only allowed on integers")
        return t

    # R28
    def primary(self):
        if self.current_token is None or self.current_token.type == TokenT.EOF:
            raise SyntaxError("Expected primary")

        if self.current_token.type == TokenT.IDENTIFIER:
            lexeme = self.current_token.value
            entry = self.symbols.get_entry(lexeme)      # error if not declared
            self.next_token()

            if self.current_token is not None and self.current_token.value == "(":
                self.production("<Primary> -> <Identifier> ( <IDs> )")
                self.next_token()
                self.ids()

                if self.current_token is not None and self.current_token.value == ")":
                    self.next_token()
                else:
                    raise SyntaxError("Expected )")
            else:
                self.production("<Primary> -> <Identifier>")
            return entry["type"]

        elif self.current_token.type == TokenT.INTEGER:
            self.production("<Primary> -> <Integer>")
            self.next_token()
            return "integer"

        elif self.current_token.type == TokenT.REAL:
            self.production("<Primary> -> <Real>")
            self.next_token()
            # not in simplified RAT26F

        elif self.current_token.value in ["true", "false"]:
            self.production("<Primary> -> true | false")
            self.next_token()
            return "boolean"

        elif self.current_token.value == "(":
            self.production("<Primary> -> ( <Expression> )")
            self.next_token()
            t = self.expression()

            if self.current_token is not None and self.current_token.value == ")":
                self.next_token()
            else:
                raise SyntaxError("Expected )")
            return t 

        else:
            raise SyntaxError("Expected primary")

    # R29
    def empty(self):
        self.production("<Empty> -> ε")

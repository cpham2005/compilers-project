from Lexer import *
from parser import *

def main():
    tests = [("test1.txt", "output1.txt"), ("test2.txt", "output2.txt"), ("test3.txt", "output3.txt")]

    for test, output in tests:
        with open(test, "r", encoding="utf-8") as file:
            sourcecode = file.read()

        lexer = Lexer(sourcecode)
        parser = Parser(lexer)

        valid = True
        try:
            parser.rat26f()
        except SyntaxError as error:
            parser.output.append(f"Syntax Error: {error}")
            valid = False

        with open(output, "w", encoding="utf-8") as file:
            for line in parser.output:
                file.write(line + "\n")
            if valid:
                file.write("\nAssembly Code Listing\n")
                parser.instructions.printout(file)
                file.write("\nSymbol Table\n")
                parser.symbols.printout(file)
                
if __name__ == "__main__":
    main()

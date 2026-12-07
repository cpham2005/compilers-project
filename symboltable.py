class SymbolTable:
    def __init__(self):
        self.table = {}
        self.Memory_address = 10000     # address start at 10000

    def lookup(self, lexeme):
        return lexeme in self.table     # return True if lexeme already in table

    def insert(self, lexeme, id_type):
        if self.lookup(lexeme):
            raise SyntaxError(f"Identifier '{lexeme}' already in table")
        self.table[lexeme] = {"address": self.Memory_address, "type": id_type}      # insert lexeme
        self.Memory_address += 1

    def get_entry(self, lexeme):
        if not self.lookup(lexeme):
            raise SyntaxError(f"Identifier '{lexeme}' used without being declared")     #
        return self.table[lexeme]

    def printout(self):
        print(f"{'Identifier':<15} {'Memory Location':<17} Type")
        for lexeme, info in self.table.items():
            print(f"{lexeme:<15} {info['address']:<17} {info['type']}")

class SymbolTable:
    def __init__(self):
        self.table = {}
        self.Memory_address = 10000     # address start at 10000

    def lookup(self, lexeme):
        return lexeme.lower() in self.table     # identifiers are not case sensitive

    def insert(self, lexeme, id_type):
        if self.lookup(lexeme):
            raise SyntaxError(f"Identifier '{lexeme}' already in table")
        # use lowercase for lookup, but keep the original lexeme for the listing
        self.table[lexeme.lower()] = {"lexeme": lexeme, "address": self.Memory_address, "type": id_type}
        self.Memory_address += 1

    def get_entry(self, lexeme):
        if not self.lookup(lexeme):
            raise SyntaxError(f"Identifier '{lexeme}' used without being declared")     #
        return self.table[lexeme.lower()]

    def printout(self, file = None):
        print(f"{'Identifier':<15} {'Memory Location':<17} Type", file = file)
        for info in self.table.values():
            print(f"{info['lexeme']:<15} {info['address']:<17} {info['type']}", file = file)

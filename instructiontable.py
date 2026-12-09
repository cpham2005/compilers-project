OPERAND_INSTRUCTIONS = {"PUSHI", "PUSHM", "POPM", "JUMPZ", "JUMP"}
OTHER_INSTRUCTIONS = {"STDOUT", "STDIN", "ADD", "SUB", "MUL", "DIV",
                      "GRT", "LES", "EQU", "NEQ", "GEQ", "LEQ", "LABEL"}
JUMP_INSTRUCTIONS = {"JUMPZ", "JUMP"}


class InstructionTable:
    def __init__(self):
        self.table = []

    def next_address(self):
        return len(self.table) + 1     # instruction addresses start at 1

    def emit(self, op, operand = None):
        if op in OPERAND_INSTRUCTIONS:
            if operand is None and op not in JUMP_INSTRUCTIONS:
                raise ValueError(f"{op} requires an operand")
            if operand is not None and not isinstance(operand, int):
                raise ValueError(f"{op} requires an integer operand")
        elif op in OTHER_INSTRUCTIONS:
            if operand is not None:
                raise ValueError(f"{op} does not take an operand")
        else:
            raise ValueError(f"Invalid instruction '{op}'")

        if op in JUMP_INSTRUCTIONS and operand is not None and operand < 1:
            raise ValueError("Invalid jump address")

        address = self.next_address()
        self.table.append({"op": op, "operand": operand})
        return address     # save this address if a jump needs to be backpatched

    def backpatch(self, address, target):
        if not isinstance(address, int) or not 1 <= address < self.next_address():
            raise ValueError("Invalid instruction address")
        if self.table[address - 1]["op"] not in JUMP_INSTRUCTIONS:
            raise ValueError("Can only backpatch a jump instruction")
        if not isinstance(target, int) or target < 1:
            raise ValueError("Invalid jump address")

        self.table[address - 1]["operand"] = target

    def printout(self, file = None):
        # all jumps must have a valid destination before printing the listing
        for instruction in self.table:
            if instruction["op"] in JUMP_INSTRUCTIONS:
                target = instruction["operand"]
                if target is None or target >= self.next_address():
                    raise ValueError("Unresolved jump address")

        for address, instruction in enumerate(self.table, 1):
            op = instruction["op"]
            operand = instruction["operand"]
            if operand is None:
                print(f"{address:<6} {op}", file = file)
            else:
                print(f"{address:<6} {op:<7} {operand}", file = file)

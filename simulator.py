import re

REGISTER_NAMES = [
    "zero", "at", "v0", "v1",
    "a0", "a1", "a2", "a3",
    "t0", "t1", "t2", "t3",
    "t4", "t5", "t6", "t7",
    "s0", "s1", "s2", "s3",
    "s4", "s5", "s6", "s7",
    "t8", "t9", "k0", "k1",
    "gp", "sp", "fp", "ra",
]


class MIPSCPU:
    TEXT_BASE = 0x00400000
    MEMORY_BASE = 4096
    MEMORY_SIZE = 4096

    def __init__(self):
        self.program = []
        self.labels = {}
        self.reset()

    def reset(self):
        self.registers = [0] * 32
        self.memory = {}
        self.pc = self.TEXT_BASE
        self.steps = 0

    @property
    def finished(self):
        return self.pc == self.TEXT_BASE + 4 * len(self.program)

    def register_number(self, name):
        if not name.startswith("$"):
            raise ValueError(f"Invalid register: {name}")

        name = name[1:]

        if name in REGISTER_NAMES:
            return REGISTER_NAMES.index(name)

        if name.isdigit() and 0 <= int(name) < 32:
            return int(name)

        if name == "s8":
            return 30

        raise ValueError(f"Invalid register: ${name}")

    def number(self, text):
        if not re.fullmatch(
            r"[+-]?(?:0[xX][0-9a-fA-F]+|[0-9]+)", text
        ):
            raise ValueError(f"Invalid integer: {text}")

        base = 16 if "x" in text.lower() else 10
        return int(text, base)

    def immediate(self, text):
        value = self.number(text)
        if not -32768 <= value <= 32767:
            raise ValueError("Immediate outside signed 16-bit range")
        return value

    def signed32(self, value):
        value &= 0xFFFFFFFF
        return value if value < 0x80000000 else value - 0x100000000

    def checked_result(self, value):
        if not -(2**31) <= value < 2**31:
            raise ValueError("Signed 32-bit overflow")
        return value

    def memory_address(self, address):
        if address % 4 != 0:
            raise ValueError(f"Unaligned memory address: {address}")

        end = self.MEMORY_BASE + self.MEMORY_SIZE
        if not self.MEMORY_BASE <= address <= end - 4:
            raise ValueError(f"Memory address out of range: {address}")

        return address

    def decode(self, text, labels):
        parts = text.replace(",", " ").split()
        operation = parts[0]
        args = parts[1:]

        three_registers = {"add", "sub", "and", "or", "slt"}

        if operation in three_registers and len(args) == 3:
            operands = tuple(self.register_number(x) for x in args)

        elif operation == "addi" and len(args) == 3:
            operands = (
                self.register_number(args[0]),
                self.register_number(args[1]),
                self.immediate(args[2]),
            )

        elif operation in ("lw", "sw") and len(args) == 2:
            match = re.fullmatch(r"([^()]+)\((\$[^()]+)\)", args[1])
            if not match:
                raise ValueError("Expected offset($register)")

            operands = (
                self.register_number(args[0]),
                self.immediate(match.group(1)),
                self.register_number(match.group(2)),
            )

        elif operation in ("beq", "bne") and len(args) == 3:
            if args[2] not in labels:
                raise ValueError(f"Unknown label: {args[2]}")

            operands = (
                self.register_number(args[0]),
                self.register_number(args[1]),
                labels[args[2]],
            )

        elif operation == "j" and len(args) == 1:
            if args[0] not in labels:
                raise ValueError(f"Unknown label: {args[0]}")
            operands = (labels[args[0]],)

        else:
            raise ValueError(
                f"Unsupported instruction or wrong operands: {text}"
            )

        return operation, operands

    def load_program(self, source):
        labels = {}
        rows = []
        pc = self.TEXT_BASE

        for line_number, raw in enumerate(source.splitlines(), 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue

            while ":" in line:
                name, line = line.split(":", 1)
                name = name.strip()
                line = line.strip()

                if not re.fullmatch(r"[A-Za-z_]\w*", name):
                    raise ValueError(
                        f"Line {line_number}: invalid label"
                    )
                if name in labels:
                    raise ValueError(
                        f"Line {line_number}: duplicate label {name}"
                    )

                labels[name] = pc

            if not line:
                continue

            if line == ".text" or re.fullmatch(
                r"\.globl\s+[A-Za-z_]\w*", line
            ):
                continue

            rows.append((line_number, line))
            pc += 4

        program = []
        for line_number, text in rows:
            try:
                operation, operands = self.decode(text, labels)
            except ValueError as error:
                raise ValueError(
                    f"Line {line_number}: {error}"
                ) from None

            program.append({
                "text": text,
                "line": line_number,
                "operation": operation,
                "operands": operands,
            })

        self.program = program
        self.labels = labels
        self.reset()

    def step(self):
        if self.finished:
            return None

        index = (self.pc - self.TEXT_BASE) // 4
        if (
            self.pc % 4 != 0
            or not 0 <= index < len(self.program)
        ):
            raise ValueError("Invalid program counter")

        instruction = self.program[index]
        operation = instruction["operation"]
        args = instruction["operands"]
        registers = self.registers
        next_pc = self.pc + 4

        destination = None
        result = None

        if operation in ("add", "sub", "and", "or", "slt"):
            destination, rs, rt = args
            a, b = registers[rs], registers[rt]

            if operation == "add":
                result = self.checked_result(a + b)
            elif operation == "sub":
                result = self.checked_result(a - b)
            elif operation == "and":
                result = self.signed32(a & b)
            elif operation == "or":
                result = self.signed32(a | b)
            else:
                result = int(a < b)

        elif operation == "addi":
            destination, rs, immediate = args
            result = self.checked_result(registers[rs] + immediate)

        elif operation in ("lw", "sw"):
            rt, offset, rs = args
            address = (registers[rs] + offset) & 0xFFFFFFFF
            address = self.memory_address(address)

            if operation == "lw":
                destination = rt
                result = self.memory.get(address, 0)
            else:
                self.memory[address] = registers[rt]

        elif operation in ("beq", "bne"):
            rs, rt, target = args
            equal = registers[rs] == registers[rt]
            if (
                (operation == "beq" and equal)
                or (operation == "bne" and not equal)
            ):
                next_pc = target

        elif operation == "j":
            next_pc = args[0]

        if destination is not None and destination != 0:
            registers[destination] = result

        registers[0] = 0
        self.pc = next_pc
        self.steps += 1
        return instruction["text"]


DEMO_SUM = """
# Sum integers 1 through 10 and store the result.
addi $t0, $zero, 1
addi $t1, $zero, 11
addi $t2, $zero, 0

loop:
    add $t2, $t2, $t0
    addi $t0, $t0, 1
    bne $t0, $t1, loop

addi $s0, $zero, 4096
sw $t2, 0($s0)
"""


def main():
    cpu = MIPSCPU()
    cpu.load_program(DEMO_SUM)

    print("Demo: sum of integers 1 through 10")
    print("Expected: $t2 = 55, memory[4096] = 55")

    while not cpu.finished:
        if cpu.steps >= 1000:
            raise ValueError("Execution limit reached")
        cpu.step()

    print(f"Actual: $t2 = {cpu.registers[10]}")
    print(f"Actual: memory[4096] = {cpu.memory.get(4096, 0)}")
    print(f"Instructions executed: {cpu.steps}")
    print(f"Final PC: 0x{cpu.pc:08X}")


if __name__ == "__main__":
    main()
import unittest
from pathlib import Path
from simulator import MIPSCPU

FOLDER = Path(__file__).resolve().parent


def execute(source, limit=1000):
    cpu = MIPSCPU()
    cpu.load_program(source)

    while not cpu.finished:
        if cpu.steps >= limit:
            raise RuntimeError("Execution limit reached")
        cpu.step()

    return cpu


class SimulatorTests(unittest.TestCase):

    def test_01_addition(self):
        cpu = execute("""
            addi $t0, $zero, 7
            addi $t1, $zero, 5
            add $t2, $t0, $t1
        """)
        self.assertEqual(cpu.registers[10], 12)
        self.assertEqual(cpu.pc, 0x0040000C)

    def test_02_subtraction(self):
        cpu = execute("""
            addi $t0, $zero, 3
            addi $t1, $zero, 8
            sub $t2, $t0, $t1
        """)
        self.assertEqual(cpu.registers[10], -5)

    def test_03_logic(self):
        cpu = execute("""
            addi $t0, $zero, 12
            addi $t1, $zero, 10
            and $t2, $t0, $t1
            or $t3, $t0, $t1
        """)
        self.assertEqual(cpu.registers[10], 8)
        self.assertEqual(cpu.registers[11], 14)

    def test_04_signed_comparison(self):
        cpu = execute("""
            addi $t0, $zero, -3
            slt $t1, $t0, $zero
            slt $t2, $zero, $t0
        """)
        self.assertEqual(cpu.registers[9], 1)
        self.assertEqual(cpu.registers[10], 0)

    def test_05_memory_round_trip(self):
        cpu = execute("""
            addi $s0, $zero, 4096
            addi $t0, $zero, -7
            sw $t0, 4($s0)
            lw $t1, 4($s0)
        """)
        self.assertEqual(cpu.memory[4100], -7)
        self.assertEqual(cpu.registers[9], -7)

    def test_06_beq_and_jump(self):
        cpu = execute("""
            beq $zero, $zero, target
            addi $t0, $zero, 99
        target:
            addi $t0, $zero, 7
            j done
            addi $t0, $zero, 88
        done:
        """)
        self.assertEqual(cpu.registers[8], 7)
        self.assertEqual(cpu.steps, 3)

    def test_07_branch_not_taken(self):
        cpu = execute("""
            addi $t0, $zero, 1
            beq $t0, $zero, done
            bne $t0, $t0, done
            addi $t1, $zero, 9
        done:
        """)
        self.assertEqual(cpu.registers[9], 9)
        self.assertEqual(cpu.steps, 4)

    def test_08_zero_is_read_only(self):
        cpu = execute("""
            addi $zero, $zero, 7
            addi $t0, $zero, 1
        """)
        self.assertEqual(cpu.registers[0], 0)
        self.assertEqual(cpu.registers[8], 1)

    def test_09_sum_demo(self):
        source = (FOLDER / "sum_1_to_10.asm").read_text(
            encoding="utf-8-sig"
        )
        cpu = execute(source)
        self.assertEqual(cpu.registers[10], 55)
        self.assertEqual(cpu.memory[4096], 55)
        self.assertEqual(cpu.steps, 35)

    def test_10_positive_count_demo(self):
        source = (FOLDER / "count_positive.asm").read_text(
            encoding="utf-8-sig"
        )
        cpu = execute(source)
        self.assertEqual(cpu.registers[10], 2)
        self.assertEqual(cpu.memory[4116], 2)
        self.assertEqual(cpu.steps, 47)

    def test_11_reset(self):
        cpu = execute("""
            addi $t0, $zero, 9
            addi $s0, $zero, 4096
            sw $t0, 0($s0)
        """)
        cpu.reset()
        self.assertEqual(cpu.registers, [0] * 32)
        self.assertEqual(cpu.memory, {})
        self.assertEqual(cpu.pc, cpu.TEXT_BASE)
        self.assertEqual(cpu.steps, 0)
        self.assertEqual(len(cpu.program), 3)

    def test_12_invalid_programs(self):
        cases = [
            "mul $t0, $t1, $t2",
            "addi $invalid, $zero, 1",
            "j missing",
            "same:\nsame:\n",
            "addi $t0, $zero, 32768",
            "add $t0, $t1",
        ]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    MIPSCPU().load_program(source)

    def test_13_invalid_memory(self):
        for address in (4097, 4092, 8192):
            source = (
                f"addi $s0, $zero, {address}\n"
                "lw $t0, 0($s0)"
            )
            with self.subTest(address=address):
                with self.assertRaises(ValueError):
                    execute(source)

    def test_14_overflow_preserves_state(self):
        cpu = MIPSCPU()
        cpu.load_program("addi $t0, $t0, 1")
        cpu.registers[8] = 2147483647

        with self.assertRaises(ValueError):
            cpu.step()

        self.assertEqual(cpu.registers[8], 2147483647)
        self.assertEqual(cpu.pc, cpu.TEXT_BASE)
        self.assertEqual(cpu.steps, 0)

    def test_15_empty_program(self):
        cpu = execute("# No instructions")
        self.assertTrue(cpu.finished)
        self.assertEqual(cpu.steps, 0)

    def test_16_infinite_loop_limit(self):
        with self.assertRaisesRegex(
            RuntimeError, "Execution limit"
        ):
            execute("loop: j loop", limit=20)


if __name__ == "__main__":
    unittest.main(verbosity=2)
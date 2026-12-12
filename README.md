\# MIPS CPU Visualizer



CS 240 Final Project — Route 2  

Contributors: Charles Nicolai and Younes Hamedi



\## Project goal



This project is a simplified MIPS instruction simulator with a

Python/Tkinter graphical interface. It helps users observe how

assembly instructions change registers, memory, and program flow.



The interface displays the program counter, all 32 general-purpose

registers, and memory words that have been written. Values are shown

in decimal and hexadecimal.



\## Requirements



\- Python 3 with Tkinter.

\- No third-party Python packages are required.

\- Tested on Windows with Python 3.14.11.



Keep the project files together in the same directory.



\## Run the application



Open a terminal in the project directory and run:



```text

py app.py

```



On systems where the Python command is `python`, use:



```text

python app.py

```



\## Interface controls



\- Open file: open a UTF-8 assembly source file and load it.

\- Load code: parse the editor contents and reset the CPU.

\- Step: execute one instruction.

\- Run: execute continuously, with a short delay between instructions.

\- Pause: stop continuous execution without clearing the CPU state.

\- Reset: clear registers and memory and restart the loaded program.



After editing the source, click Load code before executing it.

Editor changes are not automatically saved to disk.



Blue highlights the next instruction.

Yellow highlights values changed by the most recent instruction.



\## Supported assembly



| Instruction | Behavior |

|-------------|----------|

| add rd, rs, rt | Signed addition |

| addi rt, rs, imm | Signed addition with a 16-bit immediate |

| sub rd, rs, rt | Signed subtraction |

| and rd, rs, rt | Bitwise AND |

| or rd, rs, rt | Bitwise OR |

| slt rd, rs, rt | Signed comparison: 1 if rs < rt, otherwise 0 |

| lw rt, offset(rs) | Load a 32-bit word |

| sw rt, offset(rs) | Store a 32-bit word |

| beq rs, rt, label | Branch when equal |

| bne rs, rt, label | Branch when different |

| j label | Jump to a label |



The implementation supports register names such as `$t0`,

numeric register names such as `$8`, and `$s8` as an alias for `$fp`.



Labels, blank lines, and comments beginning with `#` are supported.

The `.text` and `.globl` declarations are accepted.



`slt` was added to the original proposed instruction subset to support

signed comparisons in the second demonstration.



\## Execution model



\- Execution begins at the first instruction at address 0x00400000.

\- Each instruction occupies one simulated 4-byte code location.

\- Delayed branching is disabled.

\- Registers hold signed 32-bit values.

\- Register $zero always remains zero.

\- add, addi, and sub report signed overflow.

\- Immediate values and memory offsets must fit signed 16-bit integers.

\- The data-memory region is byte addresses 4096 through 8191.

\- lw and sw require word-aligned addresses, from 4096 through 8188.

\- Unwritten valid memory locations read as zero.

\- Memory is represented as whole words, not individual bytes.

\- Execution finishes when the PC reaches the address immediately

&#x20; after the final instruction.



Reset clears registers, memory, and the executed-instruction counter,

but preserves the loaded program.



\## Demonstration 1: Sum from 1 through 10



Input file: `sum\_1\_to\_10.asm`



The program uses a loop and a conditional branch to add the integers

from 1 through 10, then stores the sum in memory.



Expected results:

\- $t2 = 55

\- Memory\[4096] = 55

\- Executed instructions = 35

\- Final PC = 0x00400020



Observed results:

\- $t2 = 55

\- Memory\[4096] = 55

\- Executed instructions = 35

\- Final PC = 0x00400020



To reproduce: Open file, select sum\_1\_to\_10.asm, and click Run.

Use Reset and Step to inspect individual instructions.



\## Demonstration 2: Count positive array elements



Input file: `count\_positive.asm`



The program writes \[-3, 0, 7, 2, -1] into memory, reads the elements

in a loop, and counts the values strictly greater than zero.



Expected results:

\- $t2 = 2

\- Memory\[4116] = 2

\- Executed instructions = 47

\- Final PC = 0x00400058



Observed results:

\- $t2 = 2

\- Memory\[4116] = 2

\- Executed instructions = 47

\- Final PC = 0x00400058



To reproduce: Open file, select count\_positive.asm, and click Run.



\## Automated tests



Run:



```text

py test\_simulator.py

```



To save the output in the Windows Command Prompt:



```text

py test\_simulator.py > test\_results.txt 2>\&1

```



The recorded run completed 16 test methods successfully.



The suite covers:

1\. Addition and sequential PC updates.

2\. Subtraction with a negative result.

3\. Bitwise AND and OR.

4\. Signed comparison.

5\. Memory store/load round trip.

6\. Taken branch and jump.

7\. Branches not taken.

8\. Read-only zero register.

9\. Sum demonstration.

10\. Positive-count demonstration.

11\. Reset behavior.

12\. Invalid programs and operands.

13\. Unaligned and out-of-range memory.

14\. Signed overflow preserving the current instruction state.

15\. Empty programs.

16\. Test-runner execution limit for an infinite loop.



Some test methods contain multiple subcases.

See test\_results.txt for the recorded results.



The automated tests exercise the simulator engine. They do not

automatically test the Tkinter interface.



\## Limitations



\- This is an assembly interpreter, not a complete MIPS emulator.

\- It does not assemble or decode binary machine instructions.

\- It does not implement syscalls, general pseudoinstructions,

&#x20; .data declarations, or a complete assembler grammar.

\- It does not model a pipeline, cache, interrupts, or floating point.

\- It does not model byte-level memory or endianness.

\- .globl does not change the execution entry point.

\- The GUI has no automatic instruction-count limit. Use Pause to

&#x20; stop an infinite loop.

\- The execution limit in the automated tests belongs to the test

&#x20; runner, not to the CPU engine or GUI.



\## Project files



\- app.py: graphical interface and execution controls.

\- simulator.py: parser, CPU state, instruction execution, console demo.

\- sum\_1\_to\_10.asm: first demonstration.

\- count\_positive.asm: second demonstration.

\- test\_simulator.py: automated test suite.

\- test\_results.txt: recorded test output.



\## Sources and assistance



The project follows the CS 240 assignment and MIPS concepts studied

in class. ChatGPT assisted with code development, test design,

documentation, and troubleshooting.



The contributors ran the application and tests locally and captured

the observed results.



Python standard-library modules used include tkinter, re, unittest,

and pathlib. MARS was identified as a possible reference tool;

the recorded tests do not constitute a MARS comparison.


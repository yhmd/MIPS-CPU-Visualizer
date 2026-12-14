# MIPS CPU Visualizer

CS 240 Final Project — Route 2  
Charles Nicolai and Younes Hamedi

## Project Overview

Our project is a simplified MIPS CPU visualizer developed in Python with a Tkinter graphical interface. Its purpose is to help users understand how assembly instructions affect the processor state. Instead of showing only a final result, the application allows users to follow execution and observe changes to the program counter, registers, and memory.

We selected Route 2 because our project uses an existing assembly instruction set. The application interprets a limited subset of MIPS assembly rather than introducing a custom language. It is an educational simulator, not a complete replacement for MARS.

## Design and Implementation

The project separates the execution engine from the graphical interface. The simulator.py file contains the MIPSCPU class, which manages parsing, labels, registers, memory, and instruction execution. The app.py file provides the editor, execution controls, and visual representation of the CPU state.

When a program is loaded, the parser first identifies labels and assigns instruction addresses. It then checks the instructions and their operands. Execution starts at address 0x00400000. Each instruction occupies one simulated four-byte code location, and delayed branching is disabled.

The supported instructions are add, addi, sub, and, or, slt, lw, sw, beq, bne, and j. The slt instruction was added to the original proposed subset to support signed comparisons in our second demonstration. The parser accepts register names, numeric register identifiers, labels, comments beginning with #, and the .text and .globl declarations.

The CPU contains 32 general-purpose registers, and $zero always remains zero. Arithmetic values are represented as signed 32-bit integers. The add, addi, and sub instructions report signed overflow. Immediate values and memory offsets must fit within the signed 16-bit range.

Data memory occupies simulated byte addresses 4096 through 8191. Memory operations access aligned four-byte words, so valid word addresses range from 4096 through 8188. Unwritten valid locations return zero. The implementation stores whole words and does not model individual bytes or endianness.

## Running the Application

The application requires Python 3 with Tkinter. It uses only Python standard-library modules, so no third-party packages need to be installed. We ran the project on Windows using Python 3.14.11.

Download and extract the repository, then open a terminal inside the project directory. Keep app.py and simulator.py in the same folder. Start the graphical application with the command `py app.py`. If your system uses the python command instead, run `python app.py`.

The application initially displays the sum demonstration. Users can enter assembly directly in the editor or select an assembly file with Open file. After changing the editor contents, they must click Load code before executing the modified program. Changes made in the editor are not automatically saved to a file.

Step executes one instruction, while Run executes instructions continuously with a short delay between them. Pause stops continuous execution without clearing the CPU state. Reset clears the registers, memory, and instruction counter while preserving the loaded program. Blue highlights the next instruction, and yellow highlights values changed by the most recent instruction.

## First Demonstration: Sum from 1 through 10

The first demonstration is stored in sum_1_to_10.asm. It calculates the sum of the integers from 1 through 10 using an accumulator, a counter, and a conditional branch. After completing the loop, it writes the result to memory address 4096.

The expected result is 55 in register $t2 and at memory address 4096. We also expect 35 executed instructions and a final program counter of 0x00400020. Our execution produced these results: $t2 contained 55, memory address 4096 contained 55, the instruction counter reached 35, and the final PC was 0x00400020.

To reproduce the demonstration, open sum_1_to_10.asm using Open file and click Run. Reset and Step can be used to inspect the loop one instruction at a time.

## Second Demonstration: Counting Positive Numbers

The second demonstration is stored in count_positive.asm. It first writes the array [-3, 0, 7, 2, -1] into simulated memory. It then traverses the array with lw, uses slt to check whether each value is strictly greater than zero, and updates a counter when the condition is satisfied.

The expected count is 2 because only 7 and 2 are positive. Zero is not counted. The result should appear in register $t2 and at memory address 4116. The expected instruction count is 47, and the expected final PC is 0x00400058.

Our execution matched these expectations. Register $t2 and memory address 4116 both contained 2. The program executed 47 instructions and finished at PC 0x00400058. This demonstration can be reproduced by opening count_positive.asm and clicking Run.

## Testing and Results

The test_simulator.py file contains automated tests for the execution engine. Run them from the project directory with `py test_simulator.py`. On systems using the python command, run `python test_simulator.py`.

We executed 16 test methods, and all passed. The recorded output is included in test_results.txt. Some methods contain several subcases, including different invalid programs and invalid memory addresses.

The normal tests cover addition, subtraction, logical operations, signed comparison, memory transfers, branches, jumps, and both demonstration programs. The edge-case tests check the read-only zero register, reset behavior, invalid instructions and operands, unknown or duplicate labels, invalid memory addresses, signed overflow, and empty programs.

A separate test checks that the test runner stops an infinite loop after a specified execution limit. This protection belongs to the test runner; it is not an automatic limit in the graphical application.

The automated tests do not control the Tkinter interface. We checked the graphical controls separately by executing programs, resetting the state, pausing execution, and advancing with Step. Screenshots document the demonstration results and the automated test output.

## Limitations and Future Improvements

The application interprets assembly source directly. It does not generate or decode binary machine instructions, and it does not implement the complete MIPS instruction set. General pseudoinstructions, syscalls, and .data declarations are not supported.

The simulator does not model pipelining, caches, interrupts, floating-point instructions, or byte-level memory. The .globl declaration is accepted, but it does not select a different entry point: execution always begins at the first loaded instruction.

The graphical interface has no automatic instruction-count limit. A program containing an infinite loop continues running until the user clicks Pause. Future improvements could include an execution limit, additional instructions, breakpoints, saving code from the editor, and support for initialized data.

## Repository Contents

The main application consists of app.py and simulator.py. The two assembly files, sum_1_to_10.asm and count_positive.asm, provide reproducible demonstrations. The test_simulator.py file contains the automated tests, and test_results.txt records the results of our test run. This README explains how to run the application and describes its behavior and limitations.

Link to the youtube video is : https://youtu.be/kfaDHWQUVvA  

## Sources and Assistance

This project follows the CS 240 assignment and the MIPS concepts introduced in class. Python standard-library modules used in the project include tkinter, re, unittest, and pathlib.

ChatGPT assisted with code development, test design, documentation, and troubleshooting. The application and tests were run locally, and the observed results were captured in screenshots. MARS was considered as a reference tool, but the results reported here do not include a comparison performed in MARS.

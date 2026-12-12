# Sum integers 1 through 10.
# Expected: $t2 = 55, memory[4096] = 55.

addi $t0, $zero, 1
addi $t1, $zero, 11
addi $t2, $zero, 0

loop:
    add $t2, $t2, $t0
    addi $t0, $t0, 1
    bne $t0, $t1, loop

addi $s0, $zero, 4096
sw $t2, 0($s0)
# Count strictly positive numbers in [-3, 0, 7, 2, -1].
# Expected: $t2 = 2, memory[4116] = 2.

# Initialize the array in simulated memory.
addi $s0, $zero, 4096

addi $t0, $zero, -3
sw $t0, 0($s0)

addi $t0, $zero, 0
sw $t0, 4($s0)

addi $t0, $zero, 7
sw $t0, 8($s0)

addi $t0, $zero, 2
sw $t0, 12($s0)

addi $t0, $zero, -1
sw $t0, 16($s0)

# Pointer, number of remaining elements, positive count.
add $t0, $s0, $zero
addi $t1, $zero, 5
addi $t2, $zero, 0

loop:
    lw $t3, 0($t0)
    slt $t4, $zero, $t3
    beq $t4, $zero, next
    addi $t2, $t2, 1

next:
    addi $t0, $t0, 4
    addi $t1, $t1, -1
    bne $t1, $zero, loop

sw $t2, 20($s0)

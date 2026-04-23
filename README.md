# Tower of Hanoi

Animated Tower of Hanoi in Python, written for the RISC-V broadening mentorship coding challenge.

The reason I picked this problem is that the recursion here maps almost directly to what the processor does with the call stack. Once I understood the Python version, the RISC-V assembly version made a lot more sense -- each recursive call is just the CPU doing `addi sp, sp, -N`, saving `ra`, doing work, and unwinding back.

## Running it

```bash
python hanoi.py          # 4 disks by default
python hanoi.py 3        # quick demo (7 moves)
python hanoi.py 6        # 63 moves, takes about 25 seconds
```

No dependencies, just Python 3.7+.

## What it demonstrates

**Recursion** is in `hanoi()`. The function solves n disks by calling itself twice with n-1 disks. The base case is n == 1, where it just moves the disk directly without recursing. The call tree for n=3 is a perfect binary tree with 7 leaf nodes (7 moves total).

```
hanoi(3, A, C, B)
├── hanoi(2, A, B, C)
│   ├── hanoi(1, A, C, B)   <- base case
│   ├── move disk 2
│   └── hanoi(1, C, B, A)   <- base case
├── move disk 3
└── hanoi(2, B, C, A)
    ├── hanoi(1, B, A, C)   <- base case
    ├── move disk 2
    └── hanoi(1, A, C, B)   <- base case
```

Total moves is always `2^n - 1`. That's also the minimum -- no algorithm can solve it in fewer moves.

**Iteration** is in `draw()`. It uses two nested loops to render the board frame: the outer loop goes through rows (top to bottom), the inner loop goes across the three peg columns. Every frame redraws all `(n+1) * 3` cells.

## The RISC-V connection

Each recursive call to `hanoi()` in Python corresponds to a stack frame in RISC-V assembly:
- `ra` (return address) gets saved to the stack before each call
- The arguments `n, source, target, via` live in `a0-a3`
- The maximum stack depth equals the number of disks (`n`)

The total number of stack frames created across the whole run is `2^(n+1) - 2`, which is one frame for every node in the call tree except the root. For n=4 that's 30 frames -- and you can see all 15 actual moves happen as the base cases fire.

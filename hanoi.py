#!/usr/bin/env python3
"""
Tower of Hanoi -- terminal animation
Written for the RISC-V broadening mentorship coding challenge.

I picked this problem because the recursion here is literally what the
processor does with the call stack. Every recursive call = a new stack frame.
Understanding this in Python first made the assembly version click for me.

Usage:
    python hanoi.py        (default 4 disks)
    python hanoi.py 3      (quick 7-move demo)
    python hanoi.py 6      (63 moves, takes a bit)
"""

import sys
import time
import io

# Windows terminal sometimes doesn't handle unicode well by default
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ANSI colors -- one per disk so you can track individual disks visually
COLORS = [
    "\033[91m",   # red
    "\033[93m",   # yellow
    "\033[92m",   # green
    "\033[96m",   # cyan
    "\033[94m",   # blue
    "\033[95m",   # magenta
    "\033[97m",   # white
]
RESET = "\033[0m"
BOLD  = "\033[1m"

# parse disk count from command line, clamp to a sane range
n_disks = 4
if len(sys.argv) > 1:
    try:
        n_disks = int(sys.argv[1])
    except ValueError:
        pass
n_disks = max(2, min(7, n_disks))

DELAY = 0.38   # seconds per move -- reduce if you're impatient

# pegs: list of disk numbers, bottom of list = bottom of peg
# disk numbers go from 1 (smallest) to n_disks (largest)
pegs = {
    'A': list(range(n_disks, 0, -1)),
    'B': [],
    'C': [],
}

move_count = 0
log = []    # keeps the last few moves so we can show them on screen


# ─── drawing ──────────────────────────────────────────────────────────────────

def draw(src=None, dst=None):
    """
    ITERATION -- this function uses nested loops to render the board.

    Outer loop goes through rows from top to bottom.
    Inner loop goes left to right across pegs A, B, C.
    That's (n_disks + 1) * 3 cells drawn every frame -- classic grid iteration.
    """
    # \033[2J clears the screen, \033[H moves cursor back to top-left.
    # This works in any real terminal (VS Code terminal, cmd, bash).
    # os.system('cls') fails in VS Code's Output panel -- don't use that.
    print('\033[2J\033[H', end='', flush=True)

    col_w = n_disks * 2 + 3    # wide enough for the biggest disk
    total_moves = 2 ** n_disks - 1

    print(f"\n  {BOLD}Tower of Hanoi{RESET}  |  {n_disks} disks  "
          f"|  move {BOLD}{move_count}{RESET}/{total_moves}\n")

    # ITERATION: row by row, top to bottom
    for row in range(n_disks, 0, -1):
        line = "  "
        for peg in ('A', 'B', 'C'):    # ITERATION: peg by peg
            stack = pegs[peg]
            if len(stack) >= row:
                disk = stack[row - 1]
                bar  = "█" * (disk * 2 - 1)
                col  = COLORS[disk - 1]
                line += f" {col}{bar:^{col_w - 2}}{RESET} "
            else:
                line += f" {'│':^{col_w - 2}} "
        print(line)

    # base plate
    print("  " + ("  " + "─" * (col_w - 2) + "  ") * 3)

    # labels -- highlight which pegs are involved in the current move
    label_row = "  "
    for peg in ('A', 'B', 'C'):
        if peg == src:
            label = f"\033[91m{BOLD}{peg}{RESET}"     # red = lifting from
        elif peg == dst:
            label = f"\033[92m{BOLD}{peg}{RESET}"     # green = dropping onto
        else:
            label = peg
        label_row += f"  {label:^{col_w + 8}}  "
    print(label_row)

    # show last few moves so you can follow what happened
    # ITERATION: loop over the tail of the log list
    print()
    for entry in log[-5:]:
        print(f"    {entry}")
    print()


# ─── move one disk ────────────────────────────────────────────────────────────

def move(src, dst):
    """Pop from src, push onto dst, update display."""
    global move_count
    disk = pegs[src].pop()
    pegs[dst].append(disk)
    move_count += 1
    col = COLORS[disk - 1]
    log.append(f"{move_count:>3}. disk {col}{disk}{RESET}  {src} -> {dst}")
    draw(src, dst)
    time.sleep(DELAY)


# ─── THE RECURSION ────────────────────────────────────────────────────────────

def hanoi(n, source, target, via):
    """
    RECURSION -- this is the heart of it.

    The insight: to move n disks from source to target, you don't need to
    think about all n disks. You just need to:
      1. get the top n-1 disks out of the way  (recursive call)
      2. move the one big disk underneath       (base action)
      3. put those n-1 disks back on top        (recursive call again)

    The base case (n == 1) is when you just move a single disk directly.
    No more recursion needed because there's nothing on top of it.

    Call tree for n=3  (A -> C via B):

        hanoi(3, A, C, B)
        ├── hanoi(2, A, B, C)          move top 2 disks out of the way
        │   ├── hanoi(1, A, C, B)      BASE CASE: disk 1 goes A->C
        │   ├── move disk 2  A->B
        │   └── hanoi(1, C, B, A)      BASE CASE: disk 1 goes C->B
        ├── move disk 3  A->C          largest disk moves freely now
        └── hanoi(2, B, C, A)          reassemble on C
            ├── hanoi(1, B, A, C)      BASE CASE
            ├── move disk 2  B->C
            └── hanoi(1, A, C, B)      BASE CASE

    Total moves is always 2^n - 1. You can't do it in fewer (proven).

    RISC-V note: each call to hanoi() here corresponds to the processor
    doing 'addi sp, sp, -N' to make room on the stack, saving the return
    address register (ra) and any caller-saved registers, then jumping.
    When the call returns, sp is restored ('addi sp, sp, N') and ra is
    loaded back. The depth of this tree = maximum stack depth at runtime.
    """

    if n == 1:
        # BASE CASE -- just do the move, no further recursion
        move(source, target)
        return

    # move top n-1 disks to the buffer peg (target becomes temporary scratch)
    hanoi(n - 1, source, via, target)

    # now the bottom disk is exposed, move it directly
    move(source, target)

    # move the n-1 disks from buffer on top of where we just placed the big one
    hanoi(n - 1, via, target, source)


# ─── run it ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    draw()
    time.sleep(0.8)

    try:
        hanoi(n_disks, 'A', 'C', 'B')
    except KeyboardInterrupt:
        print("\n  stopped early\n")
        sys.exit(0)

    print(f"  {BOLD}done!{RESET}  solved in {move_count} moves "
          f"(optimal for {n_disks} disks is {2**n_disks - 1})\n")

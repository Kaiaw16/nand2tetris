// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: StaticTest/StaticTest.tst

// Tests StaticTest.asm on the CPU emulator.
// Assumes that the program is already loaded.

set RAM[0] 256,    // initializes the stack pointer

repeat 200 {       // enough cycles to complete the execution
  ticktock;
}

// Outputs the value at the stack's base 
compare-to StaticTest.cmp,
output-list RAM[256]%D1.6.1;
output;

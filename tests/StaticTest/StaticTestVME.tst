// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: StaticTest/StaticTestVME.tst

// Tests StaticTest.vm on the VM simulator.

load StaticTest.vm,

set sp 256,    // initializes the stack pointer

repeat 11 {    // StaticTest.vm has 11 VM commands
  vmstep;
}

// Outputs the value at the stack's base 
compare-to StaticTest.cmp,
output-list RAM[256]%D1.6.1;
output;

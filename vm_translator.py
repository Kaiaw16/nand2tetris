def push_constant(n):
    return [
        "@" + n,
        "D=A",
        "@SP",
        "A=M",
        "M=D",
        "@SP",
        "M=M+1"
    ]

def add():
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "A=A-1",
        "M=D+M"
    ]

def sub():
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "A=A-1",
        "M=M-D"
    ]

def and_():
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "A=A-1",
        "M=D&M"
    ]

def or_():
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "A=A-1",
        "M=D|M"
    ]

def neg():
    return [
        "@SP",
        "A=M-1",
        "M=-M"
    ]

def not_():
    return [
        "@SP",
        "A=M-1",
        "M=!M"
    ]

def eq(i):
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "A=A-1",
        "D=M-D",
        "@EQ_TRUE_" + str(i),
        "D;JEQ",
        "@SP",
        "A=M-1",
        "M=0",
        "@EQ_END_" + str(i),
        "0;JMP",
        "(EQ_TRUE_" + str(i) + ")",
        "@SP",
        "A=M-1",
        "M=-1",
        "(EQ_END_" + str(i) + ")",
    ]

def gt(i):
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "A=A-1",
        "D=M-D",
        "@GT_TRUE_" + str(i),
        "D;JGT",
        "@SP",
        "A=M-1",
        "M=0",
        "@GT_END_" + str(i),
        "0;JMP",
        "(GT_TRUE_" + str(i) + ")",
        "@SP",
        "A=M-1",
        "M=-1",
        "(GT_END_" + str(i) + ")",
    ]
def lt(i):
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "A=A-1",
        "D=M-D",
        "@LT_TRUE_" + str(i),
        "D;JLT",
        "@SP",
        "A=M-1",
        "M=0",
        "@LT_END_" + str(i),
        "0;JMP",
        "(LT_TRUE_" + str(i) + ")",
        "@SP",
        "A=M-1",
        "M=-1",
        "(LT_END_" + str(i) + ")",
    ]

def push_direct(addr):
    return [
        "@" + addr,
        "D=M",
        "@SP",
        "A=M",
        "M=D",
        "@SP",
        "M=M+1",
    ]

def pop_direct(addr):
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "@" + addr,
        "M=D",
    ]

def push_indirect(base, i):
    return [
        "@" + i,
        "D=A",
        "@" + base,
        "A=D+M",
        "D=M",
        "@SP",
        "A=M",
        "M=D",
        "@SP",
        "M=M+1",
    ]

def pop_indirect(base, i):
    return [
        "@" + base,
        "D=M",
        "@" + i,
        "D=D+A",
        "@R13",
        "M=D",
        "@SP",
        "AM=M-1",
        "D=M",
        "@R13",
        "A=M",
        "M=D",
    ]

current_function = ""

def full_label(name):
    if current_function == "":
        return name
    return current_function + "$" + name


def label_cmd(name):
    return ["(" + full_label(name) + ")"]

def goto_cmd(name):
    return [
        "@" + full_label(name),
        "0;JMP",
    ]

def if_goto_cmd(name):
    return [
        "@SP",
        "AM=M-1",
        "D=M",
        "@" + full_label(name),
        "D;JNE",
    ]

def function_cmd(name, k):
    return ["(" + name + ")"] + push_constant("0")  * int(k)

def call_set_arg(n):
    return [
        "@SP",
        "D=M",
        "@" + str(int(n) + 5),          # n + 5 を、文字列にしたもの
        "D=D-A",
        "@ARG",
        "M=D",
    ]

def call_cmd(f, n, i):
    ret = current_function + "$ret." + str(i)
    return (
        push_constant(ret)        # ① 戻り先の番地を積む
        + push_direct("LCL")      # ② LCL を積む
        + push_direct("ARG")      # ③ ARG を積む
        + push_direct("THIS")     # ④ THIS を積む
        + push_direct("THAT")     # ⑤ THAT を積む
        + call_set_arg(n)         # ⑥ ARG = SP - n - 5
        + ["@SP", "D=M", "@LCL", "M=D"]   # ⑦ LCL = SP    (4行)
        + ["@" + f, "0;JMP"]               # ⑧ f に飛ぶ    (2行)
        + [("(" + ret + ")")]                     # ⑨ 戻り先ラベルを置く  (1行)
    )

def restore(name, k):
    return [
        "@R13",
        "D=M",
        "@" + k,
        "A=D-A",
        "D=M",
        "@" + name,     
        "M=D",
    ]

def return_cmd():
    return (
        # ① frame = LCL
        ["@LCL", "D=M", "@R13", "M=D"]
        # ② retAddr = RAM[frame - 5]
        + ["@R13", "D=M", "@5", "A=D-A", "D=M", "@R14", "M=D"]
        # ③ RAM[ARG] = pop()
        + ["@SP", "AM=M-1", "D=M", "@ARG", "A=M", "M=D"]
        # ④ SP = ARG + 1
        + ["@ARG", "D=M+1", "@SP", "M=D"]
        # ⑤ 保存した4つを戻す
        + restore("THAT", "1")
        + restore("THIS", "2")
        + restore("ARG", "3")
        + restore("LCL", "4")
        # ⑥ 戻り先に飛ぶ
        + ["@R14", "A=M", "0;JMP"]
    )

def bootstrap_cmd(i):
    return (
        ["@256", "D=A", "@SP", "M=D"]       # ① SP = 256
        + call_cmd("Sys.init", "0", i)        # ② call Sys.init 0
    )

import os
import sys

input_path = sys.argv[1]
output_path = input_path.replace(".vm", ".asm")

file_name = os.path.basename(input_path).replace(".vm", "")

if os.path.isdir(input_path):
    folder = input_path.rstrip("/")
    vm_files = []
    for name in sorted(os.listdir(folder)):
        if name.endswith(".vm"):
            vm_files.append(os.path.join(folder, name))
    output_path = os.path.join(folder, os.path.basename(folder) + ".asm")
    need_bootstrap = True
else:
    vm_files = [input_path]
    output_path = input_path.replace(".vm", ".asm")
    need_bootstrap = False

segment_base = {
    "local": "LCL",
    "argument": "ARG",
    "this": "THIS",
    "that": "THAT",
}

label_counter = 0

with open(output_path, "w") as f_out:
    if need_bootstrap:
        current_function = "bootstrap"
        for asm_line in bootstrap_cmd(label_counter):
            f_out.write(asm_line + "\n")
        label_counter = label_counter + 1
    for vm_path in vm_files:
        file_name = os.path.basename(vm_path).replace(".vm", "")
        with open(vm_path) as f_in:
            for line in f_in:
                line = line.split("//")[0].strip()
                if line == "":
                    continue
                parts = line.split()
                command = parts[0]
                if command == "push":
                    segment = parts[1]
                    index = parts[2]
                    if segment == "constant":
                        asm = push_constant(index)
                    elif segment == "temp":
                        asm = push_direct(str(5 + int(index)))
                    elif segment == "pointer":
                        asm = push_direct(str(3 + int(index)))
                    elif segment in segment_base:
                        asm = push_indirect(segment_base[segment], index)
                    elif segment == "static":
                        asm = push_direct(file_name + "." + index)
                    else:
                        print("未対応のセグメント:", line)
                        continue
                elif command == "pop":
                    segment = parts[1]
                    index = parts[2]
                    if segment == "temp":
                        asm = pop_direct(str(5 + int(index)))
                    elif segment == "pointer":
                        asm = pop_direct(str(3 + int(index)))
                    elif segment in segment_base:
                        asm = pop_indirect(segment_base[segment], index)
                    elif segment == "static":
                        asm = pop_direct(file_name + "." + index)
                    else:
                        print("未対応のセグメント:", line)
                        continue
                elif command == "label":
                    asm = label_cmd(parts[1])
                elif command == "goto":
                    asm = goto_cmd(parts[1])
                elif command == "if-goto":
                    asm = if_goto_cmd(parts[1])
                elif command == "add":
                    asm = add()
                elif command == "sub":
                    asm = sub()
                elif command == "and":
                    asm = and_()
                elif command == "or":
                    asm = or_()
                elif command == "neg":
                    asm = neg()
                elif command == "not":
                    asm = not_()
                elif command == "eq":
                    asm = eq(label_counter)
                    label_counter = label_counter + 1
                elif command == "gt":
                    asm = gt(label_counter)
                    label_counter = label_counter + 1
                elif command == "lt":
                    asm = lt(label_counter)
                    label_counter = label_counter + 1
                elif command == "function":
                    current_function = parts[1]
                    asm = function_cmd(parts[1], parts[2])
                elif command == "call":
                    asm = call_cmd(parts[1], parts[2], label_counter)
                    label_counter = label_counter + 1
                elif command == "return":
                    asm = return_cmd() 
                else:
                    print("未対応の命令:", line)
                    continue
                for asm_line in asm:
                    f_out.write(asm_line + "\n")
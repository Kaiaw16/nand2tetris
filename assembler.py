import sys
input_path = sys.argv[1]
output_path = input_path.replace(".asm", ".hack")

dest_table = {
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "A": "100",
    "AM": "101",
    "AD": "110",
    "AMD": "111",
}

comp_table = {
    # a=0 のグループ
    "0": "0101010",
    "1": "0111111",
    "-1": "0111010",
    "D": "0001100",
    "A": "0110000",
    "!D": "0001101",
    "!A": "0110001",
    "-D": "0001111",
    "-A": "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    # a=1 のグループ(A を M に置き換えたもの)
    "M": "1110000",
    "!M": "1110001",
    "-M": "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

jump_table = {
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111"
}

symbol_table = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
}
for i in range(16):
    symbol_table["R" + str(i)] = i

def a_to_binary(less):
    n = int(less[1:])  # less の2文字目以降を、数値にする
    return (format(n, '016b'))    # n を、16桁の2進数の文字列にする

def c_to_binary(line):
    dest = ""
    comp = line
    jump = ""

    if "=" in comp:
        dest, comp = comp.split("=")
    if ";" in comp:
        comp, jump = comp.split(";")

    d1 = "1" if "A" in dest else "0"
    d2 = "1" if "D" in dest else "0"
    d3 = "1" if "M" in dest else "0"

    return "111" + comp_table[comp] + d1 + d2 + d3 + jump_table[jump]


address = 0

with open(input_path) as f:

    for line in f:
        line = line.split("//")[0].strip()
        if line != "":
            if line.startswith("("):
                label = line[1:-1]
                symbol_table[label] = address 
            else:
                address = address + 1


next_variable = 16

with open(input_path) as f_in, open(output_path, "w") as f_out:
    for line in f_in:
        line = line.split("//")[0].strip()
        if line == "" or line.startswith("("):
            continue
        if line.startswith("@"):
            value = line[1:]
            if not value.isdigit():
                if value not in symbol_table:
                    symbol_table[value] = next_variable
                    next_variable += 1
                value = str(symbol_table[value])
            result = a_to_binary("@" + value)
        else:
            result = c_to_binary(line)
        f_out.write(result + "\n")
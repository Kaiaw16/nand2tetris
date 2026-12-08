address = 0

with open("test2.asm") as f:
    for line in f:
        line = line.split("//")[0].strip()
        if line != "":
            if line.startswith("("):
                label = line[1:-1]
                symbol_table[label] = address 
            else:
                address = address + 1
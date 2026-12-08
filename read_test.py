with open("test.asm") as f:
    for line in f:
        line = line.split("//")[0].strip()
        if line != "":
            print(line)
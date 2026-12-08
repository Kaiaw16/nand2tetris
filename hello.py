def a_to_binary(line):
    n = int(line[1:])  # line の2文字目以降を、数値にする
    return (format(n, '016b'))    # n を、16桁の2進数の文字列にする

print(a_to_binary("@3"))
print(a_to_binary("@22"))
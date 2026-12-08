def a_to_binary(less):
    n = int(less[1:])  # less の2文字目以降を、数値にする
    return (format(n, '016b'))    # n を、16桁の2進数の文字列にする
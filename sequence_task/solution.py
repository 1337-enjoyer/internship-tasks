def print_sequence(n):
    result = []
    number = 1
    while len(result) < n:
        remaining = n - len(result)
        result.extend([number] * min(number, remaining))
        number += 1
    print("".join(map(str, result)))


if __name__ == "__main__":
    n = int(input("Введите n: "))
    print_sequence(n)

import random
from functools import reduce

# 1. Custom PRNG based on Rule 30 cellular automaton
def make_rule30(seed, width=31, return_state=False):
    binary_str = bin(seed)[2:].zfill(width)[-width:]
    bits = [int(char) for char in binary_str]

    if 1 not in bits:
        bits[width // 2] = 1

    state = tuple(bits)

    def next_digit():
        nonlocal state
        n = len(state)
        new_bits = []

        for i in range(n):
            left = state[(i - 1) % n]
            center = state[i]
            right = state[(i + 1) % n]

            new_bit = left ^ (center | right)
            new_bits.append(new_bit)

        state = tuple(new_bits)

        bits_as_str = "".join(str(bit) for bit in state)
        num = int(bits_as_str, 2)
        digit = num % 10

        if return_state:
            return digit, state
        return digit

    return next_digit


# 2. Evaluation function using map and reduce
def evaluate(gen, n=10000):
    def roll_once(_):
        return gen()

    rolls = list(map(roll_once, range(n)))

    def count_digit(acc, digit):
        new_acc = list(acc)
        new_acc[digit] += 1
        return new_acc

    counts = reduce(count_digit, rolls, [0] * 10)

    def to_percent(count):
        return round((count / n) * 100, 2)

    percents = list(map(to_percent, counts))

    ideal = n / 10

    def squared_error(count):
        return (ideal - count) ** 2

    sq_errors = list(map(squared_error, counts))
    total_sq_error = reduce(lambda a, b: a + b, sq_errors, 0)
    rmse = round((total_sq_error / 10) ** 0.5, 2)

    return counts, percents, rmse


# 3. Period length detector by internal state
def find_period(gen_with_state):
    seen = {}
    step = 0

    while True:
        _, state = gen_with_state()
        if state in seen:
            pre_period = seen[state]
            period = step - pre_period
            return pre_period, period
        seen[state] = step
        step += 1


# 4. Run and compare results
if __name__ == "__main__":
    N = 10000
    SEED = 0

    my_gen = make_rule30(seed=SEED, width=31)
    std_gen = lambda: random.randint(0, 9)

    _, my_pct, my_rmse = evaluate(my_gen, N)
    _, std_pct, std_rmse = evaluate(std_gen, N)

    print(f"Comparison on N = {N} rolls (Rule 30, seed = {SEED}, width = 31):")
    print(f"{'Digit':<6} | {'Rule 30 (%)':<14} | {'random (%)':<12}")
    print("-" * 38)
    for d in range(10):
        print(f"{d:<6} | {my_pct[d]:<14} | {std_pct[d]:<12}")

    print("-" * 38)
    print(f"RMSE (Rule 30): {my_rmse}")
    print(f"RMSE (random):  {std_rmse}\n")

    pre, period = find_period(make_rule30(seed=SEED, width=16, return_state=True))
    print(f"For width=16 -> Pre-period: {pre}, Period length: {period}")

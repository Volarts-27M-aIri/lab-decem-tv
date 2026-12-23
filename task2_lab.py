import random
import string


# 1. Custom hash function based on Rule 30
def my_hash(key, size, width=31, steps_per_char=8):
    bits = [0] * width
    bits[width // 2] = 1

    for char in key:
        code = ord(char)

        for i in range(16):
            bit_from_char = (code >> i) & 1
            bits[i % width] ^= bit_from_char

        for _ in range(steps_per_char):
            new_bits = []
            for i in range(width):
                left = bits[(i - 1) % width]
                center = bits[i]
                right = bits[(i + 1) % width]

                new_bit = left ^ (center | right)
                new_bits.append(new_bit)
            bits = new_bits

    bits_as_str = "".join(str(bit) for bit in bits)
    num = int(bits_as_str, 2)
    return num % size


# 2. Hash table with separate chaining and iterator
class HashTable:
    def __init__(self, size):
        self.size = size
        self.buckets = [[] for _ in range(size)]
        self._iter_idx = 0

    def insert(self, key):
        idx = my_hash(key, self.size)
        if key not in self.buckets[idx]:
            self.buckets[idx].append(key)

    def __contains__(self, key):
        idx = my_hash(key, self.size)
        return key in self.buckets[idx]

    def __iter__(self):
        self._iter_idx = 0
        return self

    def __next__(self):
        if self._iter_idx >= self.size:
            raise StopIteration
        chain_length = len(self.buckets[self._iter_idx])
        self._iter_idx += 1
        return chain_length


# 3. Random string generator of length m
def random_string(m):
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choice(alphabet) for _ in range(m))


# 4. Experiment on N^2 unique strings
if __name__ == "__main__":
    N = 31
    M = 8

    table = HashTable(N)

    unique_words = set()
    while len(unique_words) < N * N:
        unique_words.add(random_string(M))

    for word in unique_words:
        table.insert(word)

    sample_word = next(iter(unique_words))
    print(f"Search check ('{sample_word}' in table): {sample_word in table}")
    print(f"Anagram check: hash('cat') = {my_hash('cat', N)}, hash('act') = {my_hash('act', N)}\n")

    chain_lengths = list(table)

    total_items = sum(chain_lengths)
    min_len = min(chain_lengths)
    max_len = max(chain_lengths)
    empty_buckets = chain_lengths.count(0)
    ideal_len = N
    rmse = round((sum((ideal_len - length) ** 2 for length in chain_lengths) / N) ** 0.5, 2)

    print(f"Collision distribution (N = {N}, total unique = {total_items}, ideal = {ideal_len}):")
    print("-" * 55)
    for idx, length in enumerate(chain_lengths):
        bar = "■" * length
        print(f"Bucket {idx:02d}: {length:2d} | {bar}")
    print("-" * 55)
    print(f"Min chain length: {min_len}")
    print(f"Max chain length: {max_len}")
    print(f"Empty buckets:    {empty_buckets}")
    print(f"RMSE from ideal:  {rmse}")

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

BLOCK_SIZE = 16


def pad(data):
    n = BLOCK_SIZE - len(data) % BLOCK_SIZE
    return data + bytes([n]) * n


def unpad(data):
    n = data[-1]
    if n < 1 or n > BLOCK_SIZE:
        raise ValueError("Invalid padding")
    if data[-n:] != bytes([n]) * n:
        raise ValueError("Invalid padding")
    return data[:-n]


def encrypt(plaintext, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return cipher.encrypt(pad(plaintext))


def create_oracle(key):
    # The key remains private to the oracle.
    def oracle(iv, ciphertext):
        try:
            if len(iv) != BLOCK_SIZE:
                return False
            if not ciphertext or len(ciphertext) % BLOCK_SIZE:
                return False

            cipher = AES.new(key, AES.MODE_CBC, iv)
            unpad(cipher.decrypt(ciphertext))
            return True
        except (ValueError, IndexError):
            return False

    return oracle


def padding_oracle_attack(iv, ciphertext, oracle):
    if len(iv) != BLOCK_SIZE:
        raise ValueError("Invalid IV length")
    if not ciphertext or len(ciphertext) % BLOCK_SIZE:
        raise ValueError("Invalid ciphertext length")

    blocks = [
        ciphertext[i:i + BLOCK_SIZE]
        for i in range(0, len(ciphertext), BLOCK_SIZE)
    ]

    recovered = bytearray()
    queries = 0

    for block_index, target in enumerate(blocks):
        previous = iv if block_index == 0 else blocks[block_index - 1]
        intermediate = bytearray(BLOCK_SIZE)
        plain_block = bytearray(BLOCK_SIZE)

        for pos in range(BLOCK_SIZE - 1, -1, -1):
            padding = BLOCK_SIZE - pos
            modified = bytearray(previous)

            for j in range(pos + 1, BLOCK_SIZE):
                modified[j] = intermediate[j] ^ padding

            found = False

            for guess in range(256):
                modified[pos] = guess
                queries += 1

                if not oracle(bytes(modified), target):
                    continue

                # Check for accidental valid longer padding.
                if pos > 0:
                    check = bytearray(modified)
                    check[pos - 1] ^= 1
                    queries += 1
                    if not oracle(bytes(check), target):
                        continue

                intermediate[pos] = guess ^ padding
                plain_block[pos] = intermediate[pos] ^ previous[pos]
                found = True
                break

            if not found:
                raise RuntimeError(
                    f"Failed at block {block_index}, byte {pos}"
                )

        recovered.extend(plain_block)

    return unpad(bytes(recovered)), queries


if __name__ == "__main__":
    # Demonstration setup: replace this with your supplied ciphertext
    # and padding oracle when testing your assignment.
    key = get_random_bytes(16)
    iv = get_random_bytes(16)
    original = b"Secret message for padding oracle demonstration."

    ciphertext = encrypt(original, key, iv)
    oracle = create_oracle(key)

    # The attack receives no key.
    plaintext, count = padding_oracle_attack(iv, ciphertext, oracle)

    print("IV:", iv.hex())
    print("Ciphertext:", ciphertext.hex())
    print("Recovered plaintext:", plaintext.decode("utf-8"))
    print("Total oracle queries:", count)

    assert plaintext == original

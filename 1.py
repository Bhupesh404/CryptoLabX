from collections import Counter


def generate_key_matrix(keyword):
    """
    Generate a 5x5 Playfair key matrix.
    I and J are treated as the same letter.
    """
    keyword = ''.join(c for c in keyword.upper() if c.isalpha())
    keyword = keyword.replace('J', 'I')

    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"

    # Remove duplicate letters while preserving order
    key_string = ""
    for char in keyword + alphabet:
        if char not in key_string:
            key_string += char

    matrix = [
        list(key_string[i:i + 5])
        for i in range(0, 25, 5)
    ]

    return matrix


def prepare_plaintext(plaintext):
    """
    Remove spaces/special characters, convert J to I,
    insert X between repeated letters, and handle
    odd-length plaintext.
    """
    text = ''.join(c for c in plaintext.upper() if c.isalpha())
    text = text.replace('J', 'I')

    prepared = []
    i = 0

    while i < len(text):
        first = text[i]

        if i + 1 >= len(text):
            prepared.append(first + 'X')
            i += 1

        elif text[i] == text[i + 1]:
            prepared.append(first + 'X')
            i += 1

        else:
            prepared.append(first + text[i + 1])
            i += 2

    return prepared


def create_digraphs(text):
    """
    Create digraphs from already prepared text.
    """
    text = ''.join(c for c in text.upper() if c.isalpha())
    text = text.replace('J', 'I')

    digraphs = []
    i = 0

    while i < len(text):
        if i + 1 < len(text):
            digraphs.append(text[i:i + 2])
            i += 2
        else:
            digraphs.append(text[i] + 'X')
            i += 1

    return digraphs


def find_position(matrix, letter):
    """Return row and column of a letter."""
    if letter == 'J':
        letter = 'I'

    for row in range(5):
        for col in range(5):
            if matrix[row][col] == letter:
                return row, col

    raise ValueError(f"Letter {letter} not found in matrix")


def playfair_encrypt(digraphs, matrix):
    """
    Encrypt digraphs using the Playfair Cipher.
    """
    ciphertext = ""

    for pair in digraphs:
        a, b = pair

        row1, col1 = find_position(matrix, a)
        row2, col2 = find_position(matrix, b)

        if row1 == row2:
            # Same row: move one position right
            ciphertext += matrix[row1][(col1 + 1) % 5]
            ciphertext += matrix[row2][(col2 + 1) % 5]

        elif col1 == col2:
            # Same column: move one position down
            ciphertext += matrix[(row1 + 1) % 5][col1]
            ciphertext += matrix[(row2 + 1) % 5][col2]

        else:
            # Rectangle rule
            ciphertext += matrix[row1][col2]
            ciphertext += matrix[row2][col1]

    return ciphertext


def playfair_decrypt(ciphertext, matrix):
    """
    Decrypt ciphertext using the Playfair Cipher.
    """
    ciphertext = ciphertext.upper().replace('J', 'I')
    digraphs = create_digraphs(ciphertext)

    plaintext = ""

    for pair in digraphs:
        a, b = pair

        row1, col1 = find_position(matrix, a)
        row2, col2 = find_position(matrix, b)

        if row1 == row2:
            # Same row: move one position left
            plaintext += matrix[row1][(col1 - 1) % 5]
            plaintext += matrix[row2][(col2 - 1) % 5]

        elif col1 == col2:
            # Same column: move one position up
            plaintext += matrix[(row1 - 1) % 5][col1]
            plaintext += matrix[(row2 - 1) % 5][col2]

        else:
            # Rectangle rule
            plaintext += matrix[row1][col2]
            plaintext += matrix[row2][col1]

    return plaintext


def digraph_frequency(ciphertext):
    """
    Perform digraph frequency analysis.
    """
    ciphertext = ''.join(c for c in ciphertext.upper() if c.isalpha())

    frequencies = Counter(
        ciphertext[i:i + 2]
        for i in range(0, len(ciphertext) - 1, 2)
    )

    return frequencies


def remove_padding(decrypted_text, original_plaintext):
    """
    Remove padding X characters inserted during preparation.
    This is used only for verification/display.
    """
    original = ''.join(
        c for c in original_plaintext.upper() if c.isalpha()
    ).replace('J', 'I')

    result = []
    i = 0

    while i < len(decrypted_text):
        # X between two identical letters is padding.
        if (
            decrypted_text[i] == 'X'
            and i > 0
            and i + 1 < len(decrypted_text)
            and decrypted_text[i - 1] == decrypted_text[i + 1]
        ):
            i += 1
        else:
            result.append(decrypted_text[i])
            i += 1

    result = ''.join(result)

    # Remove final padding X if it was added because of odd length.
    if len(result) > len(original) and result.endswith('X'):
        result = result[:-1]

    return result


def verify(keyword, plaintext, ciphertext):
    """
    Verify by decrypting ciphertext and re-encrypting
    the prepared plaintext.
    """
    matrix = generate_key_matrix(keyword)

    decrypted = playfair_decrypt(ciphertext, matrix)
    original_digraphs = prepare_plaintext(plaintext)
    reencrypted = playfair_encrypt(original_digraphs, matrix)

    if reencrypted == ciphertext:
        return True, decrypted, reencrypted

    return False, decrypted, reencrypted


def main():
    keyword = "MONARCHY"
    plaintext = "INSTRUMENTS"

    # 1. Generate key matrix
    matrix = generate_key_matrix(keyword)

    print("Key Matrix")
    for row in matrix:
        print(" ".join(row))

    # 2. Prepare plaintext
    digraphs = prepare_plaintext(plaintext)

    print("\nPrepared Digraphs:")
    print(" ".join(digraphs))

    # 3. Encrypt
    ciphertext = playfair_encrypt(digraphs, matrix)

    print("\nCiphertext:")
    print(ciphertext)

    # 4. Decrypt
    decrypted = playfair_decrypt(ciphertext, matrix)

    print("\nDecrypted Text:")
    print(decrypted)

    # 5. Digraph frequency analysis
    frequencies = digraph_frequency(ciphertext)

    print("\nDigraph Frequency Analysis:")
    for digraph, count in frequencies.items():
        print(f"{digraph}: {count}")

    # 6. Verification
    success, decrypted, reencrypted = verify(
        keyword, plaintext, ciphertext
    )

    print("\nVerification:")
    print("SUCCESS" if success else "FAILED")


if __name__ == "__main__":
    main()

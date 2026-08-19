from shift_cipher import decrypt


# Expected English letter frequencies
expected_frequencies = {
    'a': 8.167,
    'b': 1.492,
    'c': 2.782,
    'd': 4.253,
    'e': 12.702,
    'f': 2.228,
    'g': 2.015,
    'h': 6.094,
    'i': 6.966,
    'j': 0.153,
    'k': 0.772,
    'l': 4.025,
    'm': 2.406,
    'n': 6.749,
    'o': 7.507,
    'p': 1.929,
    'q': 0.095,
    'r': 5.987,
    's': 6.327,
    't': 9.056,
    'u': 2.758,
    'v': 0.978,
    'w': 2.360,
    'x': 0.150,
    'y': 1.974,
    'z': 0.074
}


def calculate_chi_square(text):
    text = text.lower()

    letters = []

    for char in text:
        if char.isalpha():
            letters.append(char)

    total_letters = len(letters)

    if total_letters == 0:
        return float("inf")

    chi_square = 0

    for letter in expected_frequencies:

        observed = letters.count(letter)

        expected = (
            expected_frequencies[letter] / 100
        ) * total_letters

        chi_square += (
            (observed - expected) ** 2
        ) / expected

    return chi_square


def chi_square_attack(ciphertext):

    best_key = 0
    best_plaintext = ""

    lowest_score = float("inf")

    for key in range(26):

        plaintext = decrypt(ciphertext, key)

        score = calculate_chi_square(plaintext)

        print(
            "Key:",
            key,
            "| Chi-Square:",
            round(score, 2),
            "|",
            plaintext
        )

        if score < lowest_score:

            lowest_score = score
            best_key = key
            best_plaintext = plaintext

    return best_key, best_plaintext, lowest_score


if __name__ == "__main__":

    ciphertext = "KHOOR ZRUOG"

    key, plaintext, score = chi_square_attack(ciphertext)

    print("\nBest Key:", key)
    print("Plaintext:", plaintext)
    print("Chi-Square:", round(score, 2))

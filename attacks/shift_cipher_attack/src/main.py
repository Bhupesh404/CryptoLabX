from shift_cipher import encrypt
from brute_force_dictionary import (
    load_dictionary,
    brute_force_dictionary
)
from chi_square_attack import chi_square_attack


DICTIONARY_PATH = "../dictionary/english_words.txt"


def run_test(plaintext, actual_key):
    print("\n" + "=" * 60)
    print("TEST CASE")
    print("=" * 60)

    ciphertext = encrypt(plaintext, actual_key)

    print("Plaintext :", plaintext)
    print("Actual Key:", actual_key)
    print("Ciphertext:", ciphertext)

    # Dictionary Attack
    dictionary = load_dictionary(DICTIONARY_PATH)

    dict_key, dict_plaintext, dict_score = \
        brute_force_dictionary(ciphertext, dictionary)

    # Chi-Square Attack
    chi_key, chi_plaintext, chi_score = \
        chi_square_attack(ciphertext)

    print("\n" + "-" * 60)
    print("FINAL RESULTS")
    print("-" * 60)

    print("Actual Key       :", actual_key)
    print("Dictionary Key   :", dict_key)
    print("Dictionary Text  :", dict_plaintext)
    print("Dictionary Score :", dict_score)

    print("Chi-Square Key   :", chi_key)
    print("Chi-Square Text  :", chi_plaintext)
    print("Chi-Square Score :", round(chi_score, 2))

    print("\nDictionary Correct?:",
          dict_key == actual_key)

    print("Chi-Square Correct?:",
          chi_key == actual_key)


if __name__ == "__main__":

    test_cases = [
        ("THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG", 3),
        ("THIS IS A SIMPLE CRYPTOGRAPHY TEST", 7),
        ("COMPUTER SCIENCE AND INFORMATION SECURITY", 10),
        ("THE SHIFT CIPHER IS EASY TO BREAK", 15),
        ("CRYPTOGRAPHY PROVIDES DATA SECURITY", 20)
    ]

    for plaintext, key in test_cases:
        run_test(plaintext, key)

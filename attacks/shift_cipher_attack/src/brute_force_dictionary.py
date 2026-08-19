from shift_cipher import decrypt


def load_dictionary(filename):
    words = set()

    with open(filename, "r") as file:
        for line in file:
            word = line.strip().lower()

            if word:
                words.add(word)

    return words


def dictionary_score(text, dictionary):
    words = text.lower().split()
    score = 0

    for word in words:
        word = word.strip(".,!?;:")

        if word in dictionary:
            score += 1

    return score


def brute_force_dictionary(ciphertext, dictionary):
    best_key = 0
    best_plaintext = ""
    best_score = -1

    for key in range(26):
        plaintext = decrypt(ciphertext, key)
        score = dictionary_score(plaintext, dictionary)

        print("Key:", key, "| Score:", score, "|", plaintext)

        if score > best_score:
            best_score = score
            best_key = key
            best_plaintext = plaintext

    return best_key, best_plaintext, best_score


if __name__ == "__main__":
    dictionary = load_dictionary(
        "../dictionary/english_words.txt"
    )

    ciphertext = "KHOOR ZRUOG"

    key, plaintext, score = brute_force_dictionary(
        ciphertext,
        dictionary
    )

    print("\nBest Key:", key)
    print("Plaintext:", plaintext)
    print("Score:", score)

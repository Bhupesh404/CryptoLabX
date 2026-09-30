from collections import Counter
from math import gcd
from functools import reduce


# ---------------------------------------------------------
# 1. PREPROCESS CIPHERTEXT
# ---------------------------------------------------------
def clean_ciphertext(ciphertext):
    """
    Remove spaces, newlines, and special characters.
    Convert ciphertext to uppercase.
    """
    return ''.join(ch for ch in ciphertext.upper() if ch.isalpha())


# ---------------------------------------------------------
# 2. FIND REPEATED PATTERNS
# ---------------------------------------------------------
def find_repeated_patterns(ciphertext, min_length=3, max_length=5):
    """
    Find repeated sequences of length 3 to 5.
    Returns a dictionary:
        pattern -> list of positions
    """
    patterns = {}

    for length in range(min_length, max_length + 1):
        for i in range(len(ciphertext) - length + 1):
            pattern = ciphertext[i:i + length]

            if pattern not in patterns:
                patterns[pattern] = []

            patterns[pattern].append(i)

    # Keep only patterns that occur more than once
    repeated = {
        pattern: positions
        for pattern, positions in patterns.items()
        if len(positions) > 1
    }

    return repeated


# ---------------------------------------------------------
# 3. CALCULATE DISTANCES
# ---------------------------------------------------------
def calculate_distances(repeated_patterns):
    """
    Calculate distances between consecutive occurrences
    of repeated patterns.
    """
    distances = []

    for pattern, positions in repeated_patterns.items():
        for i in range(len(positions) - 1):
            distance = positions[i + 1] - positions[i]

            distances.append((pattern, distance))

    return distances


# ---------------------------------------------------------
# 4. FIND FACTORS
# ---------------------------------------------------------
def find_factors(number):
    """
    Find all factors of a number.
    """
    factors = []

    for i in range(2, number + 1):
        if number % i == 0:
            factors.append(i)

    return factors


# ---------------------------------------------------------
# 5. KASISKI ANALYSIS
# ---------------------------------------------------------
def kasiski_analysis(ciphertext):
    """
    Perform Kasiski examination.

    Count factors of repeated-pattern distances.
    The most frequent factors are probable key lengths.
    """
    repeated = find_repeated_patterns(ciphertext)
    distances = calculate_distances(repeated)

    factor_count = Counter()

    for pattern, distance in distances:
        factors = find_factors(distance)

        for factor in factors:
            # Usually Vigenere keys are relatively short.
            if 2 <= factor <= 20:
                factor_count[factor] += 1

    candidates = factor_count.most_common()

    return candidates, repeated, distances


# ---------------------------------------------------------
# 6. CALCULATE INDEX OF COINCIDENCE
# ---------------------------------------------------------
def calculate_ic(text):
    """
    Calculate Index of Coincidence.
    """
    n = len(text)

    if n <= 1:
        return 0

    counts = Counter(text)

    numerator = sum(
        count * (count - 1)
        for count in counts.values()
    )

    denominator = n * (n - 1)

    return numerator / denominator


# ---------------------------------------------------------
# 7. SPLIT INTO GROUPS
# ---------------------------------------------------------
def split_into_groups(ciphertext, key_length):
    """
    Divide ciphertext into groups according to key position.
    """
    groups = []

    for i in range(key_length):
        group = ciphertext[i::key_length]
        groups.append(group)

    return groups


# ---------------------------------------------------------
# 8. FREQUENCY ANALYSIS
# ---------------------------------------------------------
def frequency_analysis(group):
    """
    Calculate A-Z frequency for a group.
    """
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    counts = Counter(group)

    return {
        letter: counts.get(letter, 0)
        for letter in alphabet
    }


# ---------------------------------------------------------
# 9. FIND CAESAR SHIFT
# ---------------------------------------------------------
def find_shift(group):
    """
    Estimate Caesar shift using chi-square frequency analysis.

    For each possible shift, decrypt the group and compare
    its frequency distribution with standard English.
    """

    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    # Standard English letter frequencies
    english_freq = {
        'A': 0.08167,
        'B': 0.01492,
        'C': 0.02782,
        'D': 0.04253,
        'E': 0.12702,
        'F': 0.02228,
        'G': 0.02015,
        'H': 0.06094,
        'I': 0.06966,
        'J': 0.00153,
        'K': 0.00772,
        'L': 0.04025,
        'M': 0.02406,
        'N': 0.06749,
        'O': 0.07507,
        'P': 0.01929,
        'Q': 0.00095,
        'R': 0.05987,
        'S': 0.06327,
        'T': 0.09056,
        'U': 0.02758,
        'V': 0.00978,
        'W': 0.02360,
        'X': 0.00150,
        'Y': 0.01974,
        'Z': 0.00074
    }

    n = len(group)
    best_shift = 0
    best_score = float('inf')

    for shift in range(26):

        decrypted = ""

        for ch in group:
            value = (ord(ch) - ord('A') - shift) % 26
            decrypted += chr(value + ord('A'))

        counts = Counter(decrypted)

        chi_square = 0

        for letter in alphabet:
            observed = counts.get(letter, 0)
            expected = english_freq[letter] * n

            if expected > 0:
                chi_square += (
                    (observed - expected) ** 2
                ) / expected

        if chi_square < best_score:
            best_score = chi_square
            best_shift = shift

    return best_shift


# ---------------------------------------------------------
# 10. FIND KEY
# ---------------------------------------------------------
def find_key(groups):
    """
    Find the probable Vigenere key from Caesar shifts.
    """
    key = ""

    for group in groups:
        shift = find_shift(group)
        key += chr(shift + ord('A'))

    return key


# ---------------------------------------------------------
# 11. VIGENERE DECRYPT
# ---------------------------------------------------------
def vigenere_decrypt(ciphertext, key):
    """
    Decrypt ciphertext using recovered key.
    """
    plaintext = ""

    for i, ch in enumerate(ciphertext):
        cipher_value = ord(ch) - ord('A')
        key_value = ord(key[i % len(key)]) - ord('A')

        plain_value = (cipher_value - key_value) % 26

        plaintext += chr(plain_value + ord('A'))

    return plaintext


# ---------------------------------------------------------
# 12. VIGENERE ENCRYPT
# ---------------------------------------------------------
def vigenere_encrypt(plaintext, key):
    """
    Encrypt plaintext using Vigenere key.
    """
    ciphertext = ""

    for i, ch in enumerate(plaintext):
        plain_value = ord(ch) - ord('A')
        key_value = ord(key[i % len(key)]) - ord('A')

        cipher_value = (plain_value + key_value) % 26

        ciphertext += chr(cipher_value + ord('A'))

    return ciphertext


# ---------------------------------------------------------
# 13. VERIFY
# ---------------------------------------------------------
def verify(original_ciphertext, plaintext, key):
    """
    Re-encrypt plaintext and compare it with original ciphertext.
    """
    encrypted = vigenere_encrypt(plaintext, key)

    return encrypted == original_ciphertext


# ---------------------------------------------------------
# PRINT FREQUENCY TABLE
# ---------------------------------------------------------
def print_frequency_table(groups):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    for i, group in enumerate(groups):
        frequencies = frequency_analysis(group)

        print("\nGroup", i + 1)
        print("Letters :", " ".join(alphabet))
        print("Counts  :", " ".join(
            str(frequencies[ch]).rjust(2)
            for ch in alphabet
        ))

        print("IC      :", round(calculate_ic(group), 4))


# ---------------------------------------------------------
# MAIN PROGRAM
# ---------------------------------------------------------
def main():

    # Ciphertext 1 - Odd Group Number
    ciphertext = """
    DAZFI SFSPA VQLSN PXYSZ WXALC DAFGQ UISMT PHZGA
    MKTTF TCCFX
    KFCRG GLPFE TZMMM ZOZDE ADWVZ WMWKV GQSOH QSVHP
    WFKLS LEASE
    PWHMJ EGKPU RVSXJ XVBWV POSDE TEQTX OBZIK WCXLW
    NUOVJ MJCLL
    OEOFA ZENVM JILOW ZEKAZ EJAQD ILSWW ESGUG KTZGQ
    ZVRMN WTQSE
    OTKTK PBSTA MQVER MJEGL JQRTL GFJYG SPTZP GTACM
    OECBX SESCI
    YGUFP KVILL TWDKS ZODFW FWEAA PQTFS TQIRG MPMEL
    RYELH QSVWB
    AWMOS DELHM UZGPG YEKZU KWTAM ZJMLS EVJQT GLAWV
    OVVXH KWQIL
    IEUYS ZWXAH HUSZO GMUZQ CIMVZ UVWIF JJHPW VXFSE
    TZEDF
    """

    # -----------------------------------------------------
    # Step 1: Clean ciphertext
    # -----------------------------------------------------
    ciphertext = clean_ciphertext(ciphertext)

    print("=" * 70)
    print("VIGENERE CIPHER CRYPTANALYSIS")
    print("Group Number: 15 (Odd)")
    print("=" * 70)

    print("\nCiphertext length:", len(ciphertext))

    # -----------------------------------------------------
    # Step 2: Kasiski Examination
    # -----------------------------------------------------
    candidates, repeated, distances = kasiski_analysis(ciphertext)

    print("\nKASISKI ANALYSIS")
    print("-" * 70)

    print("\nRepeated patterns:")

    # Display a limited number of repeated patterns
    displayed = 0

    for pattern, positions in repeated.items():

        if len(positions) > 1:
            print(
                pattern,
                "-> positions:",
                positions
            )

            displayed += 1

            if displayed >= 20:
                break

    print("\nDistance values:")

    for pattern, distance in distances[:30]:
        print(
            "Pattern:",
            pattern,
            "Distance:",
            distance
        )

    print("\nCandidate key lengths based on Kasiski:")
    print(candidates[:10])

    # -----------------------------------------------------
    # Step 3: Select key length
    # -----------------------------------------------------
    #
    # Kasiski gives candidate lengths. We combine this with
    # Index of Coincidence to select the most likely length.
    #

    possible_lengths = [length for length, count in candidates[:10]]

    if not possible_lengths:
        possible_lengths = list(range(2, 13))

    print("\nINDEX OF COINCIDENCE ANALYSIS")
    print("-" * 70)

    length_scores = []

    for length in possible_lengths:

        groups = split_into_groups(ciphertext, length)

        avg_ic = sum(
            calculate_ic(group)
            for group in groups
        ) / length

        length_scores.append(
            (length, avg_ic)
        )

        print(
            "Key length:",
            length,
            "Average IC:",
            round(avg_ic, 4)
        )

    # Select length with highest average IC
    estimated_key_length = max(
        length_scores,
        key=lambda x: x[1]
    )[0]

    print("\nEstimated key length:",
          estimated_key_length)

    # -----------------------------------------------------
    # Step 4: Split ciphertext
    # -----------------------------------------------------
    groups = split_into_groups(
        ciphertext,
        estimated_key_length
    )

    print("\nCIPHERTEXT GROUPS")
    print("-" * 70)

    for i, group in enumerate(groups):
        print(
            "Group",
            i + 1,
            ":",
            group
        )

    # -----------------------------------------------------
    # Step 5: Frequency Analysis
    # -----------------------------------------------------
    print("\nFREQUENCY TABLES")
    print("-" * 70)

    print_frequency_table(groups)

    # -----------------------------------------------------
    # Step 6: Recover Key
    # -----------------------------------------------------
    key = find_key(groups)

    print("\nRECOVERED KEY")
    print("-" * 70)

    print("Key:", key)

    # -----------------------------------------------------
    # Step 7: Decrypt
    # -----------------------------------------------------
    plaintext = vigenere_decrypt(
        ciphertext,
        key
    )

    print("\nRECOVERED PLAINTEXT")
    print("-" * 70)

    # Print plaintext in blocks of 80 characters
    for i in range(0, len(plaintext), 80):
        print(plaintext[i:i + 80])

    # -----------------------------------------------------
    # Step 8: Verification
    # -----------------------------------------------------
    print("\nVERIFICATION")
    print("-" * 70)

    result = verify(
        ciphertext,
        plaintext,
        key
    )

    re_encrypted = vigenere_encrypt(
        plaintext,
        key
    )

    print(
        "Re-encrypted ciphertext matches original:",
        result
    )

    if result:
        print("Verification successful!")
    else:
        print("Verification failed.")

    print("\nOriginal ciphertext length:",
          len(ciphertext))

    print("Re-encrypted ciphertext length:",
          len(re_encrypted))

    print("=" * 70)


# ---------------------------------------------------------
# RUN PROGRAM
# ---------------------------------------------------------
if __name__ == "__main__":
    main()

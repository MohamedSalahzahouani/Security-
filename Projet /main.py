import binascii
import sys
import math
import random
import unittest
from math import sqrt
import matplotlib.pyplot as plt  # Optionnel pour plots

# ========================================
# UTILITAIRES : LanguageScore, Frequency
# ========================================
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

# English letter frequencies (approximate %)
ENGLISH_FREQS = {
    'E': 12.70, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97, 'N': 6.75, 'S': 6.33, 'H': 6.09,
    'R': 5.99, 'D': 4.25, 'L': 4.03, 'C': 2.78, 'U': 2.76, 'M': 2.41, 'W': 2.36, 'F': 2.23,
    'G': 2.02, 'Y': 1.97, 'P': 1.93, 'B': 1.29, 'V': 0.98, 'K': 0.77, 'J': 0.15, 'X': 0.15,
    'Q': 0.10, 'Z': 0.07
}

# French letter frequencies (approximate %)
FRENCH_FREQS = {
    'E': 14.71, 'S': 7.94, 'A': 7.63, 'I': 7.52, 'T': 7.24, 'N': 7.09, 'R': 6.69, 'U': 6.31,
    'L': 5.45, 'O': 5.37, 'D': 3.66, 'C': 3.26, 'P': 3.02, 'M': 2.96, 'V': 1.62, 'Q': 1.36,
    'F': 1.06, 'B': 0.90, 'G': 0.86, 'H': 0.73, 'J': 0.54, 'Z': 0.32, 'X': 0.38, 'Y': 0.24,
    'K': 0.04, 'W': 0.11
}


def get_letter_counts(text):
    text = text.upper()
    counts = {}
    total = 0
    for char in text:
        if char.isalpha():
            counts[char] = counts.get(char, 0) + 1
            total += 1
    return counts, total


def score_text(text, language='english'):
    target_freqs = ENGLISH_FREQS if language.lower() == 'english' else FRENCH_FREQS
    counts, total_letters = get_letter_counts(text)
    if total_letters == 0:
        return float('inf')
    chi_squared_sum = 0.0
    for letter, expected_percent in target_freqs.items():
        observed = counts.get(letter, 0)
        expected = total_letters * (expected_percent / 100.0)
        if expected > 0:
            chi_squared_sum += ((observed - expected) ** 2) / expected
    return chi_squared_sum


def detect_language_and_score(text):
    score_en = score_text(text, 'english')
    score_fr = score_text(text, 'french')
    if score_en < score_fr:
        return 'english', score_en
    else:
        return 'french', score_fr


def frequency_analysis(text):
    text = text.upper()
    letter_frequencies = {letter: 0 for letter in LETTERS}
    for letter in text:
        if letter in LETTERS:
            letter_frequencies[letter] += 1
    return letter_frequencies


def plot_distribution(frequencies):
    try:
        plt.bar(frequencies.keys(), frequencies.values())
        plt.title("Fréquence des lettres")
        plt.show()
    except ImportError:
        print("matplotlib non installé. Ignoré.")


# ========================================
# CÉSAR : Encrypt/Decrypt/Brute/Auto/Freq
# ========================================
KEY_CESAR = 3  # Fixed pour exemple


def caesar_encrypt(plain_text):
    cipher_text = ''
    plain_text = plain_text.upper()
    for c in plain_text:
        if c in ALPHABET:
            index = (ALPHABET.find(c) + KEY_CESAR) % len(ALPHABET)
            cipher_text += ALPHABET[index]
        else:
            cipher_text += c
    return cipher_text


def caesar_decrypt(cipher_text):
    plain_text = ''
    cipher_text = cipher_text.upper()
    for c in cipher_text:
        if c in ALPHABET:
            index = (ALPHABET.find(c) - KEY_CESAR) % len(ALPHABET)
            plain_text += ALPHABET[index]
        else:
            plain_text += c
    return plain_text


def decrypt_caesar(cipher_text, key):
    plain_text = ''
    for c in cipher_text.upper():
        if c in ALPHABET:
            index = (ALPHABET.find(c) - key) % len(ALPHABET)
            plain_text += ALPHABET[index]
        else:
            plain_text += c
    return plain_text


def break_caesar(cipher_text):
    best_score = float('inf')
    best_key = 0
    best_text = ""
    best_lang = 'unknown'
    for key in range(26):
        decrypted = decrypt_caesar(cipher_text, key)
        lang, score = detect_language_and_score(decrypted)
        if score < best_score:
            best_score = score
            best_key = key
            best_text = decrypted
            best_lang = lang
    return best_key, best_text, best_score, best_lang


def crack_caesar_brute(cipher_text):
    for key in range(len(ALPHABET)):
        plain_text = decrypt_caesar(cipher_text, key)
        print(f"Key {key}: {plain_text}")


def caesar_crack_freq(text):
    freq = frequency_analysis(text)
    sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    possible_key = (ALPHABET.find(sorted_freq[0][0]) - ALPHABET.find('E')) % 26
    return possible_key


# ========================================
# VIGENERE : Encrypt/Decrypt/Breaker
# ========================================
def vigenere_encrypt(plain_text, key):
    plain_text = plain_text.upper()
    key = key.upper()
    cipher_text = ''
    key_index = 0
    for character in plain_text:
        if character in ALPHABET:
            index = (ALPHABET.find(character) + ALPHABET.find(key[key_index % len(key)])) % len(ALPHABET)
            cipher_text += ALPHABET[index]
            key_index += 1
        else:
            cipher_text += character
    return cipher_text


def vigenere_decrypt(cipher_text, key):
    cipher_text = cipher_text.upper()
    key = key.upper()
    plain_text = ''
    key_index = 0
    for character in cipher_text:
        if character in ALPHABET:
            index = (ALPHABET.find(character) - ALPHABET.find(key[key_index % len(key)])) % len(ALPHABET)
            plain_text += ALPHABET[index]
            key_index += 1
        else:
            plain_text += character
    return plain_text


def get_index_of_coincidence(text):
    text = text.upper()
    counts = {}
    total_len = 0
    for c in text:
        if c in ALPHABET:
            counts[c] = counts.get(c, 0) + 1
            total_len += 1
    if total_len <= 1:
        return 0.0
    numerator = sum(count * (count - 1) for count in counts.values())
    return numerator / (total_len * (total_len - 1))


def find_key_length(text, max_len=20):
    clean_text = "".join(c for c in text.upper() if c in ALPHABET)
    candidate_lengths = []
    for length in range(1, min(max_len, len(clean_text)) + 1):
        columns = [''] * length
        for i, char in enumerate(clean_text):
            columns[i % length] += char
        avg_ic = sum(get_index_of_coincidence(col) for col in columns if len(col) > 1) / max(1, sum(
            1 for col in columns if len(col) > 1))
        candidate_lengths.append((length, avg_ic))
    candidate_lengths.sort(key=lambda x: abs(x[1] - 0.07))
    return candidate_lengths[0][0] if candidate_lengths else 1


def break_vigenere_key(text, key_len):
    clean_text = "".join(c for c in text.upper() if c in ALPHABET)
    key = ""
    for i in range(key_len):
        column = ""
        j = i
        while j < len(clean_text):
            column += clean_text[j]
            j += key_len
        best_shift, _, _, _ = break_caesar(column)  # Réutilise César breaker
        key += ALPHABET[best_shift]
    # Simplifie clé répétée
    for l in range(1, len(key) // 2 + 1):
        if len(key) % l == 0 and key == key[:l] * (len(key) // l):
            return key[:l]
    return key


# ========================================
# SMART CRYPTANALYST : Analyse auto
# ========================================
def analyze_and_break(cipher_text):
    print(f"Analyse de texte (len={len(cipher_text)})...")
    results = []
    # 1. César
    c_key, c_text, c_score, c_lang = break_caesar(cipher_text)
    results.append({'method': 'César', 'key': c_key, 'text': c_text, 'score': c_score, 'lang': c_lang})
    # 2. Vigenère
    estimated_len = find_key_length(cipher_text)
    v_key = break_vigenere_key(cipher_text, estimated_len)
    v_text = vigenere_decrypt(cipher_text, v_key)
    v_lang, v_score = detect_language_and_score(v_text)
    results.append({'method': 'Vigenère', 'key': v_key, 'text': v_text, 'score': v_score, 'lang': v_lang})
    # Tri par score (plus bas = meilleur)
    results.sort(key=lambda x: x['score'])
    return results[0], results


# ========================================
# MODERNES (AES/DES/RSA/OTP) - Éducatif, non pour breaking auto
# ========================================
try:
    from Crypto.Cipher import AES, DES
    from Crypto.Util.Padding import pad, unpad
    from Crypto.Random import get_random_bytes
    from Crypto.PublicKey import RSA
    from Crypto.Cipher import PKCS1_OAEP

    CRYPTO_AVAILABLE = True
except ImportError:
    print("pycryptodome manquant: pip install pycryptodome")
    CRYPTO_AVAILABLE = False


def aes_encrypt_decrypt(plaintext):
    if not CRYPTO_AVAILABLE:
        return "Crypto indisponible"
    key = b'mysecretpassword'
    cipher = AES.new(key, AES.MODE_CBC)
    padded = pad(plaintext.encode(), AES.block_size)
    ciphertext = cipher.encrypt(padded)
    print("AES Cipher (hex):", binascii.hexlify(ciphertext).decode())
    decrypt_cipher = AES.new(key, AES.MODE_CBC, cipher.iv)
    original = unpad(decrypt_cipher.decrypt(ciphertext), AES.block_size)
    return original.decode()


def des_encrypt_decrypt(plaintext):
    if not CRYPTO_AVAILABLE:
        return "Crypto indisponible"
    key = b'mysecret'  # 8 bytes
    cipher = DES.new(key, DES.MODE_CBC)
    padded = pad(plaintext.encode(), DES.block_size)
    ciphertext = cipher.encrypt(padded)
    print("DES Cipher (hex):", binascii.hexlify(ciphertext).decode())
    decrypt_cipher = DES.new(key, AES.MODE_CBC, cipher.iv)
    original = unpad(decrypt_cipher.decrypt(ciphertext), DES.block_size)
    return original.decode()


RANDOM_START = 1000
RANDOM_END = 100000


def is_prime(num):
    if num < 2: return False
    if num == 2: return True
    if num % 2 == 0: return False
    for i in range(3, int(sqrt(num)) + 1, 2):
        if num % i == 0: return False
    return True


def gcd(a, b):
    while b: a, b = b, a % b
    return a


def extended_gcd(a, b):
    if a == 0: return b, 0, 1
    g, x1, y1 = extended_gcd(b % a, a)
    return g, y1 - (b // a) * x1, x1


def mod_inverse(e, phi):
    g, x, _ = extended_gcd(e, phi)
    if g != 1: raise Exception("Pas d'inverse modulaire")
    return x % phi


def generate_large_prime():
    while True:
        num = random.randint(RANDOM_START, RANDOM_END)
        if is_prime(num): return num


def generate_rsa_keys():
    p = generate_large_prime()
    q = generate_large_prime()
    while p == q: q = generate_large_prime()
    n = p * q
    phi = (p - 1) * (q - 1)
    e = random.randrange(3, phi, 2)
    while gcd(e, phi) != 1: e = random.randrange(3, phi, 2)
    d = mod_inverse(e, phi)
    return (e, n), (d, n)


def rsa_encrypt(public_key, message):
    e, n = public_key
    return [pow(ord(char), e, n) for char in message]


def rsa_decrypt(private_key, cipher):
    d, n = private_key
    return ''.join(chr(pow(c, d, n)) for c in cipher)


def one_time_pad_encrypt(text):
    text = text.upper()
    key = [random.randint(0, 25) for _ in text]
    cipher_text = ''.join(ALPHABET[(ALPHABET.find(char) + k) % 26] for char, k in zip(text, key))
    freq = frequency_analysis(cipher_text)
    plot_distribution(freq)
    return cipher_text, key


# ========================================
# TESTS UNITAIRES
# ========================================
class TestCryptanalysis(unittest.TestCase):
    def test_scoring(self):
        text_en = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
        lang, score = detect_language_and_score(text_en)
        self.assertEqual(lang, 'english')
        text_fr = "LE VIF RENARD BRUN SAUTE PAR DESSUS LE CHIEN PARESSEUX"
        lang, score = detect_language_and_score(text_fr)
        self.assertEqual(lang, 'french')

    def test_caesar_auto(self):
        cipher = "FUBSWRJUDSKB LV DZHVRPH"  # Shift 3 sur "CRYPTOGRAPHY IS AWESOME"
        key, text, _, _ = break_caesar(cipher)
        self.assertEqual(key, 3)
        self.assertIn("CRYPTOGRAPHY", text.upper())

    def test_vigenere(self):
        plain = "CRYPTOGRAPHYIS"
        key = "KEY"
        cipher = vigenere_encrypt(plain, key)
        est_len = find_key_length(cipher * 10)  # Répète pour IC
        self.assertEqual(est_len, 3)
        found_key = break_vigenere_key(cipher * 10, 3)
        self.assertIn("K", found_key)
        dec = vigenere_decrypt(cipher, key)
        self.assertEqual(dec.upper(), plain.upper())


# ========================================
# MAIN : Smart Cryptanalyst
# ========================================
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        unittest.main(argv=[''], exit=False)
        sys.exit(0)
    elif len(sys.argv) > 1:
        try:
            with open(sys.argv[1], 'r') as f:
                input_text = f.read().strip()
        except:
            input_text = sys.argv[1]
    else:
        input_text = input("Entrez le message chiffré: ").strip()

    if not input_text:
        print("Texte vide.")
        sys.exit(0)

    print("=== Cryptanalyse Intelligente Automatique ===")
    best_result, all_results = analyze_and_break(input_text)

    print("\n" + "=" * 50)
    print("MEILLEUR RÉSULTAT")
    print("=" * 50)
    print(f"Méthode: {best_result['method']}")
    print(f"Clé: {best_result['key']}")
    print(f"Langue: {best_result['lang']}")
    print(f"Score: {best_result['score']:.2f} (plus bas = meilleur)")
    print("-" * 50)
    print("Déchiffré:")
    print(best_result['text'][:500] + ("..." if len(best_result['text']) > 500 else ""))

    print("\nAutres résultats:")
    for res in all_results[1:]:
        print(f"  {res['method']}: {res['text'][:100]}... (score {res['score']:.2f})")

    print("=" * 50)
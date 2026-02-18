# generates ciphertexts for the plaintexts in "plaintexts.txt" and saves in ref_ciphertexts.txt
from Crypto.Cipher import AES

def encrypt_n_plaintexts(input_file, output_file, key_hex, N):
    key = bytes.fromhex(key_hex)
    cipher = AES.new(key, AES.MODE_ECB)

    with open(input_file, 'r') as f_in, open(output_file, 'w') as f_out:
        count = 0
        for line in f_in:
            if count >= N:
                break

            hex_str = line.strip()
            if len(hex_str) != 32:
                print(f"⚠️ Skipping invalid line: {hex_str}")
                continue

            try:
                plaintext = bytes.fromhex(hex_str)
                ciphertext = cipher.encrypt(plaintext)
                f_out.write(ciphertext.hex() + '\n')
                count += 1
            except ValueError:
                print(f"❌ Invalid hex input: {hex_str}")

    print(f"✅ Encrypted {count} plaintexts and saved to {output_file}")

# Example usage
encrypt_n_plaintexts(
    input_file="plaintexts.txt",
    output_file="ref_ciphertexts.txt",
    key_hex="000102030405060708090a0b0c0d0e0f",
    # key_hex="00112233445566778899aabbccddeeff",
    N=10000  # Change N as needed
)

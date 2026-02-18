import os

def generate_hex_plaintexts(filename: str, N: int):
    with open(filename, 'w') as f:
        for _ in range(N):
            plaintext = os.urandom(16)  # 16 bytes = 128-bit AES block
            hex_str = plaintext.hex()
            f.write(hex_str + '\n')

# Example usage
generate_hex_plaintexts("plaintexts.txt", 10000)

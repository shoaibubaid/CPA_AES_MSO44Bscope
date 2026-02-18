# Test code for SERIAL_AES

import serial
import time

def bytes_to_hex_string(data):
    return ' '.join(f'{byte:02X}' for byte in data)

def main():
    ser = serial.Serial(port='COM6', baudrate=115200, timeout=2)
    time.sleep(2)  # Give time for USB serial to stabilize

    plaintext = bytes([0x49] * 16) 
    print(plaintext.hex())

    for i in range(25):
        print(f"\n===== Iteration {i+1} =====")
        print(">>> Sending plaintext:")
        print("ASCII :", plaintext.decode('ascii'))
        print("HEX   :", bytes_to_hex_string(plaintext))

        ser.write(plaintext) # Send data

        response = ser.read(16)  # Read response (expecting 48 bytes max: 16 hex bytes + spaces + \r\n)

        print("<<< Received ciphertext:")
        try:
            decoded = response.decode().strip()
            print("Raw   :", decoded)

            parts = decoded.split()
            formatted = ' '.join(parts)
            print("HEX   :", formatted)
        except UnicodeDecodeError:
            print("HEX   :", bytes_to_hex_string(response))

        time.sleep(0.1)  # Small delay between iterations if needed

    ser.close()
    print("\nDone sending all messages.")

if __name__ == "__main__":
    main()

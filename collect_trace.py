import drivers
import serial
import time
import matplotlib.pyplot as plt
import pyvisa
import csv
import os
import numpy as np
# import sys

ciphertext_list = []
trace_list = []

begin = time.time()
def load_first_n_hex_values(filename, N):
    hex_array = []
    with open(filename, 'r') as file:
        for i, line in enumerate(file):
            if i >= N:
                break
            hex_str = line.strip()
            if hex_str:
                byte_data = bytes.fromhex(hex_str)
                hex_array.append(byte_data)
    return hex_array


def generate_hex_values(filename):
    with open(filename, 'a') as file:        
        random_bytes = os.urandom(16)  # 16 bytes = 128 bits
        hex_value = random_bytes.hex()
        file.write(hex_value + '\n')
        return hex_value

def setup_scope():
    scope = drivers.TekConnect()
    scope.open_mso()
    scope.clear_mso()
    scope.initialize_settings()
    return scope

def reset_scope(scope):
    try:
        print("Resetting oscilloscope connection...")
        scope.close_mso()
        time.sleep(1)
    except Exception as e:
        print(f"Failed to close scope: {e}")
    try:
        scope = setup_scope()
        print("Scope reinitialized.")
    except Exception as e:
        print(f"Failed to reinitialize scope: {e}")
        scope = None
    return scope

def main():
    rm = pyvisa.ResourceManager()
    print("Available VISA resources:", rm.list_resources())
    filename = "plaintexts.txt"
    N = 10  # How many values to load
    hex_values_array = load_first_n_hex_values(filename, N)

    ser = None
    scope = None
    wfm2 = None  # Ensure it's defined even if something fails early


    try:
        # Setup serial
        ser = serial.Serial(port='COM6', baudrate=115200, timeout=0.05)
        # Setup scope
        scope = setup_scope()


        start_from = 0 #(this is the value + 1 of the completed values)
        for i in range(10): #just loop count as needed
            start = time.time()
            scope.trigger_mso()
            ser.write(hex_values_array[i+start_from])
            response = ser.read(16)
            ciphertext_list.append(response.hex()) 

            time.sleep(0.1)

            # Read waveform
            wfm2 = scope.read_waveform_mso()

            scope.clear_mso()
            trace_list.append(wfm2)
            print("count = ",i+start_from,"time taken = ",time.time()-start)

    except Exception as e:
        print(f"[VISA ERROR at iteration {i+start_from}]: {e}")

    finally:
        if ser and ser.is_open:
            ser.close()
            print("Serial port closed.")

        if scope:
            scope.close_mso()
            print("Oscilloscope closed.")
            
    rm.close()
    
    #change to .wfm later 
    with open("traces.csv", 'ab') as f:
        for j in range(len(ciphertext_list)):
            trace_str = ','.join(map(str, trace_list[j]))
            cipher_str = bytes.fromhex(ciphertext_list[j]).hex()
        # Prepare the line as a string
            line = (
                hex_values_array[j + start_from].hex() + ',' +
                
                cipher_str + ',' +
                trace_str + '\n'
            )
        
            f.write(line.encode('utf-8'))

    end = time.time()
    print("total time taken = ", end-begin)


if __name__ == "__main__":
    main()

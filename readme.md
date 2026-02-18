# Correlation Power Attack on AES using STM32F303RBT6 – Setup & Trace Collection Guide

---

## 1. Open STM32CubeIDE and Create the Project

1. Open **STM32CubeIDE**
2. Create a **New Project**
3. Choose the commercial product: `STM32F303RBT6`
4. Create the project

Set the **pinout configuration** as shown below:

![image1](img/pinout_configuration.png)

We need the following Python packages already installed:

- `pyserial`
- `pyvisa`
- `Crypto.Cipher`

---

## 2. Configure GPIO and USART

Choose the following pins and specifications:

- **PB3** as `USART2_TX`
- **PA15** as `USART2_RX`
- **PA12** as `GPIO_Output`
- **PC13** as `GPIO_Output (LED)`
- **PC14** as `GPIO_Output (LED)`
- **PC15** as `GPIO_Output (LED)`

In **Connectivity**:

- Use `USART2`
- Select **Asynchronous Mode**
- Set the clock to **115200 Bits/s**

Save the project (`Ctrl + S`).  
STM32CubeIDE will generate and open the project.

---

### Add AES Code to the Project

Copy and paste the code files from `aes_for_MCU` into:

- header files into `Core/Inc`
- source files into `Core/Src`

---

### Hardware Setup and Flashing

Set the board as shown below along with the JTAG connection.

Make sure:

- All pins are connected correctly
- Buttons and LEDs match the configuration
- Wiring is exactly as shown

Flash the AES firmware onto the board by pressing the **RUN** button in CubeIDE.

![image1](img/1.jpeg)

---

Now, we have successfully flashed the aes firmware onto the micro controller

## 3. Connect USB-to-TTL

![image1](img/2.jpeg)
Connect the USB-to-TTL module as follows:

- **RX/RXD → TX** (blue → PB3)
- **TX/TXD → RX** (green → PA15)
- **GND → GND** (black → GND)

Now:

1. Open **Device Manager**
2. Check the COM port number  
   (In my device it is `COM6`)

Run:

```bash
python aes_test.py
```


This checks whether communication is working properly.


![image1](img/3.jpeg)

---

## 4. Generate and Verify Reference Data

Generate reference plaintexts using:

```bash
python PT_gen.py
```
This will generate random plaintexts and stores them into the file `plaintexts.txt`

Verify that ciphertexts are generating properly using:

```bash
python ref_gen.py
```

---

## 5. Collecting Power Traces

### Oscilloscope Model

**Tektronix MSO44B**

![image1](img/5.jpeg)

Make sure the oscilloscope passes **self-calibration** during startup.

---

### Scope Connections

- Connect **Power Capture → Channel 2**
- Connect **Trigger → Channel 4**

You can change this but you should change the configuration in code.
![image1](img/6.jpeg)

---

### Trace Collection Procedure

1. Set the IP address in `drivers.py`
2. Select:
   - Number of plaintexts to load
   - Number of traces to collect
   - CSV line index (for collecting in installments)
   - Set the name of the plaintext file 
3. Select the required number of traces
4. Run:

```bash
python collect_trace.py
```


![image1](img/7.jpeg)

---

You are now ready to collect traces and proceed with further analysis.


---

---

## 6. Finding the Points of Interest (POI)

Since the sample size is very high, you need to find the **points of interest (POI)** for each S-box output so that the computation becomes easier and faster.

For that, run:

``` bash
python findpoi.py
```


This will output the sample indices that have high correlation with the S-box output.

Copy those values and paste them into `doCPA.py` as follows:

``` python
poi_list = [34614, 30018, 65005, 82977, 15040, 43933, 56450, 86481, 20165, 6379, 57870, 90632, 92155, 3052, 91880, 20528]
```


---

## 7. Performing CPA

Use the file `doCPA.py` to perform the **Correlation Power Analysis (CPA)** and recover the AES key.

To evaluate the effectiveness of the attack:

- Use `cpa_key_byte_rank.py`
- Use `cpa_plot_rank_live.py`

These scripts help you:

- Check the rank of the actual key byte
- Verify whether it appears in the **top 5 candidates**

The more traces you collect, the better and more reliable the attack becomes.

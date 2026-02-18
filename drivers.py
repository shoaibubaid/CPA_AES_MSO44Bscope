import time
import numpy as np
import pyvisa
from struct import unpack


class TekConnect:
    def __init__(self):
        self.rm = pyvisa.ResourceManager()
        self.scope = None

    def open_mso(self):
        try:
            self.scope = self.rm.open_resource("TCPIP0::10.130.6.31::inst0::INSTR")
            self.scope.write("*CLS")
            self.scope.timeout = 10000
            print("Oscilloscope connected:", self.scope.query("*IDN?").strip())
        except Exception as err:
            print("Failed to open oscilloscope:", str(err))

    def close_mso(self):
        if self.scope:
            self.scope.close() 
            print("Oscilloscope connection closed.")

    def read_waveform(self, channel):
        try:
            self.scope.write('DATA:SOU ' + channel)
            self.scope.write("DATA:WIDTH 1")
            self.scope.write("DATA:START 1")
            self.scope.write("DATA:STOP 500000")
            # self.scope.write('DATa:ENCdg RIBinary')
            self.scope.write('DATa:ENCdg RPB')
            # self.scope.write("HOR:RECO 6000")

            ymult = float(self.scope.query("WFMOutpre:YMULT?"))
            # print(ymult)
            yzero = float(self.scope.query("WFMOutpre:YZERO?"))
            # print(yzero)
            yoff = float(self.scope.query("WFMOutpre:YOFF?"))
            # print(yoff)
            # xincr = float(self.scope.query("WFMOutpre:XINCR?"))
            # recln = int(self.scope.query("wfmoutpre:nr_pt?"))
#            print recln
            # print xincr
            self.scope.write('CURVE?')
            data = self.scope.read_raw()

            
            # print data
            headerlen = 2 + int(data[1])
            # print headerlen
            # header = data[:headerlen]
            ADC_wave = data[headerlen:-1]
            #rint(ADC_wave)
            # yoff = 0
            # yzero = 0
            # ymult = 1
            ADC_wave = np.array(unpack('%sB' % len(ADC_wave), ADC_wave))
            volts = (ADC_wave - yoff) * ymult + yzero
            # print(len(volts))      

            # time = np.arange(0, xincr * len(volts), xincr)
            # pylab.plot(time, volts)
            # pylab.show()
            return volts
        except Exception as err:
            print ('Exception' + str(err.message))
            # finally:
            # print ('complete')


    def trigger_mso(self):
        try:
            self.scope.write("FPA:PRESS SING")

            while True:
                s = self.scope.query("TRIG:STATE?", delay=0.01)
                s = s.strip()
                # print s
                if ("REA" == s or "READY" == s):
                    break

                time.sleep(0.1)
                self.scope.write("FPA:PRESS SING")
                time.sleep(0.1)
        except Exception as err:
                print ('Exception' + str(err.message))
        finally:
                print("Tried triggering MSO")

    def initialize_settings(self):
        try:
            # Channel settings
            self.scope.write("SEL:CH1 OFF")
            self.scope.write("SEL:CH2 ON")
            self.scope.write("SEL:CH3 OFF")
            self.scope.write("SEL:CH4 ON")
            self.scope.write("SEL:MATH OFF")

            # CH2 (Power Trace)
            self.scope.write("CH2:BAN FULL")
            self.scope.write("CH2:COUP DC")
            self.scope.write("CH2:IMP 1M")
            self.scope.write("CH2:OFFS 3.18")
            self.scope.write("CH2:PRO:GAIN 1")
            self.scope.write("CH2:SCA 0.064")
            self.scope.write("CH2:INV OFF")

            # CH4 (Trigger)
            self.scope.write("CH4:BAN FULL")
            self.scope.write("CH4:COUP DC")
            self.scope.write("CH4:OFFS 0")
            self.scope.write("CH4:SCA 1")
            self.scope.write("CH4:INV OFF")  


            # Horizontal
            self.scope.write("HOR:DEL:MODE OFF")
            self.scope.write('HORizontal:MODe MANual')
            self.scope.write("HOR:SCA 6e-6")
            #self.scope.write("HOR:RESO 100000")
            # self.scope.write("HOR:RECO 10000")
            self.scope.write("HOR:POS 0")
            self.scope.write("HORizontal:MODe:SAMPLERate 1.5e9")

            # Trigger
            self.scope.write("TRIG:A:MOD NORM")
            self.scope.write("TRIG:A:TYP EDG")
            self.scope.write("TRIG:A:EDGE:COUP DC")
            self.scope.write("TRIG:A:EDGE:SLO RISE")
            self.scope.write("TRIG:A:EDGE:SOU CH4")
            self.scope.write("TRIG:B:STATE OFF")
            self.scope.write("TRIGGER:A:LEVEL:CH4 2") 

            #self.scope.write("DATA:WIDTH 1")
            #self.scope.write("DATA:START 1")
            #self.scope.write("DATA:STOP 100000")
            #self.scope.write('DATa:ENCdg RIBinary')
            # self.scope.write('DATa:ENCdg RPB')
            # self.scope.write("HOR:RECO 250000")

            print("Oscilloscope initialized with all settings.")

        except Exception as err:
            print("Exception in initialize_settings:", str(err))
            self.close_mso()

    def read_waveform_mso(self):
        try:
            waveform = self.read_waveform("CH2")
            return waveform
        except Exception as err:
            print("Exception in read_waveform_mso:", str(err))
            self.close_mso()
            return None

    def clear_mso(self):
        try:
            self.scope.write("*CLS")
            print("Buffer cleared.")
        except Exception as err:
            print("Exception in clear_mso:", str(err))

    def reset_mso(self):
        try:
            self.scope.write("*RST")
            print("Oscilloscope reset.")
        except Exception as err:
            print("Exception in reset_mso:", str(err))


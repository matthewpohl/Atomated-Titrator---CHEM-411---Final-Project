from machine import Pin, ADC, I2C, PWM
import time
import i2c_lcd
import hcsr04


class Pump:
    def __init__(self, pin_num=5, v_inc=0.1, wait_time=100):
        self.peri_pump = PWM(Pin(pin_num), freq=5000)
        self.peri_pump.duty_u16(0)
        self.colourimeter = Colourimeter()
        self.display = Display()
        
    def dispense(self, v_inc):
        duty = int(v_inc * 65535)
        self.peri_pump.duty_u16(duty)
        time.sleep_ms(100)
        self.peri_pump.duty_u16(0)
        
class Colourimeter:
    def __init__(self):
        self.light = Pin(12, Pin.OUT)
        self.detector = ADC(Pin(34))
        self.display = Display()
        
    
    def read(self, blank_reading = 35000, dark_reading = 65535):
        reading = self.detector.read_u16()
        
        transmittance = round(((reading - dark_reading) / (blank_reading - dark_reading)) * 100, 1)
        print('READDD')
        return transmittance
        

class Display:
    def __init__(self, scl=22, sda=23, addr=0x27):
        self.i2c = I2C(0, scl=Pin(scl), sda=Pin(sda))
        self.lcd = i2c_lcd.I2cLcd(self.i2c, addr, 2, 16)
        time.sleep_ms(2)

    def update_screen(self, transmittance, v_tot):
        self.lcd.clear()
        self.lcd.putstr(f"{transmittance}% TR")
        self.lcd.move_to(0,1)
        self.lcd.putstr(f"{v_tot:.3f} ml ADDED")
        
    def final(self, v_tot):
        self.lcd.clear()
        self.lcd.putstr("Titration Done")
        self.lcd.move_to(0,1)
        self.lcd.putstr(f"V Added: {v_tot:.3f}")
        time.sleep(1)

            
        
class Controller:
    def __init__(self):
        self.display = Display()
        self.colourimeter = Colourimeter()
        self.pump = Pump()
        
        self.startButton = Pin(27, Pin.IN, Pin.PULL_UP)
        self.resetButton = Pin(4, Pin.IN, Pin.PULL_UP)
        
        self.v_tot = 0
        self.transmittance = 100
    
    def Run(self):
        
        self.display.update_screen(self.transmittance, self.v_tot)

        
        while True:
            
            if self.startButton.value() == 0:
                
                print("Starting Titration...")
                current_t = self.colourimeter.read()
                
                self.colourimeter.read()
                
                while current_t <= 100:
        
                    if current_t > 80:
                        v_inc = 0.001
                    elif current_t > 50:
                        v_inc = 0.01
                    else:
                        v_inc = 0.1
                
                    # 3. Action
                    self.v_tot += v_inc
                    self.pump.dispense(v_inc)
                    self.display.update_screen(current_t, self.v_tot)
                    current_t = self.colourimeter.read()
                    
                self.display.final(self.v_tot)
                
                
                time.sleep(0.1) # Debounce/Stability
                
            
controller = Controller()
controller.Run()
        


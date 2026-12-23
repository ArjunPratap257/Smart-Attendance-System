from RPLCD.i2c import CharLCD
from time import sleep
from gpiozero import LED
global led
led = LED(16)
lcd = CharLCD(
    i2c_expander='PCF8574',
    address=0x27,
    port=1,
    cols=16,
    rows=2
)
while True:
    lcd.clear()  
    lcd.write_string("chal gai lcd")
    sleep(1)
    lcd.clear()
    lcd.write_string("letsgoo")
    sleep(1)
    led.on()
    time.sleep(2)
    led.off()
    time.sleep(1)
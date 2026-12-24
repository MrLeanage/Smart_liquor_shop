import sys
import time
import threading

HAS_GPIO = False
if sys.platform != "win32":
    try:
        import RPi.GPIO as GPIO
        HAS_GPIO = True
    except:
        HAS_GPIO = False

LOCK_PIN = 18

def init_gpio():
    if HAS_GPIO:
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(LOCK_PIN, GPIO.OUT)
        GPIO.output(LOCK_PIN, GPIO.LOW)
        print("GPIO Initialized")

def _unlock_logic(duration, on_complete_callback):
    if HAS_GPIO:
        GPIO.output(LOCK_PIN, GPIO.HIGH)
    print("LOCK: Hardware ON")
    
    time.sleep(duration)
    
    if HAS_GPIO:
        GPIO.output(LOCK_PIN, GPIO.LOW)
    print("LOCK: Hardware OFF")
    
    if on_complete_callback:
        on_complete_callback()

def trigger_lock(duration=5, on_complete=None):
    thread = threading.Thread(target=_unlock_logic, args=(duration, on_complete), daemon=True)
    thread.start()

def cleanup_gpio():
    if HAS_GPIO:
        GPIO.cleanup()
import time
import sys

def type_writer(text, speed=0.05):
    for x in text:
        print(x, end="", flush=False)
        time.sleep(speed)
    print()

import time
import random
import os

# Ensure the shared directory exists
os.makedirs('/data', exist_ok=True)
filepath = '/data/sensor_data.txt'

print("Sensor simulator started...", flush=True)

while True:
    reading = round(random.uniform(20.0, 35.0), 2)
    with open(filepath, 'a') as f:
        f.write(f"Sensor Reading: {reading} C\n")
    print(f"[Sensor] Logged reading: {reading} C", flush=True)
    time.sleep(2)
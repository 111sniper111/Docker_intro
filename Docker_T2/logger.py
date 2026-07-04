import time
import os

filepath = '/data/sensor_data.txt'
print("Logger started, waiting for data...", flush=True)

# Wait until the sensor container creates the file
while not os.path.exists(filepath):
    time.sleep(0.5)

with open(filepath, 'r') as f:
    # Move pointer to the end of the file
    f.seek(0, 2)
    while True:
        line = f.readline()
        if not line:
            time.sleep(0.5)  # Sleep briefly if no new data
            continue
        print(f"[Logger] Read line: {line.strip()}", flush=True)
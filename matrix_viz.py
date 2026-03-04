import serial
import numpy as np
import pyaudio
import time

# --- CONFIGURATION ---
PORT = 'COM3'        # <--- Double check your COM port!
SENSITIVITY = 9000   
DECAY = 0.5          
NOISE_GATE = 120     

# [Bass <-----------------------------> Treble]
eq_weights = [0.7, 0.8, 2.5, 2.5, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]


# 1. Setup Serial
try:
    arduino = serial.Serial(PORT, 115200, timeout=0)
    time.sleep(2) 
    print("Visualizer Connected!")
except:
    print("Error: Could not find Arduino. Check COM port.")
    exit()

# 2. Setup Audio
p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, rate=44100, input=True, frames_per_buffer=1024)

prev_output = np.zeros(12)

try:
    while True:
        try:
            raw_data = stream.read(1024, exception_on_overflow=False)
            data = np.frombuffer(raw_data, dtype=np.int16)
        except: continue
            
        # FFT Math
        fft_data = np.abs(np.fft.fft(data)[:512])
        
        # We split the frequency spectrum into 12 chunks
        bands = np.array_split(fft_data[:120], 12) 
        
        final_frame = []
        for i, b in enumerate(bands):
            avg_vol = np.mean(b) if len(b) > 0 else 0
            
            # Apply EQ weighting and Sensitivity
            val = (avg_vol * eq_weights[i])
            
            if val < NOISE_GATE:
                new_val = 0
            else:
                new_val = int(np.clip(val / SENSITIVITY, 0, 8))
            
            # Apply smoothing (Decay)
            if new_val < prev_output[i]:
                smoothed = prev_output[i] * DECAY
            else:
                smoothed = new_val
                
            final_frame.append(int(smoothed))
            prev_output[i] = smoothed
            
        # 3. Send Sync Packet
        arduino.write(bytearray([255])) # Header byte
        arduino.write(bytearray(final_frame)) # 12 data bytes
        
        time.sleep(0.01)

except KeyboardInterrupt:
    print("Stopping...")
finally:
    stream.stop_stream()
    stream.close()
    p.terminate()
    arduino.close()
    print("Stopped")

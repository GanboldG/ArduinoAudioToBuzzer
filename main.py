import numpy as np
import serial, time
from scipy.fft import rfft, rfftfreq
from pydub import AudioSegment

# The song file
AUDIO_FILE = "songs/night.mp3"

#----------Connectin to arduino----------
PORT = "COM3"
CHUNK_MS = 50  # chunk duration in milliseconds
MAX_FREQ = 5000
BAND = (100, MAX_FREQ) # Accepable frequency range
VOLUME_THRESHOLD = 100 # Min threshold to accept frequency
arduino = serial.Serial(PORT, 9600)
time.sleep(2)

# -------Load the audio--------
audio = AudioSegment.from_file(AUDIO_FILE)
audio = audio.set_channels(1)  # mono
audio = audio.set_frame_rate(44100)
samples = np.array(audio.get_array_of_samples())
sample_rate = audio.frame_rate
chunk_size = int(sample_rate * CHUNK_MS / 1000)


# -------Useful support methods--------
def dominant_freq_in_band(chunk, freq_range=BAND):
    if len(chunk) == 0:
        return 0

    yf = np.abs(rfft(chunk)) # To get frequency value
    xf = rfftfreq(len(chunk), 1 / sample_rate)  # Get real frequency from fft array

    # Only allow between given range (Or it will sound weird)
    range = (xf >= freq_range[0]) & (xf <= freq_range[1])

    if np.any(range):  # If freq is found in range
        idx = np.argmax(yf[range])  # Get index of the strongest freq
        freqs = xf[range]
        return int(freqs[idx])
    return 0


def rms_volume(chunk):
    if len(chunk) == 0:
        return 0  # Avoid dividing by zero or empty array

    # Convert to float to avoid integer overflow when squaring
    chunk = chunk.astype(np.float32)

    # Compute Root Mean Square: sqrt(mean(square(amplitude)))
    # RMS is a measure of loudness/volume
    return np.sqrt(np.mean(chunk ** 2))

# ----------Loops till audio ends----------
chunk_count = 0
start_time = time.time()  # Track when playback started
audio_pos = 0  # Position in the samples array

while audio_pos < len(samples):
    chunk = samples[audio_pos:audio_pos + chunk_size]  # Get next chunk
    audio_pos += chunk_size  # Move forward by chunk_size for next iteration

    # Check volume to prevent buzzer noise
    volume = rms_volume(chunk)
    if volume < VOLUME_THRESHOLD:
        freq_high = 0  # Ignore quiet chunks, don’t send tone
    else:
        freq_high = dominant_freq_in_band(chunk)
        freq_high = min(freq_high, MAX_FREQ);  # Cap frequency at 2000 Hz

    # Send to Arduino: freq_low,freq_high,duration
    command = f"{freq_high},{CHUNK_MS}\n"
    arduino.write(command.encode())  # Send command as bytes over serial

    # Maintain timing
    chunk_count += 1  # Increment chunk counter
    target_time = chunk_count * (CHUNK_MS / 1000)  # How long we should have played so far
    elapsed = time.time() - start_time  # How much real time has passed
    delay = target_time - elapsed  # How much to sleep to sync playback
    if delay > 0:
        time.sleep(delay)  # Sleep to maintain real-time playback

arduino.close() # Finished the song
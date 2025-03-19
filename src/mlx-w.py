import pyaudio
import numpy as np
import mlx_whisper
from silero_vad import VADIterator, load_silero_vad
import queue
import threading
from utils.connect_man import ConnectMan
import utils.confy as cf
from collections import deque
import time


# Audio configuration
CHUNK = 512  # Frames per buffer
FORMAT = pyaudio.paFloat32  # 32-bit float for Whisper compatibility
CHANNELS = 1  # Mono audio
RATE = 16000  # Whisper expects 16kHz

# Queue for audio data
audio_queue = queue.Queue()

# Flag to stop transcription
stop_event = threading.Event()

model = load_silero_vad()
# VAD configuration
vad_iterator = VADIterator(
    sampling_rate=RATE,
    threshold=0.2,
    speech_pad_ms=30,
    min_silence_duration_ms=100,
    model=model
)

connect_man = ConnectMan()

def audio_callback(in_data, frame_count, time_info, status):
    """Callback to process audio stream data."""
    audio_data = np.frombuffer(in_data, dtype=np.float32).copy()
    audio_queue.put(audio_data)
    return None, pyaudio.paContinue

def transcribe_audio():
    """Thread to process and transcribe audio chunks with VAD."""
    print("Starting transcription with VAD... Speak now!")

    speech_buffer = []
    # pre_buffer = deque(maxlen=8)
    pre_buffer = deque(maxlen=32)

    while not stop_event.is_set():
        try:
            audio_chunk = audio_queue.get(timeout=0.1)
            pre_buffer.append(audio_chunk)
            vad_result = vad_iterator(audio_chunk)

            if vad_result is not None:
                if 'start' in vad_result:
                    # print("Speech detected, starting buffer...")
                    speech_buffer = list(pre_buffer) + [audio_chunk]
                elif 'end' in vad_result and speech_buffer:
                    # print("Speech ended, processing...")
                    speech_buffer.append(audio_chunk)
                    speech_data = np.concatenate(speech_buffer)

                    start_time = time.time()
                    result = mlx_whisper.transcribe(
                        speech_data,
                        # path_or_hf_repo="mlx-community/whisper-tiny-mlx",
                        path_or_hf_repo="mlx-community/whisper-large-v3-turbo",
                        # language="en"
                    )
                    end_time = time.time()
                    transcription = result["text"].strip()

                    if transcription:
                        log = f'[MLX Whisper] [text]: {transcription} took {end_time-start_time:.4f}s'
                        print(log)
                        connect_man.publish(queue=cf.ASR_QUEUE, message=transcription)
                        connect_man.publish(queue=cf.LOG_QUEUE, message=log)

                    speech_buffer = []
                    pre_buffer.clear()
            elif speech_buffer:
                speech_buffer.append(audio_chunk)

        except queue.Empty:
            continue

    # Reset VAD state on exit
    vad_iterator.reset_states()


def main():
    p = pyaudio.PyAudio()

    stream = p.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        input=True,
        frames_per_buffer=CHUNK,
        stream_callback=audio_callback
    )

    stream.start_stream()

    transcription_thread = threading.Thread(target=transcribe_audio)
    transcription_thread.start()

    try:
        print("Press Ctrl+C to stop...")
        # while True:
        #     time.sleep(1)  # Keep main thread alive
    except KeyboardInterrupt:
        print("\nStopping...")
        stop_event.set()

    # Clean up
    transcription_thread.join()
    stream.stop_stream()
    stream.close()
    p.terminate()


if __name__ == "__main__":
    main()
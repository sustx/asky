from mlx_audio.tts.models.kokoro import KokoroPipeline
from mlx_audio.tts.utils import load_model
# import simpleaudio as sa
import queue
import threading
import time
from utils.connect_man import ConnectMan
import utils.confy as cf
import sounddevice as sa
import numpy as np


class Speaky:
    def __init__(self):
        self.verbose = True

        # queues for generation and playback
        self.generation_queue = queue.Queue()
        self.playback_queue = queue.Queue()

        # threads
        self.gen_thread = threading.Thread(target=self.__generation_worker, daemon=True)
        self.play_thread = threading.Thread(target=self.__playback_worker, daemon=True)
        self.gen_thread.start()
        self.play_thread.start()

        # TTS Model
        self.model_id = 'prince-canuma/Kokoro-82M'
        self.model = load_model(self.model_id)
        self.pipeline = KokoroPipeline(lang_code='a', model=self.model, repo_id=self.model_id)

        self.connect_man = ConnectMan()
        self.connect_man.consume(queue=cf.TTS_QUEUE, callback=self.__handle_requests)

    # def __generation_worker(self):
    #     """Generate speech from queued text messages."""
    #     while True:
    #         message = self.generation_queue.get()  # Blocking call
    #         for _, _, audio in self.pipeline(message, voice='af_heart', speed=1, split_pattern=r'\n+'):
    #             self.playback_queue.put(audio)  # Queue audio for playback
    #         self.generation_queue.task_done()  # Mark message as processed
    #         print(f'[{self.__class__.__name__}] [AUDIO GEN]: {message}')
    #
    # def __playback_worker(self):
    #     """Play audio from the playback queue sequentially."""
    #     while True:
    #         audio = self.playback_queue.get()
    #         play_obj = sa.play_buffer(audio[0], num_channels=1, bytes_per_sample=4, sample_rate=24000)
    #         play_obj.wait_done()
    #         self.playback_queue.task_done()
    #         print(f'[{self.__class__.__name__}] [AUDIO PLAYED]')

    def __generation_worker(self):
        while True:
            message = self.generation_queue.get()
            for _, _, audio in self.pipeline(message, voice='af_heart', speed=1, split_pattern=r'\n+'):
                self.playback_queue.put(audio)
            self.generation_queue.task_done()

    def __playback_worker(self):
        with sa.OutputStream(samplerate=24000, channels=1, blocksize=64, latency='low') as stream:
            while True:
                audio = self.playback_queue.get()
                audio_data = np.frombuffer(audio[0], dtype=np.float32)
                stream.write(audio_data)
                self.playback_queue.task_done()

    def __handle_requests(self, ch, method, properties, body):
        message = body.decode('utf-8')
        self.generation_queue.put(message)
        log = f'[{self.__class__.__name__}] speaky_request {message}'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)
        # self.__speaky(message=message)


    def __speaky(self, message):
        for _, _, audio in self.pipeline(message, voice='af_heart', speed=1, split_pattern=r'\n+'):
            log = f'[{self.__class__.__name__}]: speaking...'
            self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
            if self.verbose:
                print(log)

            play_obj = sa.play_buffer(audio[0], num_channels=1, bytes_per_sample=4, sample_rate=24000)
            play_obj.wait_done() 


if __name__ == "__main__":
    Speaky()
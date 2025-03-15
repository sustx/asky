from mlx_audio.tts.models.kokoro import KokoroPipeline
from mlx_audio.tts.utils import load_model
import queue
import threading
from utils.connect_man import ConnectMan
import utils.confy as cf
import sounddevice as sa
import numpy as np


class Speaky:
    def __init__(self):
        self.verbose = True

        # queues and threads for generation and playback
        self.generation_queue = queue.Queue()
        self.playback_queue = queue.Queue()
        self.gen_thread = threading.Thread(target=self.__generation_worker, daemon=True)
        self.play_thread = threading.Thread(target=self.__playback_worker, daemon=True)
        self.gen_thread.start()
        self.play_thread.start()

        # TTS Model
        self.model_id = 'prince-canuma/Kokoro-82M'
        self.model = load_model(self.model_id)
        self.pipeline = KokoroPipeline(lang_code='a', model=self.model, repo_id=self.model_id)

        # Consume Requests
        self.connect_man = ConnectMan()
        self.connect_man.consume(queue=cf.TTS_QUEUE, callback=self.__handle_requests)

    def __handle_requests(self, ch, method, properties, body):
        message = body.decode('utf-8')
        if message != '.':
            self.generation_queue.put(message)
            log = f'[{self.__class__.__name__}] speaky_request {message}'
            self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
            if self.verbose:
                print(log)

    def __generation_worker(self):
        while True:
            message = self.generation_queue.get()
            for _, _, audio in self.pipeline(message, voice='af_heart', speed=1, split_pattern=r'\n+'):
                self.playback_queue.put(audio)
            self.generation_queue.task_done()

    def __playback_worker(self):
        with sa.OutputStream(samplerate=24000, channels=1, blocksize=1024, latency='low') as stream:
            while True:
                audio = self.playback_queue.get()
                audio_data = np.frombuffer(audio[0], dtype=np.float32)
                stream.write(audio_data)
                self.playback_queue.task_done()


if __name__ == "__main__":
    Speaky()
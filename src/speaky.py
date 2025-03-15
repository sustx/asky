from mlx_audio.tts.models.kokoro import KokoroPipeline
from mlx_audio.tts.utils import load_model
import simpleaudio as sa
import queue
import threading
import time
from utils.connect_man import ConnectMan
import utils.confy as cf


class Speaky:
    def __init__(self):
        self.verbose = True

        # TTS Model
        self.model_id = 'prince-canuma/Kokoro-82M'
        self.model = load_model(self.model_id)
        self.pipeline = KokoroPipeline(lang_code='a', model=self.model, repo_id=self.model_id)

        self.connect_man = ConnectMan()
        self.connect_man.consume(queue=cf.TTS_QUEUE, callback=self.__handle_requests)

    def __handle_requests(self, ch, method, properties, body):
        message = body.decode('utf-8')
        log = f'[{self.__class__.__name__}] speaky_request'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)
        self.__speaky(message=message)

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
import pika
from mlx_audio.tts.models.kokoro import KokoroPipeline
from mlx_audio.tts.utils import load_model
import simpleaudio as sa

class Speaky:
    def __init__(self):
        # Connection
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', heartbeat=0))
        self.channel = self.connection.channel()
        self.queue = 'tts'
        self.channel.queue_declare(queue=self.queue)

        # TTS Model
        self.model_id = 'prince-canuma/Kokoro-82M'
        self.model = load_model(self.model_id)

        # Create a pipeline with American English
        self.pipeline = KokoroPipeline(lang_code='a', model=self.model, repo_id=self.model_id)

        # Consume
        self.channel.basic_consume(queue=self.queue, on_message_callback=self.__handle_requests, auto_ack=True)
        self.channel.start_consuming()

    def __handle_requests(self, ch, method, properties, body):
        message = body.decode('utf-8')
        print(f'[{self.__class__.__name__}] speaky_this: {message}')
        self.__speaky(message=message)

    def __speaky(self, message):
        for _, _, audio in self.pipeline(message, voice='af_heart', speed=1, split_pattern=r'\n+'):
            print(f'[{self.__class__.__name__}]: speaking...')
            play_obj = sa.play_buffer(audio[0], num_channels=1, bytes_per_sample=4, sample_rate=24000)
            play_obj.wait_done() 




if __name__ == "__main__":
    Speaky()
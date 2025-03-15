import pika
from mlx_audio.tts.models.kokoro import KokoroPipeline
from mlx_audio.tts.utils import load_model
import simpleaudio as sa
import queue
import threading
import time


class Speaky:
    def __init__(self):
        self.verbose = True
        # Connection
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', heartbeat=0))
        self.channel = self.connection.channel()
        self.queue = 'tts'
        self.channel.queue_declare(queue=self.queue)

        # TTS Model
        self.model_id = 'prince-canuma/Kokoro-82M'
        self.model = load_model(self.model_id)
        self.generate_audio_queue = queue.Queue()

        # Threading Stuff to split audio generation from talking
        # Queue to hold audio buffers
        # self.audio_queue = queue.Queue()
        # # Event to signal shutdown
        # self.shutdown_event = threading.Event()
        # # Start the playback thread
        # self.playback_thread = threading.Thread(target=self._play_from_queue, daemon=True)
        # self.playback_thread.start()

        # Logging
        self.log_channel = self.connection.channel()
        self.log_queue = 'loggy'
        self.log_channel.queue_declare(queue=self.log_queue)

        # Create a pipeline with American English
        self.pipeline = KokoroPipeline(lang_code='a', model=self.model, repo_id=self.model_id)

        # Consume
        self.channel.basic_consume(queue=self.queue, on_message_callback=self.__handle_requests, auto_ack=True)
        self.channel.start_consuming()

    def __handle_requests(self, ch, method, properties, body):
        message = body.decode('utf-8')
        log = f'[{self.__class__.__name__}] speaky_this: {message}'
        self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        if self.verbose:
            print(log)
        self.speaky(message=message)

    def speaky(self, message):
        log = f'[{self.__class__.__name__}]: speaking...'
        if self.verbose:
            print(log)
        # time.sleep(1.0)
        self.__speaky(message=message)

    def __speaky(self, message):
        for _, _, audio in self.pipeline(message, voice='af_heart', speed=1, split_pattern=r'\n+'):
            log = f'[{self.__class__.__name__}]: speaking...'
            if self.verbose:
                print(log)
            self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
            play_obj = sa.play_buffer(audio[0], num_channels=1, bytes_per_sample=4, sample_rate=24000)
            play_obj.wait_done() 

    # def __speaky(self, message):
    #     """Generate audio in a separate thread and add to queue."""
    #     # Start a new thread for audio generation
    #     generation_thread = threading.Thread(
    #         target=self._generate_audio,
    #         args=(message,),
    #         daemon=True
    #     )
    #     generation_thread.start()

    # def _generate_audio(self, message):
    #     """Generate audio and add it to the queue."""
    #     try:
    #         for _, _, audio in self.pipeline(message, voice='af_heart', speed=1, split_pattern=r'\n+'):
    #             if self.shutdown_event.is_set():
    #                 break
    #             self.audio_queue.put(audio[0])
    #     except Exception as e:
    #         print(f"Error generating audio: {e}")

    # def _play_from_queue(self):
    #     """Continuously play audio from the queue."""
    #     while not self.shutdown_event.is_set():
    #         try:
    #             print('on playback loop')
    #             # Get audio from queue with a timeout to check shutdown
    #             audio_buffer = self.audio_queue.get(timeout=1.0)
    #             play_obj = sa.play_buffer(
    #                 audio_buffer,
    #                 num_channels=1,
    #                 bytes_per_sample=4,
    #                 sample_rate=24000
    #             )
    #             play_obj.wait_done()
    #             self.audio_queue.task_done()
    #         except queue.Empty:
    #             continue  # Queue is empty, keep looping until shutdown
    #         except Exception as e:
    #             print(f"Error playing audio: {e}")


if __name__ == "__main__":
    Speaky()
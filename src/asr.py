from RealtimeSTT import AudioToTextRecorder
import pika
import gc
import sys


class ListenHere:
    def __init__(self):
        self.verbose = True
        # Connection
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', heartbeat=0))
        self.channel = self.connection.channel()
        self.queue = 'asr'
        self.channel.queue_declare(queue=self.queue)

        # Logging
        self.log_channel = self.connection.channel()
        self.log_queue = 'loggy'
        self.log_channel.queue_declare(queue=self.log_queue)

        # ASR
        self.recorder = AudioToTextRecorder(model="tiny.en", language="en")

    def start(self):
        while True:
            self.recorder.text(self.__process_text)

    def __process_text(self, text):
        log = f'[{self.__class__.__name__}] publish: {text}'
        self.channel.basic_publish(exchange='', routing_key=self.queue, body=text)
        self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        if self.verbose:
            print(log)

    def cleanup(self):
        try:
            # if self.recorder is not None:
            #     if self.recorder.is_running:
            #         print('is running')
            #         self.recorder.stop()
            #     self.recorder.shutdown()
            
            self.recorder = None
            gc.collect()

        except Exception as e:
            print(f"Error during cleanup: {e}")


def main():
    asr = ListenHere()
    try:
        asr.start()
    except KeyboardInterrupt:
        asr.cleanup()
        sys.exit(0)
    finally:
        asr.cleanup()

if __name__ == "__main__":
    main()
from RealtimeSTT import AudioToTextRecorder
import pika


class ListenHere:
    def __init__(self):
        # Connection
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', heartbeat=0))
        self.channel = self.connection.channel()
        self.queue = 'asr'
        self.channel.queue_declare(queue=self.queue)

        # ASR
        self.recorder = AudioToTextRecorder()
        while True:
            self.recorder.text(self.__process_text)

    def __process_text(self, text):
        self.channel.basic_publish(exchange='', routing_key=self.queue, body=text)
        print(f'[{self.__class__.__name__}] publish: {text}')

if __name__ == "__main__":
    ListenHere()
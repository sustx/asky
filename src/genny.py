import pika
from ollama import chat

class Genny:
    def __init__(self):
        # Connection
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', heartbeat=0))
        # ASR Input Channel
        self.channel = self.connection.channel()
        self.queue = 'asr'
        self.channel.queue_declare(queue=self.queue)
        # TTS Output Channel
        self.send_channel = self.connection.channel()
        self.send_queue = 'tts'
        self.send_channel.queue_declare(queue=self.send_queue)

        # Consume
        self.channel.basic_consume(queue=self.queue, on_message_callback=self.__handle_requests, auto_ack=True)
        self.channel.start_consuming()

    def __handle_requests(self, ch, method, properties, body):
        input_message = body.decode('utf-8')
        print(f'[{self.__class__.__name__}] msg: {input_message}')
        self.__request_answer(question=input_message)

    def __request_answer(self, question):
        response = chat(
            model='llama3.2', 
            messages=[{'role': 'user', 'content': question}],
            # stream=True
        )
        # Stream logic for the future to generate in smaller chunks
        # for chunk in response:
        #     genny_out = chunk['message']['content']
        #     self.channel.basic_publish(exchange='', routing_key=self.send_queue, body=genny_out)
        #     print(f'[{self.__class__.__name__}] response: {genny_out} | len: {len(genny_out)}', end='', flush=True)
        genny_out = response['message']['content']
        self.channel.basic_publish(exchange='', routing_key=self.send_queue, body=genny_out)
        print(f'[{self.__class__.__name__}] response: {genny_out}')

if __name__ == "__main__":
    Genny()
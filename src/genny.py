import pika
from ollama import chat
import re


class Genny:
    def __init__(self):
        self.verbose = True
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
        # Logging
        self.log_channel = self.connection.channel()
        self.log_queue = 'loggy'
        self.log_channel.queue_declare(queue=self.log_queue)


        self.messages = [{'role': 'user', 'content': "my name is Will we have met no need to greet me again"}]

        # Consume
        self.channel.basic_consume(queue=self.queue, on_message_callback=self.__handle_requests, auto_ack=True)
        self.channel.start_consuming()

    def __handle_requests(self, ch, method, properties, body):
        input_message = body.decode('utf-8')
        log = f'[{self.__class__.__name__}] input: {input_message}'
        self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        if self.verbose:
            print(log)
        self.__request_answer(question=input_message)

    def __request_answer(self, question):
        # response = chat(
        #     model='llama3.2:1b', 
        #     messages=[{'role': 'user', 'content': question}],
        #     stream=True,
        #     # options={
        #     #     "num_predict": 35  # Limits output to 50 tokens
        #     # }
        # )
        # Stream logic for the future to generate in smaller chunks
        # buffer = []
        # for index, chunk in enumerate(response):
        #     genny_out = chunk['message']['content']
        #     # print(f'index: {index}')
        #     buffer.append(genny_out)
        #     # print(f'len: {len(buffer)}')

        #     if len(buffer) > 12:
        #         send = ' '.join(buffer)
        #         buffer.clear()
        #         self.channel.basic_publish(exchange='', routing_key=self.send_queue, body=send)
        #         log = f'[{self.__class__.__name__}] response: {send}'
        #         self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        #         if self.verbose:
        #             print(log, end='', flush=True)

        # if buffer:
        #     send = ' '.join(buffer)
        #     self.channel.basic_publish(exchange='', routing_key=self.send_queue, body=send)
        #     log = f'[{self.__class__.__name__}] response: {send}'
        #     self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        #     if self.verbose:
        #         print(log, end='', flush=True)
        #     buffer = buffer.clear()

        self.messages.append({'role': 'user', 'content': question})
        response = chat(
            model='llama3.2:1b', 
            messages=self.messages,
            # options={
            #     "num_predict": 50  # Limits output to 50 tokens
            # }
        )

        # No Stream...
        genny_out = self.__clean_output(response["message"]["content"])
        self.messages.append({'role': 'assistant', 'content': genny_out})
        self.channel.basic_publish(exchange='', routing_key=self.send_queue, body=genny_out)
        log = f'[{self.__class__.__name__}] response: {genny_out}'
        self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        if self.verbose:
            print(log)
    
    def __clean_output(self, message):
        sentences = re.split(r'(?<=[.!?])\s+', message.strip())
        if len(sentences) > 1:
            return ' '.join(sentences[:-1]).strip()
        return message.strip()


if __name__ == "__main__":
    Genny()
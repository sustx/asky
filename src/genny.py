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


        self.messages = [{'role': 'user', 'content': "my name is Will"}, {'role': 'assistant', 'content': "Your name is Asky, whenever asked you respond I'm Asky"}]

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
        # self.messages.append({'role': 'user', 'content': question})
        # response = chat(
        #     model='llama3.2:1b', 
        #     messages=self.messages,
        #     stream=True,
        # )
        # # Stream logic for the future to generate in smaller chunks
        # buffer = []
        # whole_buffer = []
        # for index, chunk in enumerate(response):
        #     genny_out = chunk['message']['content'].replace(' ', '')
        #     buffer.append(genny_out)
        #     whole_buffer.append(genny_out.replace(' ', ''))
        #     print(f'out: |{genny_out}|')


        #     # self.channel.basic_publish(exchange='', routing_key=self.send_queue, body=genny_out)
        #     # log = f'[{self.__class__.__name__}] response: {genny_out}'
        #     # self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        #     # if self.verbose:
        #     #     print(log, end='', flush=True)

        #     if len(buffer) > 12:
        #         print(f'before__send: {buffer}')
        #         send = ' '.join(buffer)
        #         buffer.clear()
        #         self.channel.basic_publish(exchange='', routing_key=self.send_queue, body=send)
        #         log = f'[{self.__class__.__name__}] response: {send}'
        #         self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        #         if self.verbose:
        #             print(log, end='', flush=True)

        # if buffer:
        #     send = ' '.join(buffer)
        #     print(f'before__send: {buffer}')
        #     buffer.clear()
        #     log = f'[{self.__class__.__name__}] response: {send}'
        #     self.log_channel.basic_publish(exchange='', routing_key=self.log_queue, body=log)
        #     if self.verbose:
        #         print(log, end='', flush=True)
        
        # if whole_buffer:
        #     send = ' '.join(whole_buffer)
        #     print(f'jenny_context: {send}')
        #     self.messages.append({'role': 'assistant', 'content': genny_out})
        #     whole_buffer.clear()
        
        # print(self.messages)


        # Full wait response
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
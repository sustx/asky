import pika
from ollama import chat
import re
from utils.connect_man import ConnectMan
import utils.confy as cf
import tiktoken


class Genny:
    def __init__(self):
        self.verbose = True
        self.tokenizer = tiktoken.get_encoding("cl100k_base")
        # Some context for Genny
        self.messages = [
            {'role': 'user', 'content': "my name is Will"},
            {'role': 'assistant', 'content': "Your name is Asky"}
        ]
        self.connect_man = ConnectMan()
        self.connect_man.consume(queue=cf.ASR_QUEUE, callback=self.__handle_requests)

    def __handle_requests(self, ch, method, properties, body):
        input_message = body.decode('utf-8')
        self.__request_answer(question=input_message)
        log = f'[{self.__class__.__name__}] input: {input_message}'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)

    def __send_to_speak(self, message):
        self.connect_man.publish(queue=cf.TTS_QUEUE, message=message)
        log = f'[{self.__class__.__name__}] response: {message}'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)

    def __request_answer(self, question):
        # Stream logic for the future to generate in smaller chunks
        # self.messages.append({'role': 'user', 'content': question})
        # response = chat(
        #     model='llama3.2:1b',
        #     messages=self.messages,
        #     stream=True,
        # )
        # buffer = ""
        # context_buffer = ""
        # token_threshold = 25
        # for index, chunk in enumerate(response):
        #     genny_out = chunk['message']['content']
        #     buffer += genny_out
        #     context_buffer += genny_out
        #
        #     tokens = self.tokenizer.encode(buffer)
        #     token_count = len(tokens)
        #
        #     if token_count >= token_threshold:
        #         self.__send_to_speak(buffer)
        #         buffer = ""
        #         token_count = 0
        #
        # if buffer:
        #     self.__send_to_speak(buffer)
        # if context_buffer:
        #     self.messages.append({'role': 'assistant', 'content': context_buffer})
        # ==========================

        # Full wait response
        self.messages.append({'role': 'user', 'content': question})
        response = chat(
            model='llama3.2:1b',
            messages=self.messages,
            # options={
            #     "num_predict": 50  # Limits output to 50 tokens
            # }
        )

        genny_out = response["message"]["content"]
        self.messages.append({'role': 'assistant', 'content': genny_out})
        self.connect_man.publish(queue=cf.TTS_QUEUE, message=genny_out)
        log = f'[{self.__class__.__name__}] response: {genny_out}'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)


if __name__ == "__main__":
    Genny()
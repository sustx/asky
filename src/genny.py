import pika
from ollama import chat
import re
from utils.connect_man import ConnectMan
import utils.confy as cf
import tiktoken
import json


class Genny:
    def __init__(self):
        self.verbose = True
        self.request_id = 0
        self.tokenizer = tiktoken.get_encoding("cl100k_base")
        # Some context for Genny
        try:
            loady = self.__load_context()
            self.messages = loady
        except FileNotFoundError:
            print('file not found')
            self.messages = [
                {'role': 'user', 'content': "my name is Will"},
                {'role': 'assistant', 'content': "Your name is Asky"},
                {'role': 'user', 'content': "keep your responses brief, thank you"},
                {'role': 'assistant', 'content': "I will do my best to keep my answers brief while retaining main ideas"},
                {'role': 'user', 'content': "two sentences max for the response. Thank you"},
                {'role': 'assistant', 'content': "Absolutely! I will do my best to assist with that!"},
            ]
            self.__save_context(self.messages)

        self.connect_man = ConnectMan()
        self.connect_man.consume(queue=cf.ASR_QUEUE, callback=self.__handle_requests)

    def __save_context(self, context):
        with open('messages.json', 'w') as f:
            json.dump(self.messages, f, indent=4)

    def __load_context(self):
        with open('messages.json', 'r') as f:
            loaded_messages = json.load(f)
        return loaded_messages


    def __handle_requests(self, ch, method, properties, body):
        input_message = body.decode('utf-8')
        log = f'[{self.__class__.__name__}] input: {input_message}'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)
        self.__request_answer(question=input_message)
        self.request_id += 1


    def __send_to_speak(self, message):
        output_message = json.dumps({"message": message, "id": self.request_id}).encode('utf-8')
        self.connect_man.publish(queue=cf.TTS_QUEUE, message=output_message)
        log = f'[{self.__class__.__name__}] response: {message}'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)

    def __request_answer(self, question):
        # Stream logic for the future to generate in smaller chunks
        self.messages.append({'role': 'user', 'content': question})
        response = chat(
            model='llama3.2',
            messages=self.messages,
            stream=True,
        )
        buffer = ""
        context_buffer = ""
        token_threshold = 50
        for index, chunk in enumerate(response):
            genny_out = chunk['message']['content']
            buffer += genny_out
            context_buffer += genny_out
        
            tokens = self.tokenizer.encode(buffer)
            token_count = len(tokens)
        
            if token_count >= token_threshold:
                self.__send_to_speak(buffer)
                buffer = ""
                token_count = 0
        
        if buffer:
            self.__send_to_speak(buffer)
        if context_buffer:
            self.messages.append({'role': 'assistant', 'content': context_buffer})
        self.__save_context(self.messages)
        # ==========================

        # Full wait response
        # self.messages.append({'role': 'user', 'content': question})
        # response = chat(
        #     model='llama3.2',
        #     messages=self.messages,
        #     # options={
        #     #     "num_predict": 50  # Limits output to 50 tokens
        #     # }
        # )

        # genny_out = response["message"]["content"]
        # self.messages.append({'role': 'assistant', 'content': genny_out})
        # self.connect_man.publish(queue=cf.TTS_QUEUE, message=genny_out)
        # log = f'[{self.__class__.__name__}] response: {genny_out}'
        # self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        # if self.verbose:
        #     print(log)


if __name__ == "__main__":
    Genny()
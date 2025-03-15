import pika
from ollama import chat
import re
from utils.connect_man import ConnectMan
import utils.confy as cf
import tiktoken


class Genny:
    def __init__(self):
        self.verbose = True

        # tokenizer
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

        # Some context for Genny
        self.messages = [
            {'role': 'user', 'content': "my name is Will"},
            {'role': 'assistant', 'content': "Your name is Asky, whenever asked you respond I'm Asky"}
        ]

        self.connect_man = ConnectMan()
        self.connect_man.consume(queue=cf.ASR_QUEUE, callback=self.__handle_requests)

    def __handle_requests(self, ch, method, properties, body):
        input_message = body.decode('utf-8')
        log = f'[{self.__class__.__name__}] input: {input_message}'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)
        self.__request_answer(question=input_message)

    def __send_to_speak(self, message):
        self.connect_man.publish(queue=cf.TTS_QUEUE, message=message)
        log = f'[{self.__class__.__name__}] response: {message}'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)

    def __request_answer(self, question):
        # Stream logic for the future to generate in smaller chunks
        self.messages.append({'role': 'user', 'content': question})
        response = chat(
            model='llama3.2:1b',
            messages=self.messages,
            stream=True,
        )
        buffer = ""
        context_buffer = ""
        token_count = 0
        token_threshold = 15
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
            print(f'new_context: {context_buffer}')
            print('\n===============================')
            print(f'whole_context: {self.messages}')
            print('\n===============================')

        # Full wait response
        # self.messages.append({'role': 'user', 'content': question})
        # response = chat(
        #     model='llama3.2:1b',
        #     messages=self.messages,
        #     # options={
        #     #     "num_predict": 50  # Limits output to 50 tokens
        #     # }
        # )
        #
        # genny_out = self.__clean_output(response["message"]["content"])
        # self.messages.append({'role': 'assistant', 'content': genny_out})
        # self.connect_man.publish(queue=cf.TTS_QUEUE, message=genny_out)
        # log = f'[{self.__class__.__name__}] response: {genny_out}'
        # self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        # if self.verbose:
        #     print(log)
    
    def __clean_output(self, message):
        sentences = re.split(r'(?<=[.!?])\s+', message.strip())
        if len(sentences) > 1:
            return ' '.join(sentences[:-1]).strip()
        return message.strip()


if __name__ == "__main__":
    Genny()
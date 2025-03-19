from utils.connect_man import ConnectMan
import utils.confy as cf
from mlx_lm import load, generate
import json
import time


class MGenny:
    def __init__(self):
        self.verbose = True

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
                # {'role': 'user', 'content': "two sentences max for the response. Thank you"},
                # {'role': 'assistant', 'content': "Absolutely! I will do my best to assist with that!"},
            ]
            self.__save_context(self.messages)

        # self.model, self.tokenizer = load("mlx-community/Llama-3.2-3B-Instruct-4bit")
        self.model, self.tokenizer = load("mlx-community/Llama-3.2-1B-Instruct-4bit")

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

    def __send_to_speak(self, message, time):
        output_message = json.dumps({"message": message, "id": 0}).encode('utf-8')
        self.connect_man.publish(queue=cf.TTS_QUEUE, message=output_message)
        log = f'[{self.__class__.__name__}] response: {message} generation took {time}s'
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        # if self.verbose:
        #     print(log)

    def __request_answer(self, question):
        self.messages.append({"role": "user", "content": question})

        prompt = self.tokenizer.apply_chat_template(
            self.messages, add_generation_prompt=True
        )
        start_time = time.time()
        genny_out = generate(self.model, self.tokenizer, prompt=prompt, verbose=False)
        end_time = time.time()
        took = f"{end_time - start_time:.4f}"
        self.__send_to_speak(genny_out, took)
        self.messages.append({'role': 'assistant', 'content': genny_out})
        self.__save_context(self.messages)


if __name__ == "__main__":
    MGenny()
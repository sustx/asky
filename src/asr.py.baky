from RealtimeSTT import AudioToTextRecorder
from utils.connect_man import ConnectMan
import utils.confy as cf


class ListenHere:
    def __init__(self):
        self.verbose = True
        self.connect_man = None
        self.recorder = None
        self.__start()

    def __start(self):
        self.connect_man = ConnectMan()
        self.recorder = AudioToTextRecorder(model="base", language="en")
        while True:
            self.recorder.text(self.__process_text)

    def __process_text(self, text):
        log = f'[{self.__class__.__name__}] publish: {text}'
        self.connect_man.publish(queue=cf.ASR_QUEUE, message=text)
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)

if __name__ == "__main__":
    ListenHere()
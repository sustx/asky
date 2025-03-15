from RealtimeSTT import AudioToTextRecorder
import gc
import sys
from utils.connect_man import ConnectMan
import utils.confy as cf


class ListenHere:
    def __init__(self):
        self.verbose = True
        self.connect_man = None
        self.recorder = None

    def start(self):
        self.connect_man = ConnectMan()
        self.recorder = AudioToTextRecorder(model="tiny.en", language="en")
        while True:
            self.recorder.text(self.__process_text)

    def __process_text(self, text):
        log = f'[{self.__class__.__name__}] publish: {text}'
        self.connect_man.publish(queue=cf.ASR_QUEUE, message=text)
        self.connect_man.publish(queue=cf.LOG_QUEUE, message=log)
        if self.verbose:
            print(log)

    def cleanup(self):
        try:
            self.recorder = None
            self.connect_man.close()
            self.connect_man = None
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
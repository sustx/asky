import logging
from utils.connect_man import ConnectMan
import utils.confy as cf


class Loggy:
    def __init__(self, log_file="requests.log"):
        self.verbose = True

        self.connect_man = ConnectMan()

        # For logger
        self.log_file = log_file
        logging.basicConfig(
            filename=log_file,
            level=logging.INFO,
            format='%(asctime)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            force=True
        )
        self.logger = logging.getLogger("RequestHandler")

        self.connect_man.consume(queue=cf.LOG_QUEUE, callback=self.__handle_requests)

    def __handle_requests(self, ch, method, properties, body):
        message = body.decode('utf-8')
        if self.verbose:
            print(f'[{self.__class__.__name__}] {message}')

        # file log
        self.logger.info(message)
        
        for handler in self.logger.handlers:
            handler.flush()


if __name__ == "__main__":
    Loggy()
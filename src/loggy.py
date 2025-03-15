import pika
import logging


class Loggy:
    def __init__(self, log_file="requests.log"):
        # Connection
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', heartbeat=0))
        self.channel = self.connection.channel()
        self.queue = 'loggy'
        self.channel.queue_declare(queue=self.queue)

        # log file
        self.log_file = log_file
        # Ensure the logger persists messages even on crash
        logging.basicConfig(
            filename=log_file,
            level=logging.INFO,
            format='%(asctime)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            # Force writing to file immediately (no buffering)
            force=True
        )
        self.logger = logging.getLogger("RequestHandler")

        # Consume
        self.channel.basic_consume(queue=self.queue, on_message_callback=self.__handle_requests, auto_ack=True)
        self.channel.start_consuming()

    def __handle_requests(self, ch, method, properties, body):
        message = body.decode('utf-8')
        print(f'[{self.__class__.__name__}] {message}')
        self.logger.info(message)
        
        for handler in self.logger.handlers:
            handler.flush()


if __name__ == "__main__":
    Loggy()
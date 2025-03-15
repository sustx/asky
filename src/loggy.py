import pika


class Loggy:
    def __init__(self):
        # Connection
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', heartbeat=0))
        self.channel = self.connection.channel()
        self.queue = 'loggy'
        self.channel.queue_declare(queue=self.queue)

        # Consume
        self.channel.basic_consume(queue=self.queue, on_message_callback=self.__handle_requests, auto_ack=True)
        self.channel.start_consuming()

    def __handle_requests(self, ch, method, properties, body):
        message = body.decode('utf-8')
        print(f'[{self.__class__.__name__}] {message}')


if __name__ == "__main__":
    Loggy()
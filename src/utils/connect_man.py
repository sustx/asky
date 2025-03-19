import pika

class ConnectMan:
    def __init__(self):
        self.purge_first = True
        self.connection = None
        self.channel = None
        self.__connect()

    def __connect(self):
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', heartbeat=0)) 
        self.channel = self.connection.channel()

    def close(self):
        if self.connection and not self.connection.is_closed:
            self.connection.close()

    def consume(self, queue, callback):
        if not self.channel:
            raise Exception("Connection is not established.")
        if self.purge_first:
            self.purge_first = False
            self.channel.queue_purge(queue=queue)

        self.channel.queue_declare(queue=queue)
        self.channel.basic_consume(queue=queue, on_message_callback=callback, auto_ack=True)
        self.channel.start_consuming()

    def publish(self, queue, message):
        if not self.channel:
            raise Exception("Connection is not established.")
        self.channel.queue_declare(queue=queue)
        self.channel.basic_publish(
            exchange='',
            routing_key=queue,
            body=message,
        )

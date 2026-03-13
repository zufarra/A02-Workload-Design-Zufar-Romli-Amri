import time

import pika


QUEUE_NAME = "user.events"


def handle_message(ch, method, properties, body) -> None:
    message = body.decode("utf-8")
    print(f"[x] Received: {message}")

    # Simulasi proses bisnis.
    time.sleep(1)

    print("[v] Processed")
    ch.basic_ack(delivery_tag=method.delivery_tag)


def main() -> None:
    connection = pika.BlockingConnection(pika.ConnectionParameters(host="localhost"))
    channel = connection.channel()

    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=handle_message)

    print("Consumer aktif. Menunggu event... Tekan Ctrl+C untuk berhenti.")
    channel.start_consuming()


if __name__ == "__main__":
    main()

import pika


QUEUE_NAME = "user.events"


def main() -> None:
    connection = pika.BlockingConnection(pika.ConnectionParameters(host="localhost"))
    channel = connection.channel()

    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    print("Producer aktif. Ketik pesan lalu Enter. Ketik 'exit' untuk berhenti.")

    while True:
        text = input("> ").strip()
        if not text:
            continue
        if text.lower() == "exit":
            break

        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=text.encode("utf-8"),
            properties=pika.BasicProperties(delivery_mode=2),
        )
        print(f"[x] Sent: {text}")

    connection.close()
    print("Producer berhenti.")


if __name__ == "__main__":
    main()

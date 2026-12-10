import pika
import json
import time


# Conexão com o RabbitMQ
conexao = pika.BlockingConnection(
    pika.ConnectionParameters(
        host="localhost",
        port=5672,
        credentials=pika.PlainCredentials(
            "admin",
            "admin123"
        )
    )
)

canal = conexao.channel()
canal.queue_declare(queue="pedidos", durable=True) # Garantir que a fila exista

canal.basic_qos(prefetch_count=1) # Receber apenas uma mensagem por vez

def processar_pedido(ch, metodo, propriedades, corpo): # Função responsável pelo processamento

    pedido = json.loads(corpo)

    print("\n[CONSUMIDOR 1] Pedido recebido!")
    print(f"ID: {pedido['id']}")
    print(f"Cliente: {pedido['cliente']}")
    print(f"Produto: {pedido['produto']}")

    print("Processando pedido...")

    time.sleep(5)

    print(f"Pedido {pedido['id']} processado com sucesso!")

    ch.basic_ack(delivery_tag=metodo.delivery_tag)  # Confirmar que a mensagem foi processada


# Registrar o consumidor
canal.basic_consume(queue="pedidos", on_message_callback=processar_pedido, auto_ack=False)
print("CONSUMIDOR 1 aguardando pedidos...")
try:
    canal.start_consuming()

except KeyboardInterrupt:
    print("\nConsumidor 1 interrompido!")

finally:
    if conexao.is_open:
        conexao.close()
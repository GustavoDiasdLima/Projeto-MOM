import pika
import json
import time


# Configuração da conexão com o RabbitMQ
conexao = pika.BlockingConnection(
    pika.ConnectionParameters(host="localhost",port=5672,credentials=pika.PlainCredentials("admin", "admin123")
    )
)

canal = conexao.channel()
canal.queue_declare(queue="pedidos", durable=True) # Criação da fila de pedidos
pedidos = [ # Pedidos que serão enviados
    {
        "id": 1,
        "cliente": "João",
        "produto": "Notebook",
        "quantidade": 1,
        "valor": 3500.00
    },
    {
        "id": 2,
        "cliente": "Maria",
        "produto": "Mouse",
        "quantidade": 2,
        "valor": 150.00
    },
    {
        "id": 3,
        "cliente": "Pedro",
        "produto": "Teclado",
        "quantidade": 1,
        "valor": 250.00
    },
    {
        "id": 4,
        "cliente": "Ana",
        "produto": "Monitor",
        "quantidade": 1,
        "valor": 1200.00
    },
    {
        "id": 5,
        "cliente": "Lucas",
        "produto": "Headset",
        "quantidade": 1,
        "valor": 300.00
    }
]

for pedido in pedidos: # Enviando os pedidos para a fila
    mensagem = json.dumps(pedido)
    canal.basic_publish(exchange="", routing_key="pedidos", body=mensagem, properties=pika.BasicProperties(delivery_mode=2))
    print(f"Pedido {pedido['id']} enviado para a fila!")
    time.sleep(1)


print("\nTodos os pedidos foram enviados!")

conexao.close()
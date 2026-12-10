# Sistema de Processamento de Pedidos com RabbitMQ

## 1. Sobre o projeto

Este projeto implementa um sistema distribuído de processamento de pedidos de um comércio eletrônico utilizando o paradigma **Message Queue (Fila de Mensagens)**, com o RabbitMQ como intermediário de mensagens (broker).

O sistema permite que um produtor envie pedidos para uma fila, enquanto dois consumidores trabalham simultaneamente para processar as mensagens. O RabbitMQ realiza a distribuição dos pedidos entre os consumidores, permitindo que o processamento continue mesmo quando um deles é interrompido.

## 2. Tecnologias utilizadas

* **Python:** linguagem utilizada no desenvolvimento do produtor e dos consumidores.
* **RabbitMQ:** broker responsável por receber, armazenar e distribuir as mensagens.
* **Pika:** biblioteca Python utilizada para comunicação com o RabbitMQ.
* **Docker Compose:** utilizado para iniciar e configurar o RabbitMQ.

## 3. Arquitetura do sistema

O sistema é composto por três elementos principais:

* **Produtor (`produtor.py`):** cria os pedidos em formato JSON e os envia para a fila `pedidos`.
* **Broker (RabbitMQ):** recebe e armazena as mensagens, distribuindo os pedidos entre os consumidores disponíveis.
* **Consumidores (`consumidor_pedidos.py` e `consumidor_estoque.py`):** recebem e processam os pedidos de forma concorrente.

Os dois consumidores atuam como trabalhadores concorrentes da mesma fila. Portanto, cada mensagem é entregue a apenas um consumidor por vez, e não aos dois simultaneamente.

### Fluxo de funcionamento

1. O produtor cria os pedidos.
2. As mensagens são enviadas para a fila `pedidos` no RabbitMQ.
3. O broker disponibiliza as mensagens aos consumidores.
4. Os consumidores processam os pedidos recebidos.
5. Após o processamento, cada consumidor envia uma confirmação (`ack`) ao RabbitMQ.
6. O broker remove da fila as mensagens confirmadas.

## 4. Estrutura do projeto

```text
Sistema-pedidos/
├── produtor.py
├── consumidor_pedidos.py
├── consumidor_estoque.py
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .gitignore
```

## 5. Como executar o projeto

### Pré-requisitos

* Python instalado;
* Docker e Docker Compose;
* Ambiente virtual Python.

### 5.1. Iniciar o RabbitMQ

Na pasta do projeto, execute:

```bash
docker compose up -d
```

Para verificar se o container está funcionando:

```bash
docker compose ps
```

### 5.2. Preparar o ambiente Python

Criar o ambiente virtual:

```bash
python -m venv venv
```

Ativar o ambiente virtual no Linux:

```bash
source venv/bin/activate
```

Instalar as dependências:

```bash
pip install -r requirements.txt
```

### 5.3. Executar os consumidores

Abra dois terminais diferentes, ambos na pasta do projeto.

**Terminal 1:**

```bash
python consumidor_pedidos.py
```

**Terminal 2:**

```bash
python consumidor_estoque.py
```

Os dois consumidores ficarão aguardando mensagens na fila `pedidos`.

### 5.4. Executar o produtor

Em um terceiro terminal, execute:

```bash
python produtor.py
```

O produtor enviará cinco pedidos para a fila, que serão distribuídos entre os consumidores ativos.

## 6. Configurações do RabbitMQ

O RabbitMQ é executado por meio do Docker Compose, utilizando a imagem `rabbitmq:4-management`.

As configurações utilizadas são:

* Porta `5672`: comunicação entre as aplicações e o broker.
* Porta `15672`: painel de gerenciamento do RabbitMQ.
* Usuário: `admin`.
* Senha: `admin123`.
* Fila: `pedidos`.

O painel de gerenciamento permite visualizar as filas, as mensagens disponíveis e as mensagens aguardando confirmação.

## 7. Tratamento de mensagens e tolerância a falhas

A fila é declarada como durável (`durable=True`), e as mensagens são publicadas com persistência (`delivery_mode=2`).

Os consumidores utilizam confirmação manual (`auto_ack=False`) e enviam um `ack` somente após concluir o processamento da mensagem.

Também é utilizado `prefetch_count=1`, limitando a uma mensagem não confirmada por consumidor.

Quando um consumidor é interrompido antes de confirmar uma mensagem, o RabbitMQ pode devolvê-la à fila para que outro consumidor ativo realize o processamento.

Esse comportamento permite que o sistema continue funcionando mesmo quando um dos trabalhadores apresenta uma falha.

## 8. Testes realizados

Foram realizados testes para verificar o funcionamento do sistema:

* **Envio de mensagens:** o produtor enviou cinco pedidos para a fila.
* **Processamento concorrente:** os dois consumidores receberam e processaram pedidos da mesma fila.
* **Distribuição de mensagens:** cada pedido foi entregue a apenas um consumidor por vez.
* **Interrupção de consumidor:** um dos consumidores foi encerrado durante a execução, enquanto o outro continuou processando os pedidos.
* **Recuperação de mensagens:** uma mensagem que ainda não havia recebido confirmação foi disponibilizada novamente para processamento pelo consumidor ativo.
* **Verificação da fila:** ao final dos testes, a fila apresentou zero mensagens aguardando e zero mensagens não confirmadas.

## 9. Vantagens e limitações do paradigma

### Vantagens

* Desacoplamento entre produtor e consumidores.
* Processamento assíncrono das mensagens.
* Distribuição de trabalho entre múltiplos consumidores.
* Possibilidade de continuar o processamento quando um consumidor falha.
* Maior flexibilidade e escalabilidade do sistema.

### Limitações

* Dependência do broker para a comunicação entre os componentes.
* Necessidade de monitoramento e manutenção do RabbitMQ.
* Possibilidade de reentrega de mensagens não confirmadas, exigindo cuidados para evitar processamento duplicado.
* A configuração e o gerenciamento do broker adicionam complexidade ao sistema.

## 10. Justificativa da escolha

O paradigma Message Queue foi escolhido porque o processamento de pedidos de um comércio eletrônico pode ocorrer de maneira assíncrona, sem exigir que o produtor aguarde a conclusão do trabalho dos consumidores.

O RabbitMQ atua como intermediário, permitindo que produtor e consumidores funcionem de maneira independente. Além disso, a utilização de múltiplos consumidores possibilita distribuir o processamento e manter o sistema funcionando quando um deles é interrompido.

Uma alternativa seria utilizar comunicação direta entre os componentes, por meio de requisições HTTP. Entretanto, essa abordagem criaria maior dependência entre produtor e serviços consumidores, enquanto a fila de mensagens oferece maior desacoplamento e flexibilidade.

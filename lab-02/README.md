# Lab 02 - Análise de tráfego TCP e UDP

## Descrição

Este trabalho tem como objetivo analisar o comportamento dos protocolos TCP e UDP a partir de capturas de tráfego de rede realizadas com o Wireshark. As capturas, armazenadas em arquivos `.pcapng`, são processadas com Python e Scapy, e os resultados da análise são apresentados em gráficos gerados com Matplotlib.

Na análise do TCP, foram analisados os números de sequência, os reconhecimentos de dados (ACKs), o tempo de ida e volta (RTT) e a taxa de transferência ao longo de uma conexão utilizada para enviar um arquivo. Na análise do UDP, foram analisadas consultas DNS, calculando o tempo entre cada consulta e sua resposta e comparando os campos dos cabeçalhos UDP e TCP.

## Requisitos

É necessário ter Python 3 e as bibliotecas Scapy e Matplotlib instaladas no ambiente de execução, como conda ou venv. Instale as dependências com:

    pip install scapy matplotlib

## Execução

Execute os scripts a partir do diretório `lab-02`:

    python3 tcp_analysis.py
    python3 udp_analysis.py

O script UDP utiliza `udp-capture.pcapng` e `tcp-capture.pcapng`.

## Resultados

Os gráficos e demais resultados são salvos automaticamente nos diretórios:

- `output/tcp/`: gráficos de número de sequência, RTT/EstimatedRTT e vazão TCP.
- `output/udp/`: gráfico do RTT das consultas DNS e comparação dos campos dos cabeçalhos UDP e TCP.

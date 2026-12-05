# Lab 03 - Análise e previsão de tráfego de rede

## Descrição

Este projeto analisa traces de tráfego de backbone disponibilizados pelo projeto MAWI, comparando capturas de 15 minutos realizadas no mesmo dia e horário em 2007 e 2024. Os dados permitem observar mudanças no volume e na composição do tráfego ao longo do tempo.

O trabalho está dividido em uma análise exploratória dos dados (EDA) e na previsão do throughput com redes neurais recorrentes do tipo LSTM (*Long Short-Term Memory*). O modelo usa valores anteriores de throughput para prever o próximo intervalo e é avaliado em dados posteriores aos usados no treinamento.

## Requisitos

Para execução local, use Python 3 em um ambiente conda ou venv e instale as dependências:

    pip install numpy pandas matplotlib pyarrow scikit-learn tensorflow jupyter ipykernel

Os notebooks utilizam os arquivos pré-processados em `data/`, que podem ser gerados opcionalmente com [00_preprocessamento_MAWI.ipynb](notebooks/00_preprocessamento_MAWI.ipynb) ou baixados já processados do [Google Drive do projeto](https://drive.google.com/drive/folders/1we1rxJUyO4sP6mBCdY2Ryr-F0GjtAsg9?usp=drive_link).

## Execução

**Local:** abra os notebooks e selecione o ambiente Python configurado. Execute as células em ordem.

**Google Colab:** abra os notebooks no Colab e disponibilize os dados pré-processados na sessão, por exemplo, montando o Drive e copiando ou ajustando o caminho. Na célula de configuração de cada notebook, atualize `PASTA_DADOS` e, quando aplicável, `PASTA_OUTPUT` e `PASTA_MODELOS` para os diretórios usados no Colab.

Execute os notebooks nesta ordem:

1. `01_EDA.ipynb`: explora e compara o throughput, os protocolos e os tamanhos dos pacotes dos traces de 2007 e 2024.
2. `02_LSTM.ipynb`: prepara as séries temporais, treina e avalia modelos LSTM e compara previsões entre os dois anos.

## Resultados

Os gráficos são salvos em `output/`, e os modelos treinados são salvos em `models/`. Entre os resultados gerados estão:

- `throughput.png`: série temporal do throughput.
- `hist_throughput_protocols.png` e `hist_packet_sizes.png`: distribuições de throughput e tamanhos de pacotes por protocolo.
- `lstm_results.png` e `lstm_best_results.png`: resultados e comparação das previsões LSTM.
- `lstm_cross_validation.png`: comparação entre os modelos treinados em 2007 e 2024.
- `lstm_2007.keras` e `lstm_2024.keras`: modelos salvos.

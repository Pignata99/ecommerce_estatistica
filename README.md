# Dashboard de Análise — E-commerce

Aplicação Dash criada para o projeto do curso da EBAC. Ela lê o arquivo `ecommerce_estatistica.csv` e mostra os gráficos do módulo anterior num painel interativo, sem que o cliente precise usar Python.

## Gráficos

1. **Histograma**: distribuição dos preços
2. **Dispersão**: preço x nota
3. **Mapa de calor**: correlação entre as variáveis
4. **Barras**: as 10 marcas com mais produtos
5. **Pizza**: produtos por temporada
6. **Densidade**: distribuição das notas
7. **Regressão**: número de avaliações x quantidade vendida

Os filtros de **gênero** e **faixa de preço** atualizam todos os gráficos e os cartões de resumo.

## Como executar

```bash
pip install -r requirements.txt
python app.py
```

Depois, abra no navegador o endereço que aparece no terminal (normalmente http://127.0.0.1:8050).

## Estrutura

```
├── app.py                     # aplicação Dash
├── ecommerce_estatistica.csv  # dados
├── assets/style.css           # estilo da página
└── requirements.txt           # bibliotecas necessárias
```

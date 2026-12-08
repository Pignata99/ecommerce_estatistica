import unicodedata

import numpy as np
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html
from scipy.stats import gaussian_kde

# ----------------------------------------------------------------------
# 1. Leitura dos dados
# ----------------------------------------------------------------------
df = pd.read_csv('ecommerce_estatistica.csv')

# Remove acentos dos nomes das colunas (ex.: 'Preço' -> 'Preco')
df.columns = [
    unicodedata.normalize('NFKD', col).encode('ascii', 'ignore').decode('ascii')
    for col in df.columns
]
df = df.drop(columns=['Unnamed: 0'], errors='ignore')

COR = '#6A1B9A'
COLUNAS_CORR = ['Nota', 'N_Avaliacoes', 'Desconto', 'Preco', 'Qtd_Vendidos_Cod',
                'Marca_Freq', 'Material_Freq', 'Temporada_Cod']


# ----------------------------------------------------------------------
# 2. Funções que criam cada gráfico
# ----------------------------------------------------------------------
def grafico_histograma(dados):
    fig = px.histogram(dados, x='Preco', nbins=30, color_discrete_sequence=[COR],
                       title='Histograma — Distribuição dos Preços')
    fig.update_layout(xaxis_title='Preço (R$)', yaxis_title='Quantidade de produtos',
                      bargap=0.05)
    return fig


def grafico_dispersao(dados):
    fig = px.scatter(dados, x='Preco', y='Nota', hover_name='Titulo', opacity=0.6,
                     color_discrete_sequence=['#1565C0'],
                     title='Dispersão — Preço x Nota')
    fig.update_layout(xaxis_title='Preço (R$)', yaxis_title='Nota dos clientes')
    return fig


def grafico_mapa_calor(dados):
    correlacao = dados[COLUNAS_CORR].corr().round(2)
    fig = px.imshow(correlacao, text_auto=True, color_continuous_scale='RdBu_r',
                    zmin=-1, zmax=1, title='Mapa de Calor — Correlação entre as Variáveis')
    fig.update_layout(xaxis_title='', yaxis_title='')
    return fig


def grafico_barras(dados):
    top_marcas = dados['Marca'].value_counts().head(10).sort_values()
    fig = px.bar(x=top_marcas.values, y=top_marcas.index, orientation='h', text=top_marcas.values,
                 color_discrete_sequence=['#00897B'], title='Barras — Top 10 Marcas com Mais Produtos')
    fig.update_layout(xaxis_title='Quantidade de produtos', yaxis_title='Marca')
    return fig


def grafico_pizza(dados):
    temporadas = dados['Temporada'].value_counts()
    # Junta temporadas com menos de 3% em "Outras" para a pizza ficar legível
    proporcao = temporadas / temporadas.sum()
    temporadas = pd.concat([
        temporadas[proporcao >= 0.03],
        pd.Series({'Outras': temporadas[proporcao < 0.03].sum()}),
    ])
    temporadas = temporadas[temporadas > 0]
    fig = px.pie(names=temporadas.index, values=temporadas.values,
                 color_discrete_sequence=px.colors.qualitative.Set2,
                 title='Pizza — Produtos por Temporada')
    return fig


def grafico_densidade(dados):
    fig = px.histogram(dados, x='Nota', histnorm='probability density', nbins=20, opacity=0.35,
                       color_discrete_sequence=['#C62828'],
                       title='Densidade — Distribuição das Notas')
    # Curva de densidade (KDE)
    if dados['Nota'].nunique() > 1:
        kde = gaussian_kde(dados['Nota'])
        eixo_x = np.linspace(dados['Nota'].min() - 0.3, dados['Nota'].max() + 0.3, 200)
        fig.add_scatter(x=eixo_x, y=kde(eixo_x), mode='lines', name='Densidade',
                        line=dict(color='#C62828', width=3))
    fig.update_layout(xaxis_title='Nota', yaxis_title='Densidade', showlegend=False)
    return fig


def grafico_regressao(dados):
    fig = px.scatter(dados, x='N_Avaliacoes', y='Qtd_Vendidos_Cod', hover_name='Titulo',
                     trendline='ols', opacity=0.6,
                     color_discrete_sequence=['#5E35B1'], trendline_color_override='#E65100',
                     title='Regressão — Número de Avaliações x Quantidade Vendida')
    fig.update_layout(xaxis_title='Número de avaliações', yaxis_title='Quantidade vendida')
    return fig


def cartao(titulo, valor):
    return html.Div(className='cartao', children=[
        html.P(titulo, className='cartao-titulo'),
        html.H3(valor, className='cartao-valor'),
    ])


# ----------------------------------------------------------------------
# 3. Layout da aplicação
# ----------------------------------------------------------------------
app = Dash(__name__)
app.title = 'Dashboard E-commerce'

generos = sorted(df['Genero'].unique())
preco_min, preco_max = int(df['Preco'].min()), int(df['Preco'].max()) + 1

app.layout = html.Div(className='pagina', children=[
    html.H1('Dashboard de Análise — E-commerce'),
    html.P('Explore os dados de produtos: preços, notas, avaliações, marcas e temporadas. '
           'Use os filtros abaixo para atualizar todos os gráficos.'),

    html.Div(className='filtros', children=[
        html.Div(children=[
            html.Label('Gênero'),
            dcc.Dropdown(id='filtro-genero', options=generos, multi=True,
                         placeholder='Todos os gêneros'),
        ]),
        html.Div(children=[
            html.Label('Faixa de preço (R$)'),
            dcc.RangeSlider(id='filtro-preco', min=preco_min, max=preco_max, step=1,
                            value=[preco_min, preco_max],
                            marks={v: f'R$ {v}' for v in range(0, preco_max + 1, 50)},
                            tooltip={'placement': 'bottom'}),
        ]),
    ]),

    html.Div(id='cartoes', className='linha-cartoes'),

    html.Div(className='grade', children=[
        dcc.Graph(id='histograma'),
        dcc.Graph(id='dispersao'),
        dcc.Graph(id='mapa-calor'),
        dcc.Graph(id='barras'),
        dcc.Graph(id='pizza'),
        dcc.Graph(id='densidade'),
    ]),
    dcc.Graph(id='regressao'),
])


# ----------------------------------------------------------------------
# 4. Callback: atualiza tudo quando os filtros mudam
# ----------------------------------------------------------------------
@app.callback(
    Output('cartoes', 'children'),
    Output('histograma', 'figure'),
    Output('dispersao', 'figure'),
    Output('mapa-calor', 'figure'),
    Output('barras', 'figure'),
    Output('pizza', 'figure'),
    Output('densidade', 'figure'),
    Output('regressao', 'figure'),
    Input('filtro-genero', 'value'),
    Input('filtro-preco', 'value'),
)
def atualizar(generos_escolhidos, faixa_preco):
    dados = df[(df['Preco'] >= faixa_preco[0]) & (df['Preco'] <= faixa_preco[1])]
    if generos_escolhidos:
        dados = dados[dados['Genero'].isin(generos_escolhidos)]

    if dados.empty:
        vazio = px.scatter(title='Nenhum produto encontrado com esses filtros')
        return [cartao('Produtos', '0')], *([vazio] * 7)

    cartoes = [
        cartao('Produtos', f'{len(dados)}'),
        cartao('Preço médio', f'R$ {dados["Preco"].mean():.2f}'.replace('.', ',')),
        cartao('Nota média', f'{dados["Nota"].mean():.2f}'.replace('.', ',')),
        cartao('Desconto médio', f'{dados["Desconto"].mean():.0f}%'),
    ]

    return (
        cartoes,
        grafico_histograma(dados),
        grafico_dispersao(dados),
        grafico_mapa_calor(dados),
        grafico_barras(dados),
        grafico_pizza(dados),
        grafico_densidade(dados),
        grafico_regressao(dados),
    )


if __name__ == '__main__':
    app.run(debug=True)

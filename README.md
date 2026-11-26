# Radar Moradia SP

**Aluguel, renda e acessibilidade financeira.**

O Radar Moradia SP investiga como o valor dos aluguéis anunciados pesa sobre diferentes referências de renda no município de São Paulo. O projeto apresenta mapas de acessibilidade em 2026 e cenários até 2029, com o objetivo de discutir a pressão financeira sobre famílias de menor renda.

**[Abrir o dashboard público](https://radar-moradia-sp.streamlit.app/)**

## Mapas de acessibilidade

Os mapas classificam os distritos conforme o comprometimento do orçamento para cinco perfis de renda. São cenários de comparação, **não estimativas da renda real dos moradores de cada distrito**.

| B1 | B2 |
|:--:|:--:|
| <img src="docs/img/mapa_b1.png" width="290" alt="Mapa de acessibilidade para referência B1"> | <img src="docs/img/mapa_b2.png" width="290" alt="Mapa de acessibilidade para referência B2"> |

| C1 | C2 |
|:--:|:--:|
| <img src="docs/img/mapa_c1.png" width="290" alt="Mapa de acessibilidade para referência C1"> | <img src="docs/img/mapa_c2.png" width="290" alt="Mapa de acessibilidade para referência C2"> |

| D/E |
|:--:|
| <img src="docs/img/mapa_de.png" width="290" alt="Mapa de acessibilidade para referência D/E"> |

### Como ler as cores

- **Verde — dentro da referência:** aluguel até 30% da renda, com saldo parcial positivo.
- **Amarelo — orçamento pressionado:** aluguel acima de 30% e até 50%, com saldo parcial positivo.
- **Laranja — comprometimento severo:** aluguel acima de 50%, com saldo parcial positivo.
- **Vermelho — renda insuficiente:** aluguel e uma cesta básica de referência atingem ou ultrapassam a renda considerada.
- **Cinza — dados indisponíveis:** sem anúncios adequados na base consultada.

O saldo parcial considera **renda − aluguel − uma cesta básica de referência**; não inclui todas as despesas familiares. Os patamares de 30% e 50% são referências analíticas, não garantias de sustentabilidade financeira.

## Projeções até 2029

Os modelos Holt e regressão log-linear foram avaliados sobre uma série histórica **municipal** do FipeZAP. Os cenários futuros aplicam a variação estimada aos valores distritais de 2026 e comparam diferentes hipóteses de crescimento da renda. **Não são previsões oficiais por distrito ou por classe social.**

![Trajetórias do índice de aluguel](docs/img/trajetorias.png)

![Efeito dos cenários de renda](docs/img/impacto.png)

## Aplicativo

A interface em Streamlit reúne mapas, indicadores, filtros, gráficos, projeções e o relatório em PDF.

Para executar localmente:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

A publicação no Streamlit Community Cloud pode utilizar o arquivo principal `app.py`. O aplicativo está publicado na branch `main`, com entrada `app.py` e Python 3.12.

## Dados e método

As classificações utilizam valores de aluguel anunciados e referências nacionais de renda, com áreas sem dados indicadas separadamente. O histórico FipeZAP serve à projeção **municipal**; não foram treinados modelos independentes para os 96 distritos. Os critérios e as limitações estão detalhados em [`METODOLOGIA_FAIXAS_DE_RISCO.md`](METODOLOGIA_FAIXAS_DE_RISCO.md) e no [relatório](documentos/relatorio.pdf).

**Fontes de referência:** dados imobiliários descritos no relatório; FipeZAP; ABEP; Fundação João Pinheiro; Joint Center for Housing Studies (Harvard).

## Autoria e contexto acadêmico

**[yukioarthur](https://github.com/yukioarthur)** e **Pedro Sampaio**  
Centro Universitário Senac · Tecnologia em Sistemas para Internet  
Disciplina: Introdução à Ciência de Dados · 2026

Projeto acadêmico sobre desigualdade social e acessibilidade financeira à moradia. A pesquisa dialoga com os ODS 10 e 11 da ONU, sem vínculo de endosso institucional.

## Licenciamento e atribuições

Publicação acadêmica. Não foi concedida uma licença aberta geral ao código ou ao texto autoral; os direitos dos autores permanecem reservados, sem impedir a visualização e o fork permitidos pelos termos do GitHub.

A malha e as figuras cartográficas derivadas de GeoSampa/PMSP seguem **CC BY-SA 4.0**, com atribuição à Prefeitura de São Paulo e aos autores das adaptações. As outras fontes conservam seus próprios direitos; não estão abrangidas por uma licença de software. Consulte [licenciamento](LICENCIAMENTO.md) e [fontes e direitos](FONTES_E_DIREITOS.md).

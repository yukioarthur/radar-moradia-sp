# Publicar no GitHub e no Streamlit Community Cloud

1. Na pasta `app_v5/`, envie **os arquivos já extraídos** para a raiz do repositório GitHub. Não envie somente o ZIP.
2. A raiz do repositório deve conter `app.py`, `requirements.txt`, `dados/`, `documentos/`, `.streamlit/` e `README.md`.
3. No [Streamlit Community Cloud](https://share.streamlit.io/) escolha o repositório, a branch e o arquivo inicial `app.py`. Configure um Python compatível com o `requirements.txt` (sugestão: 3.12).
4. Confira no aplicativo: mapas, 3 métricas, filtros de referência e distrito, gráfico de barras, histograma, linha temporal e sinalizadores de piora/melhora. O PDF pode ser baixado na aba "Dados e fontes".
5. Se houver falha, consulte os logs e confira a instalação das bibliotecas, a estrutura das pastas e a disponibilidade de todos os CSVs.

## Arquivos necessários na raiz

```text
app.py
requirements.txt
README.md
CHECKLIST_PARTE2.md
DEPLOY_GITHUB.md
.streamlit/config.toml
dados/cenarios.csv
dados/distritos_mapa.geojson
dados/projecoes/cenarios_futuros.csv
dados/projecoes/projecoes_anuais.csv
dados/projecoes/projecoes_mensais.csv
dados/projecoes/metricas.csv
dados/projecoes/modelo_final.json
dados/projecoes/serie_fipe_sp.csv
documentos/relatorio.pdf
```

Os modelos históricos de 2020 não alimentam mais o app. A etapa de treinamento é executada no notebook da Parte 3, não no servidor Streamlit.

Publicado e validado em 26/11/2026: https://radar-moradia-sp.streamlit.app/ . Branch `main`, entrada `app.py`, Python 3.12. Confira o escopo e os limites em `SEGURANCA.md`.

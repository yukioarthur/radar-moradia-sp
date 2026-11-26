# Metodologia complementar — faixas de risco financeiro (22/11/2026)

## Por que mudou?
A categoria antiga `ATENCAO` misturava comprometimentos de 31% com valores acima de 50%, ocultando situações de maior risco, mesmo quando aluguel e uma cesta básica ainda cabiam na renda. A subdivisão é **pós-processamento interpretativo**, não é um novo modelo de machine learning.

## Regras exclusivas e em ordem de prioridade

1. **Sem dados**: distrito sem anúncio ou indicador ausente.
2. **Renda insuficiente (vermelho)**: renda menos aluguel mediano menos cesta de um adulto **≤ 0**. Essa regra prevalece mesmo que o aluguel sozinho não ultrapasse 50% ou 100% da renda.
3. **Comprometimento severo (laranja)**: aluguel **>50%** da renda, com saldo parcial **>0**.
4. **Orçamento pressionado (amarelo)**: aluguel **>30% e ≤50%**, com saldo parcial **>0**.
5. **Dentro da referência (verde)**: aluguel **≤30%** e saldo parcial **>0**.

Fórmulas: `peso = 100 × aluguel / renda`; `saldo_parcial = renda − aluguel − cesta básica (um adulto)`. Renda ABEP é média nacional de referência. A cesta representa apenas uma despesa alimentar específica. **Não se está estimando o orçamento completo.**

## Fundamentação e distinções metodológicas

- **Fundação João Pinheiro**: aplica o conceito de ônus excessivo com aluguel urbano acima de 30% da renda familiar para domicílios com renda até três salários mínimos. Fonte: https://fjp.mg.gov.br/deficit-habitacional-recua-34-no-brasil-e-soma-5-773-983-domicilios/
- **Harvard Joint Center for Housing Studies, *America's Rental Housing 2026***: utiliza o termo *cost-burdened* para >30% e *severely cost-burdened* para >50%, normalmente somando aluguel e serviços. **O Radar usa aluguel isolado**, portanto é uma analogia de faixa de risco, não aplicação idêntica do indicador americano. Fonte: https://www.jchs.harvard.edu/blog/six-takeaways-americas-rental-housing-2026
- **Harvard JCHS, *The Rent Eats More***: alerta que a razão custo/renda, por si só, não captura se restam recursos para as demais despesas. Fonte: https://www.jchs.harvard.edu/research-areas/working-papers/rent-eats-more-residual-income-housing-cost-burdens-2019-2023
- **Não adotamos automaticamente o limiar OCDE de 40%**: essa metodologia considera renda disponível e custo total de moradia, não diretamente comparáveis com o aluguel nominal e renda de referência do Radar.

## Integridade e reprodutibilidade

- Dados brutos, modelos treinados, métricas e previsão nominal não foram recalculados. Os modelos Holt e regressão permanecem com seus resultados originais.
- A nova classificação subdivide a antiga categoria `ATENCAO` em `PRESSAO_30_50` e `SEVERO_50`. A soma das duas **deve** coincidir com `ATENCAO` em todos os cenários. `SEM_SOBRA` é renomeado como `RENDA_INSUFICIENTE` sem modificar a definição quantitativa.
- Os 96 distritos por perfil incluem 20 sem dados. As contagens são de **distritos**, não de famílias.
- Projeções 2027–2029 são hipóteses condicionais: aumento de renda 0%, 4% ou 8% ao ano e custo da cesta +4%; fator FipeZAP municipal aplicado uniformemente aos distritos.

## Regeração

- `python gerar_mapas_4_faixas.py` recompõe os cinco mapas a partir do GeoJSON e dos cenários de 2026. Exige geopandas (dependência **opcional**, somente para gerar PDF).
- `python gerar_relatorio.py` constrói PDF de dez páginas e sincroniza `app_v5/documentos/relatorio.pdf`.
- `streamlit run app.py` a partir de `app_v5/` executa o painel; as faixas são calculadas em tempo de execução por `criterios_risco.py`.
- Notebook da Parte 3 continua reexecutável sem esse pós-processamento, já que ele documenta os modelos preditivos e os cenários subjacentes.

"""Radar Moradia SP — Parte 2. Visualização financeira e previsões condicionais.

As cinco classes do legado são preservadas apenas nos CSVs originais; aqui se apresenta
uma subclassificação de orçamento pressionado em duas faixas (>30–50% e >50%).
O notebook/treinamento preditivo não é alterado por este pós-processamento.
"""
from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from criterios_risco import classificar, ORDER, LABELS, COLORS, SHORT

ROOT=Path(__file__).resolve().parent
FJP='https://fjp.mg.gov.br/deficit-habitacional-recua-34-no-brasil-e-soma-5-773-983-domicilios/'
HARVARD='https://www.jchs.harvard.edu/blog/six-takeaways-americas-rental-housing-2026'
RESIDUAL='https://www.jchs.harvard.edu/research-areas/working-papers/rent-eats-more-residual-income-housing-cost-burdens-2019-2023'


def money(x):
    return 'R$ '+f'{float(x):,.2f}'.replace(',','X').replace('.',',').replace('X','.')


@st.cache_data

def load_data():
    d=pd.read_csv(ROOT/'dados/cenarios.csv',dtype={'codigo_distrito':str})
    f=pd.read_csv(ROOT/'dados/projecoes/cenarios_futuros.csv',dtype={'codigo_distrito':str})
    geo=json.loads((ROOT/'dados/distritos_mapa.geojson').read_text(encoding='utf-8'))
    metrics=pd.read_csv(ROOT/'dados/projecoes/metricas.csv')
    d['risco']=classificar(d,'comprometimento_renda_pct','saldo_parcial_BRL')
    f['risco']=classificar(f,'comprometimento_projetado_pct','saldo_parcial_projetado_BRL')
    return d,f,geo,metrics


def counts(d):
    vc=d[d.n_anuncios.gt(0)].risco.value_counts()
    return {k:int(vc.get(k,0)) for k in ORDER}


def names(d):
    d=d.copy();d['Faixa de risco']=d.risco.map(LABELS);return d


def label_color(x):
    v=str(x)
    if '🔴' in v: return 'background-color: #f9e4e2; color: #982f33;'
    if '🟠' in v: return 'background-color: #fce9d9; color: #955323;'
    if '🟡' in v: return 'background-color: #fff1cf; color: #74551c;'
    if '🟢' in v: return 'background-color: #e2f2eb; color: #176b55;'
    return 'background-color: #eef2f4; color: #526476;'


st.set_page_config(page_title='Radar Moradia SP',page_icon='🏠',layout='wide')
base,future,geography,metrics=load_data()
st.title('Radar Moradia SP')
st.caption('Aluguel, renda e acessibilidade financeira')
st.write('O aluguel compromete quanto da renda? E o que pode acontecer até 2029?')
st.info('**Referência financeira do estudo:** aluguel de até **30% da renda domiciliar**; entre **mais de 30% e 50%**, '
        'o orçamento está pressionado; **acima de 50%**, há comprometimento severo. Quando aluguel + uma cesta básica '
        'atingem ou ultrapassam a renda, mostramos **renda insuficiente** — mesmo que o aluguel não consuma 100%. '
        'Essas são faixas analíticas, não diagnósticos de famílias reais.')
st.caption('Fontes de referência para os limiares: Fundação João Pinheiro (ônus >30% em domicílios urbanos com até 3 salários mínimos) '
           'e Harvard/JCHS (>30% e >50%, considerando aluguel e serviços). O Radar calcula só aluguel; cesta é testada separadamente.')

with st.sidebar:
    st.header('Escolha seu cenário')
    reference=st.selectbox('Referência de renda', ['B1','B2','C1','C2','D/E'],index=2)
    districts=st.multiselect('Distritos',sorted(base.distrito.unique()),placeholder='Todos os distritos',help='Vazio = todos.')
    st.caption('Perfis ABEP são médias domiciliares nacionais e não representam a renda real dos moradores de cada distrito.')

current=base[base.referencia.eq(reference)].copy()
selected=current[current.distrito.isin(districts)].copy() if districts else current.copy()
valid=selected[selected.n_anuncios.gt(0)].copy()
income=float(current.renda_cenario_BRL_out2026.iloc[0])
selected['Faixa de risco']=selected.risco.map(LABELS)
valid['Faixa de risco']=valid.risco.map(LABELS)

analysis,forecast,sources=st.tabs(['Mapa e acessibilidade de 2026','Projeções 2027–2029','Método, fontes e PDF'])
with analysis:
    st.subheader(f'Perfil {reference}: {money(income)} por mês (referência nacional)')
    cts=counts(valid)
    col=st.columns(5)
    col[0].metric('Distritos com anúncios', f'{len(valid)}/{len(selected)}')
    for item,(key,label) in enumerate([('DENTRO_30','Até 30%'),('PRESSAO_30_50','Pressão 30–50%'),('SEVERO_50','Severo >50%'),('RENDA_INSUFICIENTE','Renda insuficiente')],start=1):
        col[item].metric(label,cts[key])
    st.caption('Cada número conta **distritos**, não famílias nem imóveis disponíveis. '
               'Verde: até 30%; amarelo: >30–50%; laranja: >50%; vermelho: renda insuficiente para aluguel + cesta; cinza: sem dados.')

    map_df=names(current)
    if districts:
        map_df.loc[~map_df.distrito.isin(districts),'Faixa de risco']='Fora do filtro'
    map_df['Aluguel mediano']=map_df.aluguel_mediano_mensal_BRL.map(lambda x:money(x) if pd.notna(x) else 'Sem dados')
    map_df['Renda comprometida (%)']=map_df.comprometimento_renda_pct.round(1)
    all_colors={LABELS[k]:v for k,v in COLORS.items()}
    all_colors['Fora do filtro']='#FAFAFA'
    fig=px.choropleth_map(map_df,geojson=geography,locations='codigo_distrito',featureidkey='properties.codigo_distrito',
                          color='Faixa de risco',color_discrete_map=all_colors,
                          category_orders={'Faixa de risco':[LABELS[k] for k in ORDER]+['Fora do filtro']},
                          hover_name='distrito',hover_data={'n_anuncios':True,'Aluguel mediano':True,'Renda comprometida (%)':True,'codigo_distrito':False},
                          map_style='white-bg',center={'lat':-23.70,'lon':-46.63},zoom=8.65)
    fig.update_traces(marker_line_width=.65,marker_line_color='#738797')
    fig.update_layout(height=530,margin=dict(l=0,r=0,t=0,b=0),legend=dict(orientation='h',y=-.03,title=None))
    st.plotly_chart(fig,width='stretch',key='mapa2026')
    st.caption('**Vermelho prevalece** quando não sobra renda para aluguel e cesta básica. '
               'Áreas sem anúncios não significam ausência de imóveis; dados com 1–4 anúncios têm menor robustez.')
    choices=[k for k in ORDER if k!='SEM_DADOS']
    bar_data=pd.DataFrame({'Condição':[LABELS[k] for k in choices],'Distritos':[cts[k] for k in choices]})
    bar=px.bar(bar_data,x='Distritos',y='Condição',orientation='h',color='Condição',
               color_discrete_map=all_colors,text='Distritos',title='Distribuição dos distritos por faixa de risco')
    bar.update_layout(showlegend=False,height=320,margin=dict(l=0,r=15,t=50,b=5));st.plotly_chart(bar,width='stretch',key='barras_risco')
    hist=px.histogram(valid,x='aluguel_mediano_mensal_BRL',color='Faixa de risco',nbins=12,
                      color_discrete_map=all_colors,title='Distribuição dos aluguéis medianos (R$)',
                      labels={'aluguel_mediano_mensal_BRL':'Aluguel mediano por distrito (R$)'})
    hist.update_layout(height=330,yaxis_title='Distritos',margin=dict(l=0,r=10,t=50,b=5))
    st.plotly_chart(hist,width='stretch',key='distribuicao')
    cols={'distrito':'Distrito','n_anuncios':'Anúncios','aluguel_mediano_mensal_BRL':'Aluguel mediano (R$)',
          'comprometimento_renda_pct':'Peso do aluguel (%)','saldo_parcial_BRL':'Saldo parcial (R$)','Faixa de risco':'Risco financeiro'}
    df_view=selected.rename(columns=cols)[list(cols.values())].round(2)
    st.subheader('Dados de cada distrito')
    st.dataframe(df_view.sort_values('Distrito'),hide_index=True,width='stretch',height=310)
    st.download_button('Baixar tabela de 2026',df_view.to_csv(index=False).encode('utf-8-sig'),'distritos_2026.csv','text/csv')

with forecast:
    st.subheader('Como pode mudar o risco financeiro até 2029?')
    c1,c2,c3=st.columns(3)
    meta=json.loads((ROOT/'dados/projecoes/modelo_final.json').read_text(encoding='utf8'))
    model=c1.selectbox('Modelo de aluguel',['Holt log','Linear log','Persistência'],index=0)
    growth=c2.selectbox('Renda nominal por ano',['Baixo (0%)','Central (4%)','Alto (8%)'],index=1)
    year=c3.selectbox('Ano da projeção',[2027,2028,2029])
    st.warning('**Leitura responsável:** a projeção do aluguel é municipal, aplicada por hipótese aos distritos. '
               'Renda 0%, 4% ou 8% ao ano e cesta +4% são cenários, não previsões oficiais por classe. '
               'A piora pode aparecer primeiro na passagem de 30% e 50%, antes da renda ficar insuficiente.')
    projection=future[(future.referencia==reference)&(future.modelo==model)&(future.cenario_renda==growth)&(future.ano==year)].copy()
    if districts:projection=projection[projection.distrito.isin(districts)]
    observed=counts(valid);projected=counts(projection)
    v=projection[projection.n_anuncios.gt(0)]
    bb=valid.comprometimento_renda_pct.median()
    ff=v.comprometimento_projetado_pct.median()
    cols=st.columns(4)
    cols[0].metric('Dentro de 30%',projected['DENTRO_30'],f'{projected["DENTRO_30"]-observed["DENTRO_30"]:+d} vs. 2026',delta_color='normal')
    cols[1].metric('Acima de 50% (severo)',projected['SEVERO_50'],f'{projected["SEVERO_50"]-observed["SEVERO_50"]:+d}',delta_color='inverse',
                   help='Essa categoria só inclui cenários com saldo parcial ainda positivo.')
    cols[2].metric('Renda insuficiente',projected['RENDA_INSUFICIENTE'],f'{projected["RENDA_INSUFICIENTE"]-observed["RENDA_INSUFICIENTE"]:+d}',delta_color='inverse')
    cols[3].metric('Aluguel / renda (mediana)',f'{ff:.1f}%' if len(v) else 'Sem dados',
                   f'{ff-bb:+.1f} p.p.' if len(v) else None,delta_color='inverse')

    oldred=observed['RENDA_INSUFICIENTE'];newred=projected['RENDA_INSUFICIENTE']
    oldrisk=oldred+observed['SEVERO_50'];newrisk=newred+projected['SEVERO_50']
    if len(v)==0:st.info('Não há observações suficientes nesse recorte.')
    elif newred>oldred:st.error(f'🔴 **Piora até {year}:** os distritos com renda insuficiente passam de {oldred} para {newred}. '
                                'O aluguel e uma cesta básica atingem ou excedem a renda de referência.')
    elif newrisk>oldrisk:st.warning(f'🟠 **Aumento do risco até {year}:** distritos na faixa severa ou com renda insuficiente: '
                                    f'{oldrisk} → {newrisk}. O problema cresce mesmo sem novo déficit parcial.')
    elif newred==len(v):st.error(f'🔴 **Situação já crítica:** todos os {newred} distritos observados seguem com renda insuficiente. '
                                 'A contagem estável não indica melhora.')
    elif projected['DENTRO_30']<observed['DENTRO_30']:
        st.warning(f'🟡 **Alerta até {year}:** distritos dentro da referência de 30%: '
                   f'{observed["DENTRO_30"]} → {projected["DENTRO_30"]}. A margem de orçamento diminui.')
    elif newrisk<oldrisk:st.success(f'🟢 **Alívio relativo:** {oldrisk-newrisk} distrito(s) a menos em risco severo ou renda insuficiente.')
    else:st.info('⚪ Nenhuma mudança na contagem das faixas mais críticas. Isso não comprova acessibilidade financeira.')

    rows=[]
    for yy in (2026,2027,2028,2029):
        snap=valid if yy==2026 else future[(future.referencia==reference)&(future.modelo==model)&(future.cenario_renda==growth)&(future.ano==yy)&(future.n_anuncios.gt(0))]
        if districts and yy!=2026:snap=snap[snap.distrito.isin(districts)]
        cnt=counts(snap)
        risk=cnt['SEVERO_50']+cnt['RENDA_INSUFICIENTE'];prev=oldrisk
        if yy==2026:status='2026: ponto de partida'
        elif cnt['RENDA_INSUFICIENTE']>oldred:status='🔴 Mais renda insuficiente'
        elif risk>prev:status='🟠 Mais risco severo'
        elif cnt['RENDA_INSUFICIENTE']==len(snap) and len(snap)>0:status='🔴 Crítico persistente'
        elif cnt['DENTRO_30']<observed['DENTRO_30']:status='🟡 Menos distritos favoráveis'
        elif risk<prev:status='🟢 Alívio relativo'
        else:status='⚪ Sem mudança nas faixas críticas'
        rows.append({'Ano':yy,'Até 30%':cnt['DENTRO_30'],'30–50%':cnt['PRESSAO_30_50'],
                     '>50%':cnt['SEVERO_50'],'Renda insuficiente':cnt['RENDA_INSUFICIENTE'],'Leitura':status})
    st.subheader('Em que ano o risco muda?')
    timeline=pd.DataFrame(rows)
    st.dataframe(timeline.style.map(label_color,subset=['Leitura']),hide_index=True,width='stretch')
    st.caption('Contagens por distrito, não número de moradores. A piora pode acontecer por migração do amarelo para laranja '
               'ou do laranja para vermelho. Uma faixa severa diminuir pode significar avanço para renda insuficiente.')

    history=pd.read_csv(ROOT/'dados/projecoes/serie_fipe_sp.csv',parse_dates=['mes']).tail(65)
    monthly=pd.read_csv(ROOT/'dados/projecoes/projecoes_mensais.csv',parse_dates=['mes'])
    curve=pd.concat([history.rename(columns={'indice_locacao_sp':'Índice'}).assign(Trajetória='Observado')[['mes','Índice','Trajetória']],
                     monthly.rename(columns={'indice_projetado':'Índice','modelo':'Trajetória'})[['mes','Índice','Trajetória']]],ignore_index=True)
    st.plotly_chart(px.line(curve,x='mes',y='Índice',color='Trajetória',title='FipeZAP — índice municipal observado e trajetórias projetadas'),width='stretch')
    sample=future[(future.modelo==model)&(future.referencia==reference)&(future.n_anuncios.gt(0))]
    if districts:sample=sample[sample.distrito.isin(districts)]
    effect=sample.groupby(['ano','cenario_renda'],as_index=False).variacao_comprometimento_pct.mean()
    st.plotly_chart(px.line(effect,x='ano',y='variacao_comprometimento_pct',color='cenario_renda',markers=True,
                            title='Aumento ou redução relativa do peso do aluguel na renda'),width='stretch')
    st.caption('Valor positivo = maior comprometimento e risco orçamentário; negativo = alívio relativo. '
               'É uma variação percentual do indicador, não pontos percentuais de renda nem percentual de moradores.')
    detail=projection[['distrito','n_anuncios','aluguel_projetado_BRL','renda_projetada_BRL','comprometimento_projetado_pct',
                       'saldo_parcial_projetado_BRL','risco']].copy()
    detail['risco']=detail.risco.map(LABELS)
    st.dataframe(detail.round(2),hide_index=True,width='stretch')
    st.download_button('Baixar este cenário projetado',detail.to_csv(index=False).encode('utf-8-sig'),'cenario_futuro.csv','text/csv')
    st.subheader('Modelagem acadêmica (Parte 3)')
    st.write('Dois modelos: regressão log-linear e Holt sobre o índice mensal FipeZAP de São Paulo, '
             'com três janelas cronológicas de teste de 12 meses; persistência como referência simples.')
    st.dataframe(metrics.round(3),hide_index=True,width='stretch')
    st.caption('MAE: pontos do índice, não reais. Holt: MAPE de 2,44% nos testes anuais. '
               'Esses testes não garantem precisão de previsões até 2029 (37 meses).')

with sources:
    st.subheader('O que significam os percentuais?')
    st.markdown('**Até 30% (verde):** aluguel dentro da referência comparativa do estudo e saldo parcial positivo.  '\
                '**Mais de 30% até 50% (amarelo):** orçamento pressionado, mesmo que ainda reste algum dinheiro.  '\
                '**Mais de 50% (laranja):** comprometimento severo do aluguel, com saldo parcial ainda positivo.  '\
                '**Renda insuficiente (vermelho):** renda menos aluguel e uma cesta básica é zero ou negativa; prioridade sobre as demais faixas.')
    st.write('A Fundação João Pinheiro usa >30% para o componente de ônus excessivo com aluguel urbano em famílias '
             'com renda até três salários mínimos. A pesquisa norte-americana Harvard/JCHS considera custo de moradia '
             'e serviços, então seus percentuais não são idênticos à conta de aluguel isolado adotada neste estudo. '
             'Não é um limite legal universal nem comprovação de capacidade financeira de uma família.')
    st.markdown(f'Referências: [Fundação João Pinheiro]({FJP}) · [Harvard JCHS — 2026]({HARVARD}) · '
                f'[Harvard — análise da renda residual]({RESIDUAL}).')
    st.write('Saldo parcial = renda de referência - aluguel mediano anunciado - uma cesta básica para um adulto. '
             'Ficam fora condomínio, serviços, transporte, saúde, demais alimentos e outros moradores. '
             'As classes ABEP são referências nacionais, não uma classificação dos distritos.')
    st.write('Fonte imobiliária consultada em novembro de 2026: 4.782 anúncios de Lello, Prohabitar e Flauzino; '
             '20 distritos sem registros e predominância de um anunciante. Não equivale a todas as ofertas da cidade.')
    st.write('Na modelagem futura, a variação do índice municipal FipeZAP é aplicada aos aluguéis distritais como hipótese. '
             'Não existe previsão oficial de renda por classe, e a classificação não estima a quantidade de famílias afetadas.')
    pdf=ROOT/'documentos/relatorio.pdf'
    st.download_button('Baixar relatório PDF atualizado',pdf.read_bytes(),'Radar_Moradia_SP_Relatorio.pdf','application/pdf')

st.caption('Autoria: yukioarthur e Pedro Sampaio')
st.caption('Centro Universitário Senac · Tecnologia em Sistemas para Internet · Introdução à Ciência de Dados · 2026')
st.caption('Investigação acadêmica sobre desigualdade social, com relação temática aos ODS 10 e 11. Sem endosso oficial do Senac ou da ONU.')

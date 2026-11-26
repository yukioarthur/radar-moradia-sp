"""Classificação financeira derivada: não altera o treinamento de previsão.

Referências de leitura: FJP (ôn. excessivo urbano, >30%, renda até 3 SM);
JCHS Harvard (>30% burden e >50% severe; aluguel + contas no estudo americano).
O estudo Radar considera SOMENTE aluguel; compara separadamente uma cesta básica.
"""
import pandas as pd

ORDER = ["DENTRO_30", "PRESSAO_30_50", "SEVERO_50", "RENDA_INSUFICIENTE", "SEM_DADOS"]
LABELS = {
    "DENTRO_30": "Dentro de 30%",
    "PRESSAO_30_50": "Orçamento pressionado (30–50%)",
    "SEVERO_50": "Comprometimento severo (>50%)",
    "RENDA_INSUFICIENTE": "Renda insuficiente (aluguel + cesta)",
    "SEM_DADOS": "Sem dados",
}
COLORS = {
    "DENTRO_30": "#238B78",
    "PRESSAO_30_50": "#F1C565",
    "SEVERO_50": "#E28D42",
    "RENDA_INSUFICIENTE": "#CB5957",
    "SEM_DADOS": "#DEE5EB",
}
SHORT = {
    "DENTRO_30":"Até 30%",
    "PRESSAO_30_50":"30–50%",
    "SEVERO_50":">50% da renda",
    "RENDA_INSUFICIENTE":"Renda insuficiente",
    "SEM_DADOS":"Sem dados",
}

def classificar(df, pct, saldo, anúncios="n_anuncios"):
    """Categoriza cada cenário; déficit parcial tem precedência sobre aluguel/renda.

    Regra: renda−aluguel−cesta <= 0 implica RENDA_INSUFICIENTE, mesmo se aluguel <= 50%.
    """
    p=pd.to_numeric(df[pct],errors="coerce")
    s=pd.to_numeric(df[saldo],errors="coerce")
    ok=(pd.to_numeric(df[anúncios],errors="coerce")>0)&p.notna()&s.notna()
    result=pd.Series('SEM_DADOS',index=df.index,dtype='object')
    result.loc[ok & (p <=30) & (s>0)]='DENTRO_30'
    result.loc[ok & (p>30) & (p<=50) & (s>0)]='PRESSAO_30_50'
    result.loc[ok & (p>50) & (s>0)]='SEVERO_50'
    result.loc[ok & (s<=0)]='RENDA_INSUFICIENTE'
    return result

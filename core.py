"""Cálculos e figuras independentes de Streamlit; úteis para testes e reprodutibilidade."""
from __future__ import annotations
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go

ROOT=Path(__file__).resolve().parent
COLOR_NO='#234E78'
COLOR_YES='#0E9385'
COLOR_LOSS='#D46B3D'
COLOR_TEXT='#253A54'


def read_bundle(root:Path=ROOT):
    data=root/'dados'
    old=pd.read_csv(data/'resumo_sessoes.csv')
    raw_old=pd.read_csv(data/'medicoes_blocos.csv')
    new=pd.read_csv(data/'resumo_sessoes_extensao.csv')
    raw_r=pd.read_csv(data/'medicoes_intervalos.csv')
    raw_w=pd.read_csv(data/'medicoes_insercoes.csv')
    old_a=json.loads((data/'analise.json').read_text(encoding='utf-8'))
    new_a=json.loads((data/'analise_extensao.json').read_text(encoding='utf-8'))
    meta=json.loads((data/'metadados_extensao.json').read_text(encoding='utf-8'))
    return {'historico':old,'historico_bruto':raw_old,'extensao':new,'intervalos_brutos':raw_r,
            'insercoes_brutas':raw_w,'resultado_historico':old_a,'resultado_extensao':new_a,'metadados':meta}


def scenario(analysis:dict,pct:float):
    matching=[r for r in analysis['intervalos'] if abs(float(r['seletividade_pct'])-float(pct))<1e-7]
    if len(matching)!=1:raise ValueError('Seleção de faixa inexistente')
    return matching[0]


def calc_custo(analysis:dict,pct:float,leituras:int,insercoes:int):
    """Projeção linear de tempo, sem tempo de CRIAR o índice e sem previsão de SLA."""
    if leituras<0 or insercoes<0:raise ValueError('Contagens negativas não são válidas')
    r=scenario(analysis,pct);w=analysis['insercoes']
    ganho_consultas_ms=leituras*(r['sem_indice_mediana_ms']-r['com_indice_mediana_ms'])
    sobrecusto_insercoes_ms=insercoes*(w['com_indice_mediana_lote_ms']-w['sem_indice_mediana_lote_ms'])/w['linhas_por_lote']
    saldo_ms=ganho_consultas_ms-sobrecusto_insercoes_ms
    return dict(ganho_leituras_ms=ganho_consultas_ms,custo_escritas_ms=sobrecusto_insercoes_ms,
                saldo_ms=saldo_ms,compensa=saldo_ms>0,
                consultas=int(leituras),insercoes=int(insercoes),seletividade_pct=float(pct))


def layout(fig,title='',xaxis='',yaxis='',height=410):
    fig.update_layout(title={'text':title,'font':{'size':18,'color':COLOR_TEXT}},height=height,
        font={'family':'Arial, Helvetica, sans-serif','size':13,'color':COLOR_TEXT},
        paper_bgcolor='white',plot_bgcolor='white',margin=dict(l=44,r=20,t=65,b=42),
        legend=dict(orientation='h',yanchor='bottom',y=1.005,xanchor='right',x=1),
        xaxis=dict(title=xaxis,showgrid=True,gridcolor='#edf1f4',zeroline=False),
        yaxis=dict(title=yaxis,showgrid=True,gridcolor='#edf1f4',zeroline=False),hovermode='closest')
    return fig


def point_sessions(df:pd.DataFrame):
    fig=go.Figure()
    for r in df.itertuples():
        fig.add_trace(go.Scatter(x=[r.com_indice,r.sem_indice],y=[r.sessao]*2,mode='lines',
            line=dict(color='#bdcbd6',width=2),hoverinfo='skip',showlegend=False))
    fig.add_trace(go.Scatter(x=df.sem_indice,y=df.sessao,mode='markers',name='Sem índice',
        marker=dict(color=COLOR_NO,size=11),hovertemplate='Sessão %{y}<br>Sem índice: %{x:.4f} ms<extra></extra>'))
    fig.add_trace(go.Scatter(x=df.com_indice,y=df.sessao,mode='markers',name='Com índice',
        marker=dict(color=COLOR_YES,size=11),hovertemplate='Sessão %{y}<br>Com índice: %{x:.5f} ms<extra></extra>'))
    fig=layout(fig,'Busca pontual: pares de sessões','Latência por consulta (ms, log)','Sessão')
    fig.update_xaxes(type='log');fig.update_yaxes(autorange='reversed',dtick=1)
    return fig


def range_tradeoff(analysis:dict, sessions:pd.DataFrame):
    """Ponto e IC usam a mesma razão de medianas das sessões pareadas."""
    rows=sorted(analysis['intervalos'],key=lambda r:r['seletividade_pct'])
    x=[float(r['seletividade_pct']) for r in rows]
    y=[]
    ci=[r['ic95_razao_medianas_sessoes'] for r in rows]
    for pct in x:
        subset=sessions[(sessions.tipo=='intervalo') & np.isclose(sessions.seletividade_pct,pct)]
        if subset.empty: raise ValueError(f'Sem sessões para a faixa {pct}')
        y.append(float(subset.sem_indice_ms.median()/subset.com_indice_ms.median()))
    fig=go.Figure()
    fig.add_hline(y=1,line_dash='dash',line_color='#64748b',annotation_text='1× · equilíbrio',annotation_position='top left')
    # Segmentos com os limites reais do IC, sem truncar caso a estimativa
    # pontual fique fora do intervalo percentil.
    for i,(pct,(lo,hi)) in enumerate(zip(x,ci)):
        fig.add_trace(go.Scatter(x=[pct,pct],y=[lo,hi],mode='lines+markers',
            line=dict(color='#94a3b8',width=3),marker=dict(size=8,symbol='line-ew',color='#64748b'),
            name='IC 95% bootstrap',showlegend=i==0,legendgroup='ic',
            hovertemplate='IC 95%: '+f'{lo:.4g}–{hi:.4g}×'+'<extra></extra>'))
    fig.add_trace(go.Scatter(x=x,y=y,mode='markers+text',
        text=[f'{v:.2f}×'.replace('.',',') for v in y],
        textposition=['top right','top center','top center','bottom left','bottom right'],
        name='Razão de medianas das sessões',
        marker=dict(size=13,color='#234E78',line=dict(color='white',width=1)),
        customdata=ci,
        hovertemplate='Parcela: %{x:g}%<br>Razão sem/com: %{y:.3f}×<br>IC 95%: %{customdata[0]:.3f}–%{customdata[1]:.3f}×<extra></extra>'))
    fig=layout(fig,'O benefício diminui conforme a faixa cresce','Parcela da tabela consultada (%, escala log)','Razão sem/com (×, escala log)',430)
    fig.update_xaxes(type='log',tickmode='array',tickvals=x,ticktext=['0,1%','1%','10%','50%','100%'],
                     range=[-1.23,2.27])
    fig.update_yaxes(type='log',tickmode='array',tickvals=[.1,.2,.5,1,2,5,10,20,50,100],
                     ticktext=['0,1×','0,2×','0,5×','1×','2×','5×','10×','20×','50×','100×'],
                     range=[-1.1,2.1])
    fig.update_layout(margin=dict(l=70,r=46,t=85,b=60))
    return fig


def block_distribution(df:pd.DataFrame, metric:str, log:bool=False):
    """Distribuição descritiva de blocos/lotes, não observações SQL individuais."""
    labels=[('sem_indice','Sem índice',COLOR_NO),('com_indice','Com índice',COLOR_YES)]
    fig=go.Figure()
    for treatment,label,color in labels:
        values=df.loc[df.tratamento==treatment,metric].astype(float)
        if values.empty: raise ValueError(f'Tratamento sem medições: {treatment}')
        fig.add_trace(go.Box(y=values,name=label,marker_color=color,line=dict(color=color,width=2),
            boxpoints='all',jitter=.32,pointpos=-1.45,marker=dict(size=5,opacity=.65,color=color),
            quartilemethod='linear',showlegend=False,hovertemplate=label+': %{y:.5g} ms<extra></extra>'))
    unit='Tempo médio por consulta no bloco (ms)' if metric=='tempo_por_consulta_ms' else 'Tempo por lote de 150 INSERTs + COMMIT (ms)'
    fig=layout(fig,'Distribuição das medições por tratamento',yaxis=unit+(' · escala log' if log else ''),height=370)
    fig.update_yaxes(type='log' if log else 'linear',autorange=True)
    fig.update_xaxes(showgrid=False)
    fig.update_layout(margin=dict(l=74,r=20,t=60,b=50))
    return fig


def range_pair(analysis:dict,pct:float):
    """Comparação em pontos: impede barras de escala logarítmica truncadas."""
    r=scenario(analysis,pct)
    sem=float(r['sem_indice_mediana_ms'])
    com=float(r['com_indice_mediana_ms'])
    fig=go.Figure()
    fig.add_trace(go.Scatter(
        x=[sem,com], y=['Sem índice','Com índice'], mode='markers+text',
        marker=dict(color=[COLOR_NO,COLOR_YES],size=17),
        text=[f'{sem:.4f} ms'.replace('.',','),f'{com:.4f} ms'.replace('.',',')],
        textposition='middle right',showlegend=False,
        hovertemplate='%{y}: %{x:.5f} ms<extra></extra>'
    ))
    fig=layout(fig,f'Tempo da consulta em {r["seletividade_pct"]:g}% da tabela',
               'Tempo por consulta (ms, escala logarítmica)',height=310)
    fig.update_layout(margin=dict(l=50,r=125,t=70,b=42))
    fig.update_xaxes(type='log',range=[np.log10(min(sem,com)/2.8),
                                      np.log10(max(sem,com)*2.8)])
    fig.update_yaxes(showgrid=False,categoryorder='array',
                     categoryarray=['Com índice','Sem índice'])
    return fig


def write_sessions(df:pd.DataFrame):
    df=df[df.tipo=='insercao']
    fig=go.Figure()
    for r in df.itertuples():
        fig.add_trace(go.Scatter(x=[r.sem_indice_ms,r.com_indice_ms],y=[r.sessao]*2,mode='lines',
            line=dict(color='#bdcbd6',width=2),hoverinfo='skip',showlegend=False))
    for key,label,c in [('sem_indice_ms','Sem índice',COLOR_NO),('com_indice_ms','Com índice',COLOR_YES)]:
        fig.add_trace(go.Scatter(x=df[key],y=df.sessao,mode='markers',name=label,marker=dict(size=11,color=c),
            hovertemplate=label+': %{x:.4f} ms<br>Sessão %{y}<extra></extra>'))
    fig=layout(fig,'Inserções: comparação pareada','Tempo por lote de 150 registros (ms)','Sessão')
    fig.update_yaxes(autorange='reversed',dtick=1)
    return fig


def storage_chart(before_kib:float,additional_kib:float):
    fig=go.Figure()
    fig.add_bar(y=['Sem índice','Com índice'],x=[before_kib,before_kib],orientation='h',
        name='Tabelas e estrutura anterior',marker_color=COLOR_NO)
    fig.add_bar(y=['Sem índice','Com índice'],x=[0,additional_kib],orientation='h',
        name='Índice adicional',marker_color=COLOR_YES,
        text=['',f'+{additional_kib:,.0f} KiB'.replace(',','.')],textposition='outside')
    fig=layout(fig,'Espaço do índice','Tamanho do arquivo SQLite (KiB)',height=310)
    fig.update_layout(barmode='stack',margin=dict(l=95,r=60,t=75,b=50));fig.update_yaxes(autorange='reversed',showgrid=False)
    fig.update_xaxes(range=[0,(before_kib+additional_kib)*1.20])
    return fig


def break_even_plot(result:dict):
    """Cascata: contribuições assinadas em segundos e total, sem dupla contagem."""
    vals=[result['ganho_leituras_ms']/1000,-result['custo_escritas_ms']/1000,result['saldo_ms']/1000]
    def label(v):
        # Não arredondar contribuições pequenas não nulas para 0.
        precision=4 if 0<abs(v)<.01 else 2
        return f'{v:+,.{precision}f} s'.replace(',','_').replace('.',',').replace('_','.')
    fig=go.Figure(go.Waterfall(
        x=['Saldo das leituras','Custo das inserções','Saldo final'],
        measure=['relative','relative','total'],y=[vals[0],vals[1],0],
        text=[label(v) for v in vals],textposition='outside',
        connector=dict(line=dict(color='#94a3b8',dash='dot')),
        increasing=dict(marker=dict(color=COLOR_YES)),
        decreasing=dict(marker=dict(color=COLOR_LOSS)),
        totals=dict(marker=dict(color=COLOR_NO)),
        customdata=vals,
        hovertemplate='%{x}: %{customdata:+.6g} s<extra></extra>'))
    fig=layout(fig,'Como as operações compõem o saldo',yaxis='Saldo de tempo estimado (s/dia)',height=390)
    fig.add_hline(y=0,line_color=COLOR_TEXT,line_width=1)
    fig.update_layout(showlegend=False,margin=dict(l=70,r=32,t=60,b=55))
    extent=[0,vals[0],vals[2]]
    span=max(extent)-min(extent)
    pad=span*.22 if span else 1
    fig.update_yaxes(range=[min(extent)-pad,max(extent)+pad])
    return fig

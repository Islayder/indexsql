"""Painel didático: resultados do experimento de indexação no SQLite.

Apenas visualiza medições locais versionadas. Não executa benchmarks no Streamlit Cloud.
"""
from pathlib import Path
import pandas as pd
import streamlit as st

from core import (
    ROOT, read_bundle, scenario, calc_custo, point_sessions, range_tradeoff,
    range_pair, write_sessions, storage_chart, break_even_plot
)

st.set_page_config(
    page_title="Índices SQLite | Lab 5",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown("""
<style>
:root {--ink:#142b43;--muted:#52677d;--line:#e1e8ef;--teal:#087e73;}
[data-testid="stAppViewContainer"] {background:#f3f6fa;}
[data-testid="stHeader"] {background:rgba(243,246,250,.96);border-bottom:1px solid #e1e8ef;}
[data-testid="stMainBlockContainer"], .block-container {
 max-width:1440px; padding:4.75rem clamp(1.1rem,3.2vw,3.8rem) 3rem !important;
}
h1,h2,h3,h4 {color:var(--ink);letter-spacing:-.035em;line-height:1.22;}
h2 {font-size:1.65rem!important;} h3 {font-size:1.28rem!important;}
[data-testid="stSidebar"], [data-testid="stSidebarContent"] {background:#fff;}
[data-testid="stSidebar"] {border-right:1px solid var(--line);}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.65rem;}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {padding-top:2rem;}
.brand {display:flex;align-items:center;gap:12px;margin:8px 0 20px;}
.brand-mark {display:grid;place-items:center;width:42px;height:42px;border-radius:12px;background:#15354f;color:#fff;font-size:18px;font-weight:800;}
.brand-title {font-size:22px;line-height:1.1;font-weight:800;color:var(--ink);letter-spacing:-.06em;}
.brand-sub {font-size:11px;color:var(--muted);margin-top:5px;}
.nav-heading {font-size:11px;letter-spacing:.13em;color:var(--muted);font-weight:750;margin:8px 0 2px;}
.toc-list {list-style:none;padding:0;margin:4px 0 12px;}
.toc-list li {display:flex;align-items:baseline;gap:12px;padding:11px 0;border-bottom:1px solid #edf1f5;color:var(--ink);font-size:14px;font-weight:550;}
.toc-list li:last-child {border-bottom:0;}
.toc-number {color:#8192a3;font-size:12px;font-weight:650;font-variant-numeric:tabular-nums;}
.stTabs [data-baseweb="tab-list"] {gap:clamp(4px,1.2vw,16px);background:#fff;border:1px solid var(--line);border-radius:12px;padding:4px 10px;overflow-x:auto;}
.stTabs [data-baseweb="tab"] {height:auto;min-height:48px;padding:10px 12px;font-weight:650;white-space:nowrap;color:var(--muted);}
.stTabs [data-baseweb="tab"][aria-selected="true"] {color:var(--teal);}
.stTabs [data-baseweb="tab-highlight"] {background:var(--teal);}
.stTabs [data-baseweb="tab-border"] {background:transparent;}
.stTabs [data-baseweb="tab-panel"] {padding-top:1.3rem;}
.sidebar-meta {font-size:12px;color:var(--muted);line-height:1.7;}
.sidebar-meta strong {color:var(--ink);}
.hero {position:relative;overflow:hidden;background:linear-gradient(117deg,#122b45 0%,#16455a 64%,#08776f 100%);border-radius:18px;padding:clamp(24px,4vw,44px);color:#fff;box-shadow:0 12px 32px #172e4514;}
.hero:after {content:"";position:absolute;width:290px;height:290px;border:1px solid #ffffff26;border-radius:50%;right:-100px;top:-140px;box-shadow:0 0 0 36px #ffffff09,0 0 0 76px #ffffff06;pointer-events:none;}
.hero-content {position:relative;z-index:1;max-width:960px;}
.hero-kicker {font-size:11px;letter-spacing:.14em;font-weight:750;color:#a9e7dc;margin-bottom:14px;}
.hero h1 {color:#fff!important;font-size:clamp(1.85rem,3.2vw,2.8rem)!important;margin:0 0 12px!important;padding:0!important;line-height:1.16!important;}
.hero p {color:#e3edf3;margin:0;font-size:clamp(.91rem,1.35vw,1.05rem);line-height:1.65;max-width:850px;}
.hero-meta {display:flex;flex-wrap:wrap;gap:8px;margin-top:22px;}
.hero-meta span {border:1px solid #ffffff35;border-radius:999px;padding:6px 11px;font-size:12px;color:#e5f6f3;background:#ffffff0b;}
.section-label {font-size:11px;text-transform:uppercase;letter-spacing:.13em;color:var(--teal);font-weight:750;margin:0;}
[data-testid="stMetric"] {border:1px solid var(--line);background:#fff;border-radius:13px;padding:17px 18px;min-height:108px;box-shadow:0 3px 12px #172e4506;}
[data-testid="stMetricLabel"] p {color:var(--muted);font-size:.86rem;font-weight:650;white-space:normal;}
[data-testid="stMetricValue"] {color:var(--ink);font-size:clamp(1.2rem,2vw,1.85rem);font-weight:780;letter-spacing:-.055em;}
[data-testid="stMetricValue"] > div {white-space:normal;overflow-wrap:anywhere;}
[data-testid="stPlotlyChart"] {background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px;box-shadow:0 3px 12px #172e4505;}
[data-testid="stExpander"] details {border:1px solid var(--line);background:#fff;border-radius:12px;}
[data-testid="stExpander"] summary {padding:13px 16px;}
[data-testid="stAlert"] {border-radius:12px;}
[data-testid="stCaptionContainer"] {color:var(--muted);}
hr {border-color:var(--line)!important;}
@media(max-width:700px) {
 [data-testid="stMainBlockContainer"], .block-container {padding-top:4.65rem!important;padding-left:1rem!important;padding-right:1rem!important;}
 .hero {border-radius:14px;} .hero h1 {font-size:1.85rem!important;}
 [data-testid="stMetricValue"] {font-size:1.5rem;}
}
.study-card {height:100%;background:#fff;border:1px solid var(--line);border-radius:13px;padding:18px 19px;}
.study-card h3 {margin:5px 0 8px!important;padding:0!important;font-size:1.12rem!important;}
.study-card p {font-size:.9rem;line-height:1.55;margin:0;color:var(--muted);}
.study-card .eyebrow {color:var(--teal);font-size:11px;font-weight:750;letter-spacing:.1em;text-transform:uppercase;}
.research-question {background:#fff;border-left:4px solid var(--teal);border-radius:8px;padding:16px 20px;margin:4px 0;}
.research-question strong {font-size:1.18rem;color:var(--ink);}
.research-question p {margin:5px 0 0;color:var(--muted);}
[data-testid="stTable"] {background:#fff;border:1px solid var(--line);border-radius:12px;overflow:auto;}
[data-testid="stTable"] table {font-size:.85rem;width:100%;}
</style>
""", unsafe_allow_html=True)


def br(value: float, digits: int = 2) -> str:
    """Formata valores para leitura em português."""
    return f"{value:,.{digits}f}".replace(",", "§").replace(".", ",").replace("§", ".")


@st.cache_data(show_spinner=False)
def carregar():
    return read_bundle()


try:
    data = carregar()
except (FileNotFoundError, KeyError, ValueError) as exc:
    st.error("Não foi possível ler os arquivos da pasta dados/.")
    st.exception(exc)
    st.stop()

original = data["resultado_historico"]
analise = data["resultado_extensao"]
escrita = analise["insercoes"]
meta = data["metadados"]
faixas = [0.1, 1.0, 10.0, 50.0, 100.0]
faixa_label = lambda v: f"{br(v, 0) if v.is_integer() else br(v, 1)}%"

SECOES = ["Contextualização", "Desenho experimental", "Resultados", "Impacto prático", "Conclusão"]
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">Ix</div><div>'
        '<div class="brand-title">IndexSQL</div>'
        '<div class="brand-sub">PUC MINAS · LABORATÓRIO 05</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="nav-heading">SUMÁRIO</div>', unsafe_allow_html=True)
    itens = "".join(
        f'<li><span class="toc-number">{i:02d}</span><span>{nome}</span></li>'
        for i, nome in enumerate(SECOES, start=1)
    )
    st.markdown(f'<ol class="toc-list">{itens}</ol>', unsafe_allow_html=True)
    st.divider()
    st.markdown(
        '<div class="sidebar-meta"><strong>Sobre o estudo</strong><br>'
        'Laboratório de Experimentação de Software<br>Prof. Danilo Maia<br><br>'
        'SQLite 3.46.1 · Linux<br>'
        '21 e 28 de novembro de 2026<br>'
        'Dados sintéticos · resultados locais</div>',
        unsafe_allow_html=True,
    )
    st.markdown("[Código e dados do estudo ↗](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/tree/Laboratorio-5/lab05)")

st.markdown(
    '<div class="hero"><div class="hero-content">'
    '<div class="hero-kicker">PUC MINAS / LABORATÓRIO 05 · EXPERIMENTAÇÃO DE SOFTWARE</div>'
    '<h1>Quando vale a pena criar um índice no SQLite?</h1>'
    '<p>Uma análise experimental sobre o desempenho de consultas, o custo de inserções '
    'e o armazenamento em tabelas de 60 mil registros.</p>'
    '<div class="hero-meta"><span>SQLite 3.46.1</span>'
    '<span>60 mil registros por tabela</span><span>10 sessões por campanha</span></div>'
    '</div></div>',
    unsafe_allow_html=True,
)

paginas = st.tabs([f"{i} · {nome}" for i, nome in enumerate(SECOES, start=1)])

with paginas[0]:
    st.subheader("Por que investigar o SQLite?")
    st.write("O SQLite é um motor SQL embarcado: uma biblioteca que lê e grava diretamente em arquivos locais, sem precisar de um servidor de banco separado.")
    a, b, c = st.columns(3)
    with a:
        st.markdown(
            '<div class="study-card"><div class="eyebrow">01 · Real</div>'
            '<h3>Software em funcionamento</h3><p>Motor SQL transacional, de domínio público, com documentação e suporte oficiais.</p></div>',
            unsafe_allow_html=True,
        )
    with b:
        st.markdown(
            '<div class="study-card"><div class="eyebrow">02 · Em operação</div>'
            '<h3>Projeto mantido</h3><p>Presente em Android, iOS, Windows e navegadores. Release 3.54.1 publicado em 16/10/2026.</p></div>',
            unsafe_allow_html=True,
        )
    with c:
        st.markdown(
            '<div class="study-card"><div class="eyebrow">03 · Alto impacto</div>'
            '<h3>Mais de 1 trilhão</h3><p>Estimativa do projeto para bancos SQLite ativos, não número de usuários ou empresas.</p></div>',
            unsafe_allow_html=True,
        )
    st.caption("Fontes oficiais (consulta em 29/11/2026): [Sobre o SQLite](https://www.sqlite.org/about.html) · [Adoção](https://www.sqlite.org/mostdeployed.html) · [Histórico de versões](https://www.sqlite.org/changes.html).")
    st.markdown("#### O problema de engenharia")
    st.markdown("Um índice secundário facilita localizar registros, mas exige espaço e manutenção durante a escrita. Criar índices sem avaliar a carga pode trocar um ganho de leitura por outro custo.")
    st.markdown(
        '<div class="research-question"><div class="section-label">Pergunta central</div>'
        '<strong>Em quais condições a indexação secundária no SQLite compensa seus custos?</strong>'
        '<p>Perspectiva do desenvolvedor que precisa decidir como estruturar o banco de uma aplicação.</p></div>',
        unsafe_allow_html=True,
    )
    st.caption("Abordagem: experimento controlado com o SQLite real em execução local. A versão 3.46.1 era a disponível no ambiente de coleta; não é a versão mais recente. O estudo não mede clientes em produção.")
    with st.expander("Cinco perguntas de pesquisa"):
        st.markdown(
            "**RQ1.** A busca por uma chave é mais rápida com índice?  \n"
            "**RQ2.** Como a parcela consultada altera esse efeito?  \n"
            "**RQ3.** Qual o custo nas inserções?  \n"
            "**RQ4.** Quanto espaço adicional o índice ocupa?  \n"
            "**RQ5.** Como o plano SQL muda?"
        )

with paginas[1]:
    st.subheader("Como isolamos o efeito do índice?")
    st.write("Duas tabelas com os mesmos 60 mil registros sintéticos, comparadas em pares. Alteramos a presença do índice secundário e, na segunda campanha, a parcela consultada.")
    a, b = st.columns(2)
    with a:
        st.markdown(
            '<div class="study-card"><div class="eyebrow">Tratamento A</div>'
            '<h3>Sem índice secundário</h3><p>Tabela de referência: busca pela coluna chave sem índice adicional.</p></div>',
            unsafe_allow_html=True,
        )
    with b:
        st.markdown(
            '<div class="study-card"><div class="eyebrow">Tratamento B</div>'
            '<h3>Com índice secundário</h3><p>Mesmos dados e consulta lógica; índice criado sobre a coluna chave.</p></div>',
            unsafe_allow_html=True,
        )
    st.markdown("**Controle:** mesma máquina, dados, chaves e SQL lógico dentro de cada comparação; ordem dos tratamentos alternada e resultados SQL validados na extensão.")
    a, b, c = st.columns(3)
    a.metric("Sessões por campanha", "10")
    b.metric("Busca pontual", "8.000 consultas")
    c.metric("Inserções", "12.000 por tratamento")
    st.caption("21/11: busca pontual (80 pares de blocos). 28/11: intervalos (5 faixas, 60 pares por faixa) e inserções (80 pares de lotes de 150 + COMMIT). Campanhas distintas; não comparar seus tempos absolutos como uma única execução.")
    st.markdown("#### Classificação da pesquisa")
    st.table(pd.DataFrame([
        ("Natureza", "Aplicada", "Decisão concreta de projeto."),
        ("Objetivos", "Explicativa", "Manipula a indexação e observa seu efeito."),
        ("Abordagem", "Quantitativa", "Mede tempos e espaço numericamente."),
        ("Procedimentos", "Experimental em laboratório", "Executa o motor real com dois tratamentos."),
        ("Tempo", "Transversal com medidas repetidas", "Duas campanhas locais, com repetições por sessão."),
        ("Controle", "Controlado e pareado", "Mesmos dados, consultas e ambiente; ordem alternada."),
        ("Nível de evidência", "Experimental local", "Um host e dados sintéticos; generalização restrita."),
    ], columns=["Categoria", "Classificação", "Justificativa"]))
    st.markdown("**GQM:** objetivo de avaliar a indexação sob a perspectiva do desenvolvedor, desdobrado em cinco perguntas com métricas de latência, espaço e plano SQL.")
    with st.expander("GQM · objetivo, perguntas e métricas"):
        st.markdown("**Objetivo (Goal):** analisar a indexação secundária no SQLite para avaliar latência de consultas e inserções, plano de execução e armazenamento, do ponto de vista do desenvolvedor, em experimento controlado local com dados sintéticos.")
        st.table(pd.DataFrame([
            ("RQ1 · Busca pontual", "ms/consulta; mediana; razão sem/com; teste dos sinais"),
            ("RQ2 · Intervalos", "ms/consulta em 5 faixas; razão sem/com; IC"),
            ("RQ3 · Inserções", "ms/lote de 150; sobrecusto percentual"),
            ("RQ4 · Armazenamento", "Variação de páginas × tamanho da página; KiB"),
            ("RQ5 · Plano SQL", "EXPLAIN QUERY PLAN; SCAN/SEARCH"),
        ], columns=["Pergunta", "Métricas"]))
    with st.expander("Hipóteses, variáveis e escalas"):
        st.markdown(
            "**Hipóteses:** o índice reduz a latência pontual e de intervalos pequenos; a vantagem diminui com intervalos amplos. Espera-se aumento de custo de inserção e espaço e mudança do plano SQL.  \n"
            "**H0 (leituras):** mediana da diferença sem índice − com índice entre sessões ≤ 0; **H1:** > 0. Para escrita, testa-se o sentido inverso (com índice − sem índice > 0).  \n"
            "**Variáveis independentes:** presença do índice e seletividade. **Dependentes:** latência, aceleração, sobrecusto, espaço e plano de execução.  \n"
            "**Entidades e atributos:** motor e tabelas; latência externa, índice e plano internos, espaço como recurso.  \n"
            "**Escalas:** razão para duração, contagem, bytes e aceleração; nominal para tratamento e plano SQL. Medianas e razões são adequadas às medidas de duração."
        )
    with st.expander("Instrumentação, protocolo e análise estatística"):
        st.markdown(
            "- SQLite 3.46.1, Python 3.13.5, Linux x86_64; relógio monotônico time.perf_counter_ns().\n"
            "- Busca pontual: chave = ?. Intervalos: BETWEEN e SUM(LENGTH(valor)), para reduzir transferência de linhas ao Python. Inserções: BEGIN IMMEDIATE, 150 INSERTs e COMMIT; cópia nova por sessão.\n"
            "- Cada sessão é resumida pela mediana de blocos; teste exato unilateral dos sinais, α = 0,05, e IC bootstrap de 95% com 20 mil reamostragens por sessão.\n"
            "- Testes por faixa exploratórios sem correção por multiplicidade; sessões consecutivas podem ser dependentes.\n"
            "- Sem dados pessoais, serviços externos ou testes de carga de terceiros. Benchmark no ambiente computacional de apoio; o painel só visualiza arquivos versionados."
        )
    st.markdown("**Dos laboratórios anteriores:** desenho por tratamentos, instrumentação e dados versionados, teste de hipótese e dashboard (Lab04). Neste laboratório, ampliamos a análise para seletividade, escrita e armazenamento.")
    with st.expander("Conceitos reaproveitados e contribuições novas"):
        st.markdown(
            "**Reaproveitado:** instrumentação e versionamento de dados dos laboratórios anteriores; do Lab04, seleção e aplicação de teste de hipótese e dashboard. O desenho por tratamentos retoma a abordagem praticada no Lab02.  \n"
            "**Novo no Lab05:** motor de banco real, comparação de cinco faixas de seletividade, custo de escrita transacional e armazenamento, e simulador de decisão.  \n"
            "O relatório descreve organização de issues por sprint; a comprovação do Projects/WIP e a validação individual das contribuições permanecem pendentes."
        )
    st.caption("[Relatório, scripts e protocolo completo do grupo](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/tree/Laboratorio-5/lab05)")

with paginas[2]:
    st.subheader("O índice acelera leituras, mas nem sempre compensa")
    a, b, c, d = st.columns(4)
    a.metric("RQ1 · Busca pontual", f'{br(original["aceleracao_razao_de_medianas_blocos"], 0)}×')
    a.caption("Aceleração com índice")
    amplo = scenario(analise, 100.0)
    b.metric("RQ2 · Faixa de 100%", f'{br(1/amplo["razao_mediana_blocos"], 1)}×')
    b.caption("Mais lenta com índice")
    c.metric("RQ3 · Inserções", f'+{br(escrita["sobrecusto_pct"], 1)}%')
    c.caption("Tempo por lote de 150")
    adicional_kib = meta["metadados_base"]["extra_index_bytes"] / 1024
    d.metric("RQ4 · Espaço", f"+{br(adicional_kib, 0)} KiB")
    d.caption("Índice na base inicial")
    st.markdown("#### RQ2 · Como o efeito muda com a seletividade?")
    st.plotly_chart(range_tradeoff(analise), use_container_width=True, key="visao_tradeoff")
    st.caption("Razão sem índice ÷ com índice: acima de 1× favorece o índice; abaixo de 1× favorece a varredura. Eixo logarítmico; barras mostram IC bootstrap local de 95% por sessão.")
    st.markdown("**0,1% e 1%:** ganho expressivo. **10%:** diferença descritiva de cerca de 2%, sem evidência suficiente de superioridade no teste unilateral (p = 0,0547). **50% e 100%:** índice mais lento nas medições. O limiar exato não foi medido.")
    st.markdown("#### Evidência estatística")
    lo, hi = original["ic95_bootstrap_percentil_aceleracao_razao_medianas_sessoes_x"]
    st.markdown(
        f"**RQ1:** {original['n_sessoes_positivas']}/10 sessões favoreceram o índice; "
        f"p = {br(original['p_valor_unilateral'], 6)}; IC 95% da razão entre medianas de sessão: {br(lo, 1)}×–{br(hi, 1)}×.  \n"
        f"**RQ3:** {escrita['sessoes_favoraveis']}/10 sessões tiveram inserções mais lentas com índice; "
        f"p = {br(escrita['p_unilateral'], 6)}. "
        "Resultados restritos à coleta local; p-valores de faixas são exploratórios."
    )
    st.markdown("#### RQ5 · Por que isso acontece?")
    a, b = st.columns(2)
    with a:
        st.caption("Sem índice")
        st.code("SCAN pedidos_sem", language="text")
    with b:
        st.caption("Com índice")
        st.code("SEARCH pedidos_com USING INDEX idx_chave_pedidos_com (chave=?)", language="text")
    st.caption("Plano observado na busca pontual. Em intervalos amplos, acessar muitas entradas do índice e da tabela pode custar mais que uma varredura direta.")
    with st.expander("Explorar RQ1 e RQ2 · tempos e sessões"):
        st.subheader("Explore os experimentos de leitura")
        tipo = st.radio(
            "Escolha o experimento:",
            ["Busca por uma chave", "Consulta por intervalo"],
            horizontal=True,
            label_visibility="visible",
        )
        if tipo == "Busca por uma chave":
            st.markdown(
                "Pedimos ao SQLite o valor associado a **uma chave**. "
                "Sem o índice, ele percorre a tabela; com o índice, localiza a chave."
            )
            a, b, c = st.columns(3)
            a.metric("Sem índice", f'{br(original["mediana_blocos_sem_indice_ms"], 3)} ms')
            b.metric("Com índice", f'{br(original["mediana_blocos_com_indice_ms"], 4)} ms')
            c.metric("Ganho medido", f'{br(original["aceleracao_razao_de_medianas_blocos"], 0)}×')
            st.success(
                "O índice foi mais rápido em todas as dez sessões da campanha original. "
                "O teste unilateral dos sinais resultou em p ≈ 0,000977."
            )
            st.plotly_chart(point_sessions(data["historico"]), use_container_width=True, key="consulta_pontual")
            with st.container():
                st.markdown("**Plano de execução observado (RQ5)**")
                st.code("SCAN pedidos_sem", language="text")
                st.code(
                    "SEARCH pedidos_com USING INDEX idx_chave_pedidos_com (chave=?)",
                    language="text",
                )
                st.caption("Evidência de que o SQLite utilizou estratégias diferentes de acesso.")
        else:
            st.markdown(
                "Agora buscamos **uma faixa de chaves**. Quanto maior a porcentagem da tabela, "
                "menor tende a ser a vantagem de um índice secundário neste experimento."
            )
            percentual = st.select_slider(
                "Quanto da tabela a consulta alcança?",
                options=faixas,
                value=1.0,
                format_func=faixa_label,
            )
            resultado = scenario(analise, percentual)
            a, b, c = st.columns(3)
            a.metric("Sem índice", f'{br(resultado["sem_indice_mediana_ms"], 3)} ms')
            b.metric("Com índice", f'{br(resultado["com_indice_mediana_ms"], 3)} ms')
            ganho = resultado["razao_mediana_blocos"]
            if ganho >= 1.2:
                efeito = f"{br(ganho, 1)}× mais rápido"
                st.success(f"**Nesta faixa ({faixa_label(percentual)}), o índice ajudou.**")
            elif ganho <= 0.9:
                efeito = f"{br(1/ganho, 1)}× mais lento"
                st.warning(f"**Nesta faixa ({faixa_label(percentual)}), o índice atrapalhou.**")
            else:
                efeito = "Diferença pequena"
                st.info("**Nesta faixa, os dois tempos medidos ficaram muito próximos.**")
            c.metric("Resultado com índice", efeito)
            st.plotly_chart(range_pair(analise, percentual), use_container_width=True, key="consulta_intervalo")
            st.caption(
                f"A faixa representa {resultado['linhas_intervalo']:,} chaves, "
                "com agregação executada pelo SQL. "
                "Cada campanha usa comparações entre sessões, não observações independentes "
                "de cada linha retornada."
            )
            with st.container():
                st.markdown("**Todas as faixas e teste estatístico**")
                tabela = pd.DataFrame(analise["intervalos"])[[
                    "seletividade_pct", "linhas_intervalo", "sem_indice_mediana_ms",
                    "com_indice_mediana_ms", "razao_mediana_blocos", "p_unilateral"
                ]]
                st.dataframe(tabela, hide_index=True, use_container_width=True)
                st.caption(
                    "Testes unilaterais exploratórios, sem ajuste por comparações múltiplas. "
                    "Um p-valor acima de 0,05 não demonstra igualdade dos tratamentos."
                )
    with st.expander("Explorar RQ3 e RQ4 · inserções e armazenamento"):
        st.subheader("Inserções e armazenamento")
        st.markdown(
            "Ao inserir novos registros, o SQLite precisa manter a estrutura do índice. "
            "O arquivo do banco também ocupa mais espaço."
        )
        x, y, z = st.columns(3)
        x.metric("150 inserções sem índice", f'{br(escrita["sem_indice_mediana_lote_ms"], 3)} ms')
        y.metric("150 inserções com índice", f'{br(escrita["com_indice_mediana_lote_ms"], 3)} ms')
        z.metric("Custo adicional do lote", f'+{br(escrita["sobrecusto_pct"], 1)}%')
        st.plotly_chart(write_sessions(data["extensao"]), use_container_width=True, key="custo_insercoes")
        st.caption(
            "Cada ponto representa a mediana de oito lotes por sessão; "
            "cada lote contém 150 INSERTs e COMMIT. Não é tempo por registro individual."
        )
        st.divider()
        st.markdown("#### Espaço ocupado em disco")
        tamanho = meta["metadados_base"]["pages_before"] * meta["metadados_base"]["page_size_bytes"] / 1024
        adicional = meta["metadados_base"]["extra_index_bytes"] / 1024
        st.metric("Espaço adicional do índice", f"+{br(adicional, 0)} KiB")
        st.plotly_chart(storage_chart(tamanho, adicional), use_container_width=True, key="custo_espaco")
        st.info(
            "O aumento foi observado ao criar o índice na base inicial. "
            "Ele não representa uma regra de crescimento para todo tamanho de banco."
        )

with paginas[3]:
    st.subheader("O que isso significa para quem usa o SQLite?")
    st.markdown("A mesma decisão de indexação pode ter consequências diferentes em aplicações embarcadas, como cadastros locais e relatórios. O volume abaixo é hipotético, não uma medição de tráfego real.")
    a, b = st.columns(2)
    seletivo = calc_custo(analise, 1.0, 10000, 3000)
    amplo = calc_custo(analise, 100.0, 10000, 3000)
    with a:
        st.metric("Busca seletiva · 1% da tabela", f"{br(seletivo['saldo_ms']/1000, 1)} s/dia")
        st.caption("Economia estimada: 10 mil consultas e 3 mil registros inseridos por dia.")
    with b:
        st.metric("Relatório amplo · 100% da tabela", f"{br(amplo['saldo_ms']/1000, 1)} s/dia")
        st.caption("Saldo negativo: mesmo volume, maior parcela consultada.")
    st.caption("Tempo acumulado estimado de operações SQL, não tempo de espera de usuários, CPU economizada ou SLA. Não multiplicamos esse ganho pelo número global de bancos SQLite.")
    st.markdown("#### Simulador de custo-benefício")
    st.markdown(
        "Este **simulador didático** usa os tempos medidos para ilustrar o equilíbrio "
        "entre economia nas consultas e custo nas inserções."
    )
    a, b, c = st.columns(3)
    with a:
        percentual = st.selectbox(
            "Parcela da tabela consultada",
            options=faixas,
            index=1,
            format_func=faixa_label,
        )
    with b:
        leituras = st.number_input(
            "Consultas por dia", min_value=0, max_value=10_000_000,
            value=10_000, step=1000,
        )
    with c:
        insercoes = st.number_input(
            "Registros inseridos por dia", min_value=0, max_value=10_000_000,
            value=3000, step=500,
        )
    simulacao = calc_custo(analise, percentual, int(leituras), int(insercoes))
    if simulacao["saldo_ms"] > 0:
        st.success(
            "**Neste cenário simplificado, manter o índice economizaria tempo.** "
            "Isso não constitui recomendação para um sistema real."
        )
    elif simulacao["saldo_ms"] < 0:
        st.warning(
            "**Neste cenário simplificado, manter o índice custaria mais tempo.** "
            "Isso não constitui recomendação para um sistema real."
        )
    else:
        st.info("**Neste cenário simplificado, os tempos estimados se equilibram.**")
    a, b, c = st.columns(3)
    a.metric("Saldo das consultas", f'{br(simulacao["ganho_leituras_ms"]/1000)} s')
    b.metric("Custo extra das inserções", f'{br(simulacao["custo_escritas_ms"]/1000)} s')
    c.metric("Saldo estimado", f'{br(simulacao["saldo_ms"]/1000)} s')
    st.plotly_chart(break_even_plot(simulacao), use_container_width=True, key="simulador_saldo")
    st.info(
        "É uma **projeção linear hipotética**, não previsão de produção: não considera "
        "tempo de criação do índice, concorrência, padrões reais de consulta, "
        "cache ou capacidade de hardware."
    )
    with st.expander("Como calculamos o impacto?"):
        st.code("saldo = leituras × (tempo_sem − tempo_com) − inserções × (lote_com − lote_sem) / 150", language="text")
        st.caption("Tempos em ms; dividimos o saldo por 1.000 para obter segundos. Utilizamos apenas os dados da campanha de 28/11. O custo por inserção é derivado do lote, não medido isoladamente.")
    st.markdown("**Recomendação para empresas:** identificar consultas críticas e frequência de leitura/escrita, medir seletividade em dados representativos, verificar o plano SQL e repetir o benchmark antes de adotar o índice.")

with paginas[4]:
    st.subheader("Conclusão · indexação é uma decisão de custo-benefício")
    st.markdown(
        '<div class="research-question"><div class="section-label">Resposta à pergunta de pesquisa</div>'
        '<strong>O índice compensa sobretudo em buscas seletivas; consultas amplas podem perder desempenho.</strong>'
        '<p>O ganho deve ser avaliado junto com o custo de escrita e armazenamento, no perfil de uso da aplicação.</p></div>',
        unsafe_allow_html=True,
    )
    st.table(pd.DataFrame([
        ("RQ1 · Busca pontual", "≈ 331× mais rápida com índice."),
        ("RQ2 · Seletividade", "Ganho em 0,1% e 1%; 10% inconclusivo no teste; 50% e 100% mais lentos."),
        ("RQ3 · Inserções", "+12,4% no tempo mediano de lotes."),
        ("RQ4 · Armazenamento", "+644 KiB na base inicial."),
        ("RQ5 · Plano SQL", "SCAN → SEARCH USING INDEX na busca pontual."),
    ], columns=["Pergunta", "Resposta observada"]))
    st.markdown("#### Ameaças à validade e mitigação")
    st.table(pd.DataFrame([
        ("Conclusão", "10 sessões consecutivas; dependência e testes múltiplos.", "Inferência por sessão, teste dos sinais e bootstrap; sem correção de multiplicidade."),
        ("Interna", "Cache, carga da CPU e ordem dos tratamentos.", "Mesmos dados e ambiente, ordem alternada; ruído residual possível."),
        ("Construto", "SQL agregado, overhead Python e COMMIT não representam todas as operações.", "Medidas definidas por consulta/lote, planos SQL e validação dos resultados."),
        ("Externa", "Uma máquina, uma versão, dados sintéticos, sem concorrência real.", "Escopo explicitado; repetir em hardware, dados e cargas representativas."),
    ], columns=["Tipo", "Ameaça", "Mitigação e limite"]))
    st.markdown("**O que não podemos afirmar:** que todo índice acelera qualquer banco, que 10% é um limiar universal ou que os números representam sistemas em produção. Não medimos UPDATE/DELETE, concorrência ou tempo de criação do índice.")
    st.markdown("**Próximos passos:** testar diferentes volumes, índices compostos, operações de escrita e versões do SQLite em cargas representativas.")
    with st.expander("Dados brutos para download"):
        for nome, arquivo in [
            ("Busca pontual", "medicoes_blocos.csv"),
            ("Consultas por intervalo", "medicoes_intervalos.csv"),
            ("Inserções", "medicoes_insercoes.csv"),
        ]:
            caminho: Path = ROOT / "dados" / arquivo
            st.download_button(
                f"Baixar {nome} (CSV)",
                data=caminho.read_bytes(),
                file_name=arquivo,
                mime="text/csv",
                key=f"download_{arquivo}",
            )
    st.caption(
        "Os benchmarks foram executados em ambiente computacional local de apoio. "
        "O Streamlit somente lê os dados armazenados no GitHub."
    )
    with st.expander("Referências e reprodutibilidade"):
        st.markdown(
            "- [SQLite: documentação oficial](https://www.sqlite.org/about.html)\n"
            "- [SQLite: adoção e estimativas de implantação](https://www.sqlite.org/mostdeployed.html)\n"
            "- [SQLite: histórico de releases](https://www.sqlite.org/changes.html)\n"
            "- [SQLite: EXPLAIN QUERY PLAN](https://www.sqlite.org/eqp.html)\n"
            "- [Relatório, scripts, dados e testes do grupo](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/tree/Laboratorio-5/lab05)\n"
            "- PUC Minas · Prof. Danilo Maia · Enunciado LAB05 (2026)."
        )
        st.caption("Fontes oficiais consultadas em 29/11/2026. Dados: campanhas de 21/11 e 28/11/2026.")


st.divider()
st.caption(
    "PUC Minas · Lab 05 — medição e experimentação de software · "
    "Dados sintéticos e resultados restritos ao ambiente experimental."
)

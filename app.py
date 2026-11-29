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
[data-testid="stSidebar"] [role="radiogroup"] {gap:4px;}
[data-testid="stSidebar"] [role="radiogroup"] label {box-sizing:border-box;width:100%;margin:0;padding:12px 11px;border-radius:9px;border:1px solid transparent;cursor:pointer;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#f0f5f8;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#e5f4f0;border-color:#cae7df;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {color:#09695f;font-weight:750;}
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

SECOES = ["Visão geral", "Consultas", "Custos", "Simulador", "Metodologia"]
DESCRICOES = {
    "Visão geral": ("Quando vale a pena criar um índice no SQLite?",
        "Uma análise experimental sobre o desempenho de consultas, o custo de inserções e o armazenamento em tabelas de 60 mil registros."),
    "Consultas": ("O impacto dos índices nas consultas",
        "Compare buscas por uma chave e por intervalos. Entenda como a seletividade altera o desempenho."),
    "Custos": ("O preço da indexação",
        "Além dos ganhos de leitura, avalie o custo de manter o índice nas inserções e no armazenamento."),
    "Simulador": ("Quando o índice compensa?",
        "Explore cenários hipotéticos de leitura e escrita usando as medições da campanha experimental."),
    "Metodologia": ("Como medimos os resultados",
        "Conheça o protocolo, as evidências estatísticas, as limitações e os dados brutos do laboratório."),
}

with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">Ix</div><div>'
        '<div class="brand-title">IndexSQL</div>'
        '<div class="brand-sub">PUC MINAS · LABORATÓRIO 05</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="nav-heading">SUMÁRIO</div>', unsafe_allow_html=True)
    pagina = st.radio(
        "Sumário", SECOES, index=0, key="sumario",
        format_func=lambda item: f"{SECOES.index(item)+1:02d}   {item}",
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown(
        '<div class="sidebar-meta"><strong>Sobre o estudo</strong><br>'
        'Medição e Experimentação de Software<br><br>'
        'SQLite 3.46.1 · Linux<br>'
        '21 e 28 de novembro de 2026<br>'
        'Dados sintéticos · resultados locais</div>',
        unsafe_allow_html=True,
    )
    st.markdown("[Código e dados do estudo ↗](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/tree/Laboratorio-5/lab05)")

titulo, descricao = DESCRICOES[pagina]
st.markdown(
    f'<div class="hero"><div class="hero-content">'
    f'<div class="hero-kicker">LAB 05 / {SECOES.index(pagina)+1:02d} · {pagina.upper()}</div>'
    f'<h1>{titulo}</h1><p>{descricao}</p>'
    '<div class="hero-meta"><span>SQLite 3.46.1</span>'
    '<span>60 mil registros por tabela</span><span>10 sessões por campanha</span></div>'
    '</div></div>',
    unsafe_allow_html=True,
)

if pagina == "Visão geral":
    st.markdown('<div class="section-label">Resultados principais</div>', unsafe_allow_html=True)
    st.subheader("A resposta em três resultados")
    c1, c2, c3 = st.columns(3)
    c1.metric("Busca exata", f'{br(original["aceleracao_razao_de_medianas_blocos"], 0)}× mais rápida')
    c1.caption("O índice ajudou muito ao localizar uma chave específica.")
    amplo = scenario(analise, 100.0)
    c2.metric("Consulta de 100% da tabela", f'{br(1/amplo["razao_mediana_blocos"], 1)}× mais lenta')
    c2.caption("Usar o índice não compensou para percorrer toda a faixa.")
    c3.metric("Inserções com índice", f'+{br(escrita["sobrecusto_pct"], 1)}%')
    c3.caption("A manutenção do índice aumentou o tempo dos lotes gravados.")
    st.divider()
    st.markdown("#### Qual o impacto do tamanho da consulta?")
    st.plotly_chart(range_tradeoff(analise), use_container_width=True, key="visao_tradeoff")
    st.info(
        "**Como interpretar:** acima da linha 1×, o índice foi mais rápido; "
        "abaixo dela, foi mais lento. O eixo vertical é logarítmico "
        "para mostrar diferenças muito grandes e pequenas no mesmo gráfico."
    )
    st.markdown(
        "**Conclusão do laboratório:** indexar é uma decisão de custo-benefício. "
        "Buscas seletivas ganharam desempenho, mas consultas amplas e inserções "
        "mostraram custos mensuráveis."
    )

if pagina == "Consultas":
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
        with st.expander("O que mudou no plano de execução SQL?"):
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
        with st.expander("Ver todas as faixas e o teste estatístico"):
            tabela = pd.DataFrame(analise["intervalos"])[[
                "seletividade_pct", "linhas_intervalo", "sem_indice_mediana_ms",
                "com_indice_mediana_ms", "razao_mediana_blocos", "p_unilateral"
            ]]
            st.dataframe(tabela, hide_index=True, use_container_width=True)
            st.caption(
                "Testes unilaterais exploratórios, sem ajuste por comparações múltiplas. "
                "Um p-valor acima de 0,05 não demonstra igualdade dos tratamentos."
            )

if pagina == "Custos":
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

if pagina == "Simulador":
    st.subheader("Configure seu cenário")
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
    a.metric("Economia nas consultas", f'{br(simulacao["ganho_leituras_ms"]/1000)} s')
    b.metric("Custo extra das inserções", f'{br(simulacao["custo_escritas_ms"]/1000)} s')
    c.metric("Saldo estimado", f'{br(simulacao["saldo_ms"]/1000)} s')
    st.plotly_chart(break_even_plot(simulacao), use_container_width=True, key="simulador_saldo")
    st.warning(
        "É uma **projeção linear hipotética**, não previsão de produção: não considera "
        "tempo de criação do índice, concorrência, padrões reais de consulta, "
        "cache ou capacidade de hardware."
    )

if pagina == "Metodologia":
    st.subheader("Desenho experimental")
    st.markdown(
        "Trabalhamos com o motor **SQLite 3.46.1**, duas tabelas com "
        "**60 mil registros sintéticos iguais** e uma única diferença entre os "
        "tratamentos: o índice secundário na coluna de busca."
    )
    a, b, c = st.columns(3)
    a.metric("Sessões por campanha", "10")
    b.metric("Busca pontual", "80 pares")
    c.metric("Faixas examinadas", "5")
    with st.expander("Protocolo experimental", expanded=True):
        st.markdown(
            "- **21/11/2026:** busca pontual; 80 blocos pareados e 4.000 consultas por tratamento.\n"
            "- **28/11/2026:** cinco seletividades, com seis blocos por sessão e dez sessões.\n"
            "- **Inserções:** dez sessões com oito lotes de 150 inserções por sessão, "
            "incluindo transações e COMMIT.\n"
            "- **Estatística:** medianas, teste unilateral dos sinais com sessões como unidade "
            "inferencial e intervalos bootstrap por sessão."
        )
    with st.expander("O que NÃO podemos concluir"):
        st.markdown(
            "- Que o índice sempre é melhor ou pior em qualquer SQLite.\n"
            "- Que as medições refletem sistemas ou usuários de produção.\n"
            "- Que o simulador considera todo custo de manutenção ou de criação do índice.\n"
            "- Que sessões sequenciais sejam perfeitamente independentes.\n"
            "- Que os testes exploratórios por faixa tenham correção por multiplicidade."
        )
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

st.divider()
st.caption(
    "PUC Minas · Lab 05 — medição e experimentação de software · "
    "Dados sintéticos e resultados restritos ao ambiente experimental."
)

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
    initial_sidebar_state="collapsed",
)
st.markdown("""
<style>
.block-container {max-width:1080px;padding-top:1.9rem;padding-bottom:3.3rem}
h1,h2,h3 {letter-spacing:-.025em}
[data-testid="stMetric"] {border:1px solid #e1e9ee;background:#f7fafc;border-radius:10px;padding:14px 16px}
.stTabs [data-baseweb="tab"] {font-weight:650;font-size:.96rem}
[data-testid="stSidebar"] {background:#f8fafc}
div[data-testid="stPlotlyChart"] {border:1px solid #e9eef3;border-radius:10px}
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

with st.sidebar:
    st.caption("PUC MINAS · EXPERIMENTAÇÃO DE SOFTWARE")
    st.title("Lab 5")
    st.markdown("**SQLite: custo-benefício da indexação**")
    st.divider()
    st.markdown("**Para apresentar em 10 minutos**")
    st.markdown("1. Conclusão geral\n2. Efeito nas consultas\n3. Custos do índice\n4. Simulação\n5. Método, se perguntarem")
    st.divider()
    st.caption("21/11/2026: busca pontual")
    st.caption("28/11/2026: intervalos e inserções")
    st.caption("SQLite 3.46.1 · Linux · dados sintéticos")
    st.markdown("[Código e dados do estudo](https://github.com/fesoaress/Laboratorio-Medicao-e-experimentacao/tree/Laboratorio-5/lab05)")
    st.info("Resultados pré-coletados em laboratório, sem execução de SQL na hospedagem.")

st.caption("PUC MINAS  /  LABORATÓRIO 05  /  DASHBOARD DE EXPERIMENTAÇÃO")
st.title("Quando vale a pena criar um índice no SQLite?")
st.write(
    "Comparamos consultas e inserções **com e sem índice** em tabelas de "
    "**60 mil registros sintéticos**. O resultado depende do tipo de operação."
)
paginas = st.tabs([
    "1 · Visão geral",
    "2 · Consultas",
    "3 · Custos",
    "4 · Simulador",
    "5 · Metodologia",
])

with paginas[0]:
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

with paginas[1]:
    st.subheader("O índice ajuda em quais consultas?")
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

with paginas[2]:
    st.subheader("O índice também tem custos")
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
    st.subheader("E se a aplicação tivesse outro volume de operações?")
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

with paginas[4]:
    st.subheader("Como o experimento foi realizado?")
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

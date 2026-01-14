import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Dashboard SDR",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ======================
# CABEÇALHO CORPORATIVO
# ======================
st.markdown(
    """
    <h2 style='margin-bottom:0;'>Dashboard de Performance SDR</h2>
    <p style='color:gray; margin-top:4px;'>
    Análise operacional de ligações, qualificação e envios para closer
    </p>
    <hr>
    """,
    unsafe_allow_html=True
)

arquivo = st.file_uploader("Envie o arquivo Excel", type=["xlsx", "xls"])

if arquivo:
    df = pd.read_excel(arquivo)

    # ======================
    # CONFIGURAÇÕES
    # ======================
    col_texto = [c for c in df.columns if df[c].dtype == "object"]
    col_num = [c for c in df.columns if df[c].dtype != "object"]

    with st.expander("Configuração dos dados", expanded=True):
        col_sdr = st.selectbox("Coluna do SDR", col_texto)
        col_ligacoes = st.selectbox("Coluna de Total de Ligações", col_num)
        col_sucesso = st.selectbox(
            "Coluna de Sucesso de Negócio (envio ao closer)",
            col_num
        )
        col_tempo = st.selectbox(
            "Coluna de Tempo Médio de Ligação (opcional)",
            ["Nenhuma"] + col_num
        )

    # ======================
    # FILTRO
    # ======================
    sdrs = df[col_sdr].unique().tolist()
    filtro_sdr = st.multiselect(
        "Filtrar SDR(s)",
        sdrs,
        default=sdrs
    )
    df = df[df[col_sdr].isin(filtro_sdr)]

    # ======================
    # KPIs
    # ======================
    total_ligacoes = df[col_ligacoes].sum()
    total_sucesso = df[col_sucesso].sum()

    tempo_medio = (
        df[col_tempo].mean()
        if col_tempo != "Nenhuma"
        else 0
    )

    taxa_sucesso = (
        (total_sucesso / total_ligacoes) * 100
        if total_ligacoes > 0 else 0
    )

    st.markdown("### Visão Geral")

    k1, k2, k3, k4, k5 = st.columns(5)

    k1.metric("Total de Ligações", f"{int(total_ligacoes):,}".replace(",", "."))
    k2.metric("Vendas SDR", f"{int(total_sucesso):,}".replace(",", "."))
    k3.metric("Tempo Médio (min)", round(tempo_medio, 2))
    k4.metric("Taxa de Sucesso (%)", round(taxa_sucesso, 2))
    k5.metric("Sucesso de Negócio", f"{int(total_sucesso):,}".replace(",", "."))

    st.divider()

    # ======================
    # GRÁFICOS
    # ======================
    st.markdown("### Análise Gráfica")

    col_g1, col_g2 = st.columns([1, 2])

    with col_g1:
        metrica = st.selectbox("Métrica", col_num)
        tipo_grafico = st.selectbox(
            "Tipo de gráfico",
            ["Barra (ranking)", "Barra horizontal", "Linha", "Pizza", "Dispersão"]
        )

    with col_g2:
        if tipo_grafico == "Barra (ranking)":
            fig = px.bar(
                df.sort_values(metrica, ascending=False),
                x=col_sdr,
                y=metrica,
                text_auto=True
            )

        elif tipo_grafico == "Barra horizontal":
            fig = px.bar(
                df.sort_values(metrica),
                x=metrica,
                y=col_sdr,
                orientation="h",
                text_auto=True
            )

        elif tipo_grafico == "Linha":
            fig = px.line(df, x=col_sdr, y=metrica)

        elif tipo_grafico == "Pizza":
            fig = px.pie(
                df,
                names=col_sdr,
                values=metrica,
                hole=0.5
            )

        elif tipo_grafico == "Dispersão":
            if col_tempo != "Nenhuma":
                fig = px.scatter(
                    df,
                    x=col_tempo,
                    y=metrica,
                    size=metrica,
                    hover_name=col_sdr
                )
            else:
                fig = None
                st.warning("Selecione uma coluna de tempo médio.")

        if fig:
            fig.update_layout(
                title=None,
                margin=dict(t=10, b=10),
                legend_title_text=""
            )
            st.plotly_chart(fig, use_container_width=True)

    # ======================
    # TABELA
    # ======================
    st.markdown("### Detalhamento dos Dados")
    st.dataframe(df, use_container_width=True)

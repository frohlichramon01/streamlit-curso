import pandas as pd

import streamlit as st


def calc_general_stats(df:pd.DataFrame):
    df_data = df.groupby(by="Data")[["Valor"]].sum()
    df_data["lag_1"] = df_data["Valor"].shift(1)
    df_data["Diferença Mensal Absoluta"] = df_data["Valor"] - df_data["lag_1"]
    df_data["Media 6M Diferença Mensal Absoluta"] = df_data["Diferença Mensal Absoluta"].rolling(6).mean()
    df_data["Media 12M Diferença Mensal Absoluta"] = df_data["Diferença Mensal Absoluta"].rolling(12).mean()
    df_data["Media 24M Diferença Mensal Absoluta"] = df_data["Diferença Mensal Absoluta"].rolling(24).mean()

    df_data["Diferença Mensal Relativa"] = df_data["Valor"] / df_data["lag_1"] -1

    df_data["Evolução 6M Total"] = df_data["Valor"].rolling(6).apply(lambda x: x[-1] - x[0])
    df_data["Evolução 12M Total"] = df_data["Valor"].rolling(12).apply(lambda x: x[-1] - x[0])
    df_data["Evolução 24M Total"] = df_data["Valor"].rolling(24).apply(lambda x: x[-1] - x[0])

    df_data["Evolução 6M Relativa"] = df_data["Valor"].rolling(6).apply(lambda x: x[-1] / x[0] - 1)
    df_data["Evolução 12M Relativa"] = df_data["Valor"].rolling(12).apply(lambda x: x[-1] / x[0] - 1)
    df_data["Evolução 24M Relativa"] = df_data["Valor"].rolling(24).apply(lambda x: x[-1] / x[0] - 1)

    df_data = df_data.drop("lag_1", axis=1)

    return df_data

# https://streamlit-emoji-shortcodes-streamlit-app-gwckff.streamlit.app/
st.set_page_config(page_title="Finanças", page_icon=":money_with_wings:")

st.markdown("""
# Boas vindas!
            
## Nosso app financeiro!
            
Aqui você poderá controlar suas finanças pessoais de maneira simples e eficiente.

            """)

#widget de upload de arquivo
file_upload = st.file_uploader("Faça upload do seu arquivo CSV:", type=["csv"])

#verifica se o arquivo foi carregado
if file_upload:
    #lê o arquivo CSV em um DataFrame do pandas
    df = pd.read_csv(file_upload)
    df["Data"] = pd.to_datetime(df["Data"], format="%d/%m/%Y").dt.date

    #exibe o DataFrame na aplicação Streamlit
    exp1 = st.expander("Dados brutos")
    columns_fmt = {"Valor":st.column_config.NumberColumn("Valor", format="R$ %f")}
    exp1.dataframe(df, hide_index=True, column_config=columns_fmt)


    exp2 = st.expander("Instituições")
    df_instituicao = df.pivot_table(index="Data", columns="Instituição", values="Valor")
    tab_data, tab_history, tab_share = exp2.tabs(["Dados", "Histórico", "Distribuição"])

    with tab_data:
        st.dataframe(df_instituicao)

    with tab_history:
        st.line_chart(df_instituicao)

    with tab_share:

        date = st.selectbox("Filtro Data", options=df_instituicao.index.unique())
        st.bar_chart(df_instituicao.loc[date])

    exp3 = st.expander("Estatísticas Gerais")
    df_stats = calc_general_stats(df)

    columns_config = {
        "Valor": st.column_config.NumberColumn("Valor", format="R$ %.2f"),
        "Diferença Mensal Absoluta": st.column_config.NumberColumn("Diferença Mensal Absoluta", format="R$ %.2f"),
        "Media 6M Diferença Mensal Absoluta": st.column_config.NumberColumn("Media 6M Diferença Mensal Absoluta", format="R$ %.2f"),
        "Media 12M Diferença Mensal Absoluta": st.column_config.NumberColumn("Media 12M Diferença Mensal Absoluta", format="R$ %.2f"),
        "Media 24M Diferença Mensal Absoluta": st.column_config.NumberColumn("Media 24M Diferença Mensal Absoluta", format="R$ %.2f"),
        "Evolução 6M Total":  st.column_config.NumberColumn("Evolução 6M Total", format="R$ %.2f"),
        "Evolução 12M Total":  st.column_config.NumberColumn("Evolução 12M Total", format="R$ %.2f"),
        "Evolução 24M Total":  st.column_config.NumberColumn("Evolução 24M Total", format="R$ %.2f"),
        "Diferença Mensal Relativa": st.column_config.NumberColumn("Diferença Mensal Relativa", format="percent"),
        "Evolução 6M Relativa": st.column_config.NumberColumn("Evolução 6M Relativa", format="percent"),
        "Evolução 12M Relativa": st.column_config.NumberColumn("Evolução 12M Relativa", format="percent"),
        "Evolução 24M Relativa": st.column_config.NumberColumn("Evolução 24M Relativa", format="percent")
    }

    tab_stats, tab_abs, tab_rel = exp3.tabs(tabs=["Dados", "Histórico de Evolução", "Crescimento Relativo"])

    with tab_stats:
        st.dataframe(df_stats, column_config=columns_config)

    with tab_abs:
        absolutas = ["Diferença Mensal Absoluta", 
                    "Media 6M Diferença Mensal Absoluta",
                    "Media 12M Diferença Mensal Absoluta",
                    "Media 24M Diferença Mensal Absoluta",]
        st.line_chart(df_stats[absolutas])

    with tab_rel:
        relativas = ["Diferença Mensal Relativa",
                    "Evolução 6M Relativa",
                    "Evolução 12M Relativa",
                    "Evolução 24M Relativa"]
        st.line_chart(data=df_stats[relativas])

    with st.expander("Metas"):


        col1, col2 = st.columns(2)

        data_inicio_meta = col1.date_input("Início da Meta", max_value=df_stats.index.max())
        data_filtrada = df_stats.index[df_stats.index <= data_inicio_meta][-1]
        
        custos_fixos = col1.number_input("Custos Fixos", min_value=0., format="%.2f")

        salario_bruto = col2.number_input("Salário Bruto", min_value=0., format="%.2f")
        salario_liquido = col2.number_input("Salário Líquido", min_value=0., format="%.2f")

        valor_inicio = df_stats.loc[data_inicio_meta]["Valor"]
        col1.markdown("**Patrimonio no Início da Meta**: " + f"R$ {valor_inicio:.2f}")


        col1_pot, col2_pot = st.columns(2)
        mensal = salario_liquido - custos_fixos
        anual = mensal * 12

        
        with col1_pot.container(border=True):
            st.markdown("**Potencial Arrecadação Mês**:\n\n " + f"R$ {mensal:.2f}")

        with col2_pot.container(border=True):
            st.markdown("**Potencial Arrecadação Ano**:\n\n " + f"R$ {anual:.2f}")

        with st.container(border=True):
            col1_meta, col2_meta = st.columns(2)
            with col1_meta:
                meta_estipulada = st.number_input("Meta estipulada", min_value=-9999999. , format="%.2f", value=anual)

            with col2_meta:
                patrimonio_final = meta_estipulada+valor_inicio
                st.markdown(f"Patrimônio estimado pós meta: \n\n R$ {patrimonio_final:.2f}")
import pandas as pd

import streamlit as st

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
        

import streamlit as st
import pandas as pd
from io import BytesIO
import smtplib
from email.message import EmailMessage

# ---------------------------------------------------
# FUNÇÃO DE ENVIO DE EMAIL (SEU CÓDIGO)
# ---------------------------------------------------
def enviar_email_com_anexo(email_destino, assunto, corpo, arquivo):
    msg = EmailMessage()
    msg['Subject'] = assunto
    msg['From'] = 'tuguitosmartins@gmail.com'
    msg['To'] = email_destino
    msg.set_content(corpo)

    msg.add_attachment(
        arquivo,
        maintype='application',
        subtype='octet-stream',
        filename="relatorio_reuniao.xlsx"
    )

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login('tuguitosmartins@gmail.com', 'fxaz lnme fcos ofdi')
            server.send_message(msg)
        st.success("✅ E-mail enviado com sucesso!")
    except Exception as e:
        st.error(f"❌ Erro ao enviar e-mail: {e}")


# ---------------------------------------------------
# CONFIGURAÇÃO DA PÁGINA
# ---------------------------------------------------
st.set_page_config(page_title="Registro de Irmãos - CCB", layout="centered")

background_image_url = "https://raw.githubusercontent.com/Koryu-20/Site/main/CCB.png"

st.markdown(f"""
<style>
.stApp {{
    background: url("{background_image_url}") no-repeat center top;
    background-size: 100% 100%;
    background-attachment: fixed;
}}
.block-container {{
    background-color: rgba(255,255,255,0.94);
    padding: 2rem;
    border-radius: 15px;
    max-width: 900px;
    margin: auto;
}}
</style>
""", unsafe_allow_html=True)

st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/Congregacao_Crista_no_Brasil.svg/1200px-Congregacao_Crista_no_Brasil.svg.png", width=130)
st.title("📋 Registro da Reunião")

# ---------------------------------------------------
# BANCO EM MEMÓRIA (tipo mini banco de dados)
# ---------------------------------------------------
if "registros" not in st.session_state:
    st.session_state.registros = pd.DataFrame(
        columns=["Nome", "Comum", "Idade", "Auxiliar"]
    )

# ---------------------------------------------------
# FORMULÁRIO DE CADASTRO CONTÍNUO
# ---------------------------------------------------
st.subheader("➕ Adicionar irmão")

with st.form("form_add"):
    col1, col2 = st.columns(2)

    with col1:
        nome = st.text_input("Nome do irmão")
        comum = st.text_input("Comum (Congregação)")

    with col2:
        idade = st.number_input("Idade", 0, 120, step=1)
        auxiliar = st.selectbox("É auxiliar?", ["Sim", "Não"])

    adicionar = st.form_submit_button("Adicionar ➕")

# ---------------------------------------------------
# ADICIONAR REGISTRO
# ---------------------------------------------------
if adicionar:
    if nome == "" or comum == "":
        st.warning("Preencha nome e comum.")
    else:
        novo = pd.DataFrame([[nome, comum, idade, auxiliar]],
                            columns=["Nome", "Comum", "Idade", "Auxiliar"])

        st.session_state.registros = pd.concat(
            [st.session_state.registros, novo],
            ignore_index=True
        )

        st.success("Registro adicionado!")

# ---------------------------------------------------
# MOSTRAR TABELA
# ---------------------------------------------------
st.divider()
st.subheader("📋 Registros atuais")

df = st.session_state.registros
total = len(df)

st.dataframe(df, use_container_width=True)
st.info(f"Total cadastrados: **{total}**")

# ---------------------------------------------------
# ESTATÍSTICAS AUTOMÁTICAS
# ---------------------------------------------------
if total > 0:
    criancas = len(df[df["Idade"] <= 11])
    jovens = len(df[(df["Idade"] >= 12) & (df["Idade"] <= 17)])
    adultos = len(df[(df["Idade"] >= 18) & (df["Idade"] <= 59)])
    idosos = len(df[df["Idade"] >= 60])

    st.subheader("📊 Estatísticas")
    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Crianças", criancas)
    c2.metric("Jovens", jovens)
    c3.metric("Adultos", adultos)
    c4.metric("Idosos", idosos)

# ---------------------------------------------------
# BOTÃO LIMPAR REGISTROS (extra útil 😄)
# ---------------------------------------------------
if total > 0:
    if st.button("🗑 Limpar todos os registros"):
        st.session_state.registros = pd.DataFrame(
            columns=["Nome", "Comum", "Idade", "Auxiliar"]
        )
        st.rerun()

# ---------------------------------------------------
# FINALIZAR E ENVIAR EMAIL
# ---------------------------------------------------
st.divider()
st.subheader("📧 Finalizar e enviar relatório")

if total > 0 and st.button("Enviar Excel por e-mail ✉️"):

    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name="Registros")
    output.seek(0)

    corpo = f"""
Relatório automático da reunião.

Total de irmãos: {total}
Crianças: {criancas}
Jovens: {jovens}
Adultos: {adultos}
Idosos: {idosos}
"""

    enviar_email_com_anexo(
        "tuguitosmartins@gmail.com",
        "Relatório Reunião Jovens",
        corpo,
        output.getvalue()
    )

    st.balloons()
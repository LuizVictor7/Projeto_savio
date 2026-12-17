import streamlit as st
from database import inicializar_estado
from componentes_ui import exibir_subtitulo, renderizar_sidebar
from views import tela_catalogo, tela_alunos, tela_emprestimos, tela_relatorio

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="Biblioteca Escolar PSVS",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- INICIALIZAÇÃO ---
inicializar_estado()

# --- TELA DE LOGIN ---
if not st.session_state.autenticado:
    st.title("Acesso ao Sistema - Biblioteca PSVS")
    exibir_subtitulo("Selecione o perfil para acessar a biblioteca")

    # Fora do st.form para atualizar a interface imediatamente ao trocar o perfil
    tipo_usuario = st.selectbox("Perfil de Acesso", ["Aluno", "Bibliotecario"])

    with st.form("form_login"):
        if tipo_usuario == "Aluno":
            st.info("Acesso livre para consulta do catálogo de livros. Não é necessário senha.")
            senha = ""
            btn_entrar = st.form_submit_button("Acessar Catálogo")
        else:
            senha = st.text_input("Senha de Bibliotecário", type="password")
            btn_entrar = st.form_submit_button("Entrar como administrador da Biblioteca")

        if btn_entrar:
            if tipo_usuario == "Aluno":
                st.session_state.autenticado = True
                st.session_state.perfil = "Aluno"
                st.rerun()
            elif tipo_usuario == "Bibliotecário":
                if senha == "psvsbibli":
                    st.session_state.autenticado = True
                    st.session_state.perfil = "Administrador"
                    st.rerun()
                else:
                    st.error("Senha de Bibliotecário incorreta.")

    st.stop()

# --- ROTEAMENTO DE TELAS ---
menu = renderizar_sidebar()

if menu == "Catálogo de Livros":
    tela_catalogo()
elif menu == "Gestão de Alunos":
    tela_alunos()
elif menu == "Empréstimos e Devoluções":
    tela_emprestimos()
elif menu == "Painel de Resumo (Relatório)":
    tela_relatorio()

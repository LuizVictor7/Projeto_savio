import streamlit as st
from database import inicializar_estado
from componentes_ui import exibir_subtitulo, renderizar_sidebar
from views import tela_catalogo, tela_alunos, tela_emprestimos, tela_relatorio

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Biblioteca Escolar PSVS", layout="wide", initial_sidebar_state="expanded")

# --- INICIALIZAÇÃO ---
inicializar_estado()

# --- TELA DE LOGIN ---
if not st.session_state.autenticado:
    st.title("Acesso ao Sistema - Biblioteca PSVS")
    exibir_subtitulo("Selecione o perfil e insira a senha")
    
    with st.form("form_login"):
        tipo_usuario = st.selectbox("Perfil de Acesso", ["Aluno", "Bibliotecario"])
        senha = st.text_input("Senha", type="password")
        btn_entrar = st.form_submit_button("Entrar")
        
        if btn_entrar:
            if tipo_usuario == "Bibliotecario":
                if senha == "psvsbibli":
                    st.session_state.autenticado = True
                    st.session_state.perfil = "Administrador"
                    st.success("Login de Administrador realizado com sucesso!")
                    st.rerun()
                else:
                    st.error("Senha de Bibliotecario incorreta.")
            elif tipo_usuario == "Aluno":
                if senha == "alunopsvs":
                    st.session_state.autenticado = True
                    st.session_state.perfil = "Aluno"
                    st.success("Login de Aluno realizado com sucesso!")
                    st.rerun()
                else:
                    st.error("Senha de Aluno incorreta.")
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
import streamlit as st
import pandas as pd
import os

ARQUIVO_LIVROS = "livros.csv"
ARQUIVO_ALUNOS = "alunos.csv"
ARQUIVO_EMPRESTIMOS = "emprestimos.csv"

def carregar_dados(caminho, colunas_padrao):
    if os.path.exists(caminho):
        try:
            return pd.read_csv(caminho)
        except Exception:
            return pd.DataFrame(colunas_padrao)
    return pd.DataFrame(colunas_padrao)

def salvar_dados(df, caminho):
    df.to_csv(caminho, index=False)

def inicializar_estado():
    if "livros" not in st.session_state:
        st.session_state.livros = carregar_dados(ARQUIVO_LIVROS, [
            {"id": 1, "titulo": "Dom Casmurro", "autor": "Machado de Assis", "genero": "Romance", "estoque": 3},
            {"id": 2, "titulo": "O Pequeno Príncipe", "autor": "Antoine de Saint-Exupéry", "genero": "Infantil", "estoque": 1},
            {"id": 3, "titulo": "1984", "autor": "George Orwell", "genero": "Ficção Científica", "estoque": 2}
        ])

    if "alunos" not in st.session_state:
        st.session_state.alunos = carregar_dados(ARQUIVO_ALUNOS, [
            {"id": 101, "nome": "Ana Souza", "livros_com_aluno": 0, "multa_pendente": 0.0},
            {"id": 102, "nome": "Carlos Silva", "livros_com_aluno": 0, "multa_pendente": 5.0}
        ])

    if "emprestimos" not in st.session_state:
        st.session_state.emprestimos = carregar_dados(ARQUIVO_EMPRESTIMOS, [])


    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False
    if "perfil" not in st.session_state:
        st.session_state.perfil = None
import os
import pandas as pd
import streamlit as st

ARQUIVO_LIVROS = "livros.csv"
ARQUIVO_ALUNOS = "alunos.csv"
ARQUIVO_EMPRESTIMOS = "emprestimos.csv"

COLUNAS_LIVROS = ["id", "titulo", "autor", "genero", "estoque"]
COLUNAS_ALUNOS = ["id", "nome", "livros_com_aluno", "multa_pendente"]
COLUNAS_EMPRESTIMOS = [
    "id_emp",
    "aluno_id",
    "aluno_nome",
    "livro_id",
    "livro_titulo",
    "data_emprestimo",
    "data_devolucao_estimada",
    "status",
    "multa_gerada",
]


def _preparar_df(df, colunas, ints=(), floats=()):
    for col in colunas:
        if col not in df.columns:
            if col in floats:
                df[col] = 0.0
            elif col in ints:
                df[col] = 0
            else:
                df[col] = ""

    for col in ints:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    for col in floats:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0).astype(float)

    return df[colunas]


def carregar_dados(caminho, padrao_registros, colunas, ints=(), floats=()):
    if os.path.exists(caminho):
        try:
            df = pd.read_csv(caminho)
            return _preparar_df(df, colunas, ints, floats)
        except Exception:
            pass
    return _preparar_df(pd.DataFrame(padrao_registros), colunas, ints, floats)


def salvar_dados(df, caminho):
    df.to_csv(caminho, index=False)


def inicializar_estado():
    if "livros" not in st.session_state:
        st.session_state.livros = carregar_dados(
            ARQUIVO_LIVROS,
            [
                {
                    "id": 1,
                    "titulo": "Dom Casmurro",
                    "autor": "Machado de Assis",
                    "genero": "Romance",
                    "estoque": 3,
                },
                {
                    "id": 2,
                    "titulo": "O Pequeno Príncipe",
                    "autor": "Antoine de Saint-Exupéry",
                    "genero": "Infantil",
                    "estoque": 1,
                },
                {
                    "id": 3,
                    "titulo": "1984",
                    "autor": "George Orwell",
                    "genero": "Ficção Científica",
                    "estoque": 2,
                },
            ],
            COLUNAS_LIVROS,
            ints=("id", "estoque"),
        )

    if "alunos" not in st.session_state:
        st.session_state.alunos = carregar_dados(
            ARQUIVO_ALUNOS,
            [
                {
                    "id": 101,
                    "nome": "Ana Souza",
                    "livros_com_aluno": 0,
                    "multa_pendente": 0.0,
                },
                {
                    "id": 102,
                    "nome": "Carlos Silva",
                    "livros_com_aluno": 0,
                    "multa_pendente": 5.0,
                },
            ],
            COLUNAS_ALUNOS,
            ints=("id", "livros_com_aluno"),
            floats=("multa_pendente",),
        )

    if "emprestimos" not in st.session_state:
        st.session_state.emprestimos = carregar_dados(
            ARQUIVO_EMPRESTIMOS,
            [],
            COLUNAS_EMPRESTIMOS,
            ints=("id_emp", "aluno_id", "livro_id"),
            floats=("multa_gerada",),
        )

    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False
    if "perfil" not in st.session_state:
        st.session_state.perfil = None

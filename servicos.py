from datetime import date
import pandas as pd
import streamlit as st
from database import (
    ARQUIVO_ALUNOS,
    ARQUIVO_EMPRESTIMOS,
    ARQUIVO_LIVROS,
    salvar_dados,
)


def cadastrar_livro(titulo, autor, genero, estoque):
    titulo = str(titulo).strip()
    autor = str(autor).strip()
    estoque_int = int(estoque)

    if not titulo or not autor:
        return False, "Título e autor não podem estar vazios."
    if estoque_int < 0:
        return False, "O estoque não pode ser negativo."

    df_livros = st.session_state.livros
    if not df_livros.empty and titulo.lower() in df_livros["titulo"].astype(str).str.lower().values:
        return False, f"O livro '{titulo}' já está cadastrado no sistema."

    novo_id = int(df_livros["id"].max()) + 1 if not df_livros.empty else 1
    novo_df = pd.DataFrame([
        {
            "id": novo_id,
            "titulo": titulo,
            "autor": autor,
            "genero": genero,
            "estoque": estoque_int,
        }
    ])

    st.session_state.livros = pd.concat([df_livros, novo_df], ignore_index=True)
    salvar_dados(st.session_state.livros, ARQUIVO_LIVROS)
    return True, f"Livro '{titulo}' cadastrado com sucesso!"


def excluir_livro(livro_titulo):
    df_livros = st.session_state.livros
    alvo = df_livros[df_livros["titulo"] == livro_titulo]
    if alvo.empty:
        return False, f"Livro '{livro_titulo}' não encontrado."

    livro_id = alvo.iloc[0]["id"]
    if not st.session_state.emprestimos.empty:
        ativos_livro = st.session_state.emprestimos[
            (st.session_state.emprestimos["livro_id"] == livro_id)
            & (st.session_state.emprestimos["status"] == "Ativo")
        ]
        if not ativos_livro.empty:
            return False, f"Não é possível excluir '{livro_titulo}' enquanto houver empréstimo ativo."

    st.session_state.livros = df_livros[df_livros["titulo"] != livro_titulo].reset_index(drop=True)
    salvar_dados(st.session_state.livros, ARQUIVO_LIVROS)
    return True, f"Livro '{livro_titulo}' excluído do acervo com sucesso!"


def cadastrar_aluno(nome):
    nome = str(nome).strip()
    if not nome:
        return False, "O nome do aluno não pode estar vazio."

    df_alunos = st.session_state.alunos
    if not df_alunos.empty and nome.lower() in df_alunos["nome"].astype(str).str.lower().values:
        return False, f"O aluno '{nome}' já está cadastrado."

    novo_id = int(df_alunos["id"].max()) + 1 if not df_alunos.empty else 101
    novo_df = pd.DataFrame([
        {
            "id": novo_id,
            "nome": nome,
            "livros_com_aluno": 0,
            "multa_pendente": 0.0,
        }
    ])

    st.session_state.alunos = pd.concat([df_alunos, novo_df], ignore_index=True)
    salvar_dados(st.session_state.alunos, ARQUIVO_ALUNOS)
    return True, f"Aluno '{nome}' cadastrado com sucesso!"


def realizar_emprestimo(aluno_nome, livro_titulo, data_estimada):
    df_alunos = st.session_state.alunos
    df_livros = st.session_state.livros

    filtro_aluno = df_alunos[df_alunos["nome"] == aluno_nome]
    filtro_livro = df_livros[df_livros["titulo"] == livro_titulo]

    if filtro_aluno.empty:
        return False, "Aluno não encontrado."
    if filtro_livro.empty:
        return False, "Livro não encontrado."

    idx_aluno = filtro_aluno.index[0]
    idx_livro = filtro_livro.index[0]

    estoque_atual = int(df_livros.loc[idx_livro, "estoque"])
    livros_atual = int(df_alunos.loc[idx_aluno, "livros_com_aluno"])
    multa_atual = float(df_alunos.loc[idx_aluno, "multa_pendente"])

    if estoque_atual <= 0:
        return False, "Empréstimo bloqueado: Estoque deste exemplar zerado."

    if livros_atual >= 3:
        return False, f"Empréstimo bloqueado: O estudante {aluno_nome} atingiu o limite de 3 livros."

    if multa_atual > 0:
        return (
            False,
            f"Empréstimo bloqueado: O aluno possui uma multa no valor de R$ {multa_atual:.2f}. "
            "O aluno deve pagar sua multa para poder realizar um empréstimo.",
        )

    st.session_state.livros.loc[idx_livro, "estoque"] = estoque_atual - 1
    st.session_state.alunos.loc[idx_aluno, "livros_com_aluno"] = livros_atual + 1

    novo_id_emp = (
        int(st.session_state.emprestimos["id_emp"].max()) + 1
        if not st.session_state.emprestimos.empty
        else 1
    )

    novo_emp = pd.DataFrame([
        {
            "id_emp": novo_id_emp,
            "aluno_id": int(df_alunos.loc[idx_aluno, "id"]),
            "aluno_nome": aluno_nome,
            "livro_id": int(df_livros.loc[idx_livro, "id"]),
            "livro_titulo": livro_titulo,
            "data_emprestimo": str(date.today()),
            "data_devolucao_estimada": str(data_estimada),
            "status": "Ativo",
            "multa_gerada": 0.0,
        }
    ])

    st.session_state.emprestimos = pd.concat(
        [st.session_state.emprestimos, novo_emp], ignore_index=True
    )

    salvar_dados(st.session_state.livros, ARQUIVO_LIVROS)
    salvar_dados(st.session_state.alunos, ARQUIVO_ALUNOS)
    salvar_dados(st.session_state.emprestimos, ARQUIVO_EMPRESTIMOS)

    return True, f"Empréstimo de '{livro_titulo}' para {aluno_nome} realizado com sucesso!"


def registrar_devolucao(id_emp, dias_atraso):
    df_emp = st.session_state.emprestimos
    filtro_emp = df_emp[df_emp["id_emp"] == id_emp]
    if filtro_emp.empty:
        return False, 0.0

    idx_emp = filtro_emp.index[0]
    emp = df_emp.loc[idx_emp]

    filtro_livro = st.session_state.livros[st.session_state.livros["id"] == emp["livro_id"]]
    filtro_aluno = st.session_state.alunos[st.session_state.alunos["id"] == emp["aluno_id"]]

    dias_int = max(0, int(dias_atraso))
    multa_gerada = float(dias_int * 2.50) if dias_int > 0 else 0.0

    if "multa_gerada" not in st.session_state.emprestimos.columns:
        st.session_state.emprestimos["multa_gerada"] = 0.0

    st.session_state.emprestimos.loc[idx_emp, "status"] = "Devolvido"
    st.session_state.emprestimos.loc[idx_emp, "multa_gerada"] = multa_gerada

    if not filtro_livro.empty:
        idx_livro = filtro_livro.index[0]
        st.session_state.livros.loc[idx_livro, "estoque"] = int(st.session_state.livros.loc[idx_livro, "estoque"]) + 1

    if not filtro_aluno.empty:
        idx_aluno = filtro_aluno.index[0]
        livros_atuais = int(st.session_state.alunos.loc[idx_aluno, "livros_com_aluno"])
        st.session_state.alunos.loc[idx_aluno, "livros_com_aluno"] = max(0, livros_atuais - 1)
        if multa_gerada > 0:
            st.session_state.alunos.loc[idx_aluno, "multa_pendente"] = (
                float(st.session_state.alunos.loc[idx_aluno, "multa_pendente"]) + multa_gerada
            )

    salvar_dados(st.session_state.livros, ARQUIVO_LIVROS)
    salvar_dados(st.session_state.alunos, ARQUIVO_ALUNOS)
    salvar_dados(st.session_state.emprestimos, ARQUIVO_EMPRESTIMOS)

    return True, multa_gerada


def quitar_multa_aluno(aluno_nome):
    df_alunos = st.session_state.alunos
    filtro_aluno = df_alunos[df_alunos["nome"] == aluno_nome]
    if filtro_aluno.empty:
        return False

    idx_aluno = filtro_aluno.index[0]
    st.session_state.alunos.loc[idx_aluno, "multa_pendente"] = 0.0
    salvar_dados(st.session_state.alunos, ARQUIVO_ALUNOS)
    return True

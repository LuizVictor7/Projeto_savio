import streamlit as st
import pandas as pd
from datetime import date
from database import (
    ARQUIVO_LIVROS, ARQUIVO_ALUNOS, ARQUIVO_EMPRESTIMOS,
    salvar_dados
)

def cadastrar_livro(titulo, autor, genero, estoque):
    titulo = titulo.strip()
    autor = autor.strip()
    
    if not titulo or not autor:
        return False, "Título e autor não podem estar vazios."
    if estoque < 0:
        return False, "O estoque não pode ser negativo."
    
    df_livros = st.session_state.livros
    if not df_livros.empty and titulo.lower() in df_livros["titulo"].str.lower().values:
        return False, f"O livro '{titulo}' já está cadastrado no sistema."
    
    novo_id = int(df_livros["id"].max() + 1) if not df_livros.empty else 1
    novo_df = pd.DataFrame([{"id": novo_id, "titulo": titulo, "autor": autor, "genero": genero, "estoque": estoque}])
    
    st.session_state.livros = pd.concat([df_livros, novo_df], ignore_index=True)
    salvar_dados(st.session_state.livros, ARQUIVO_LIVROS)
    return True, f"Livro '{titulo}' cadastrado com sucesso!"

def excluir_livro(livro_titulo):
    df_livros = st.session_state.livros
    st.session_state.livros = df_livros[df_livros["titulo"] != livro_titulo].reset_index(drop=True)
    salvar_dados(st.session_state.livros, ARQUIVO_LIVROS)
    return True, f"Livro '{livro_titulo}' excluído do acervo com sucesso!"

def cadastrar_aluno(nome):
    nome = nome.strip()
    if not nome:
        return False, "O nome do aluno não pode estar vazio."
    
    df_alunos = st.session_state.alunos
    if not df_alunos.empty and nome.lower() in df_alunos["nome"].str.lower().values:
        return False, f"O aluno '{nome}' já está cadastrado."
        
    novo_id = int(df_alunos["id"].max() + 1) if not df_alunos.empty else 101
    novo_df = pd.DataFrame([{"id": novo_id, "nome": nome, "livros_com_aluno": 0, "multa_pendente": 0.0}])
    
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

    # Atualiza estoque e quantidade de livros com o aluno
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
            "aluno_id": df_alunos.loc[idx_aluno, "id"],
            "aluno_nome": aluno_nome,
            "livro_id": df_livros.loc[idx_livro, "id"],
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
    emp = df_emp[df_emp["id_emp"] == id_emp].iloc[0]

    idx_emp = df_emp[df_emp["id_emp"] == id_emp].index[0]
    idx_livro = st.session_state.livros[st.session_state.livros["id"] == emp["livro_id"]].index[0]
    idx_aluno = st.session_state.alunos[st.session_state.alunos["id"] == emp["aluno_id"]].index[0]

    multa_gerada = float(dias_atraso * 2.50) if dias_atraso > 0 else 0.0

    if "multa_gerada" not in st.session_state.emprestimos.columns:
        st.session_state.emprestimos["multa_gerada"] = 0.0

    st.session_state.emprestimos.loc[idx_emp, "status"] = "Devolvido"
    st.session_state.emprestimos.loc[idx_emp, "multa_gerada"] = multa_gerada
    st.session_state.livros.loc[idx_livro, "estoque"] += 1
    st.session_state.alunos.loc[idx_aluno, "livros_com_aluno"] -= 1

    if multa_gerada > 0:
        st.session_state.alunos.loc[idx_aluno, "multa_pendente"] += multa_gerada

    salvar_dados(st.session_state.livros, ARQUIVO_LIVROS)
    salvar_dados(st.session_state.alunos, ARQUIVO_ALUNOS)
    salvar_dados(st.session_state.emprestimos, ARQUIVO_EMPRESTIMOS)

    return True, multa_gerada

def quitar_multa_aluno(aluno_nome):
    df_alunos = st.session_state.alunos
    idx_aluno = df_alunos[df_alunos["nome"] == aluno_nome].index[0]
    
    st.session_state.alunos.loc[idx_aluno, "multa_pendente"] = 0.0
    salvar_dados(st.session_state.alunos, ARQUIVO_ALUNOS)
    return True
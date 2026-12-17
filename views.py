from datetime import date, timedelta
import pandas as pd
import streamlit as st
from componentes_ui import exibir_citacao_diaria, exibir_subtitulo
from servicos import (
    cadastrar_aluno,
    cadastrar_livro,
    excluir_livro,
    quitar_multa_aluno,
    realizar_emprestimo,
    registrar_devolucao,
)


def tela_catalogo():
    st.title("Catálogo e Consulta de Livros")
    exibir_subtitulo("Gerenciamento e busca de exemplares do acervo")
    exibir_citacao_diaria()

    if st.session_state.perfil == "Administrador":
        with st.expander("Cadastrar Novo Livro", expanded=False):
            with st.form("form_livro"):
                f_titulo = st.text_input("Título da Obra")
                f_autor = st.text_input("Autor")
                f_genero = st.selectbox(
                    "Gênero",
                    [
                        "Romance",
                        "Ficção Científica",
                        "Infantil",
                        "Didático",
                        "Suspense",
                        "Biografia",
                        "Fantasia",
                        "Outros",
                    ],
                )
                f_estoque = st.number_input("Quantidade em Estoque", min_value=0, value=1, step=1)

                btn_cad = st.form_submit_button("Salvar Livro")
                if btn_cad:
                    sucesso, msg = cadastrar_livro(f_titulo, f_autor, f_genero, f_estoque)
                    if sucesso:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        st.markdown("---")

    st.subheader("Consultar / Filtrar Acervo")

    df_base = st.session_state.livros
    pesquisa_livro = st.text_input("Pesquisar por título, autor ou gênero:")

    df_exibir = df_base.copy() if not df_base.empty else pd.DataFrame()

    if not df_exibir.empty and pesquisa_livro.strip():
        termo = pesquisa_livro.strip()
        mascara = pd.Series(False, index=df_exibir.index)
        for col in ["titulo", "autor", "genero"]:
            if col in df_exibir.columns:
                mascara = mascara | df_exibir[col].astype(str).str.contains(
                    termo, case=False, na=False
                )
        df_exibir = df_exibir[mascara]

    if not df_exibir.empty:
        st.dataframe(df_exibir, use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum livro encontrado com os filtros atuais.")

    if st.session_state.perfil == "Administrador" and not df_exibir.empty:
        st.markdown("---")
        st.subheader("Excluir Livro do Acervo")
        titulos_disponiveis = df_exibir["titulo"].tolist()
        livro_para_excluir = st.selectbox("Selecione o livro para excluir", titulos_disponiveis)

        if st.button("Excluir Livro Selecionado"):
            sucesso, msg = excluir_livro(livro_para_excluir)
            if sucesso:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)


def tela_alunos():
    st.title("Gestão e Base de Alunos")
    exibir_subtitulo("Cadastro e acompanhamento dos estudantes matriculados")
    exibir_citacao_diaria()

    with st.expander("Cadastrar Novo Aluno", expanded=True):
        with st.form("form_aluno"):
            a_nome = st.text_input("Nome Completo do Aluno")
            btn_cad_a = st.form_submit_button("Cadastrar Aluno")
            if btn_cad_a:
                sucesso, msg = cadastrar_aluno(a_nome)
                if sucesso:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    st.markdown("---")
    st.subheader("Alunos Matriculados")
    pesquisa_aluno = st.text_input("Filtrar aluno por nome:")

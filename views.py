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
    generos_padrao = [
        "Romance",
        "Ficção Científica",
        "Infantil",
        "Didático",
        "Suspense",
        "Biografia",
        "Fantasia",
        "Outros",
    ]
    generos_csv = (
        df_base["genero"].dropna().astype(str).str.strip().unique().tolist()
        if not df_base.empty and "genero" in df_base.columns
        else []
    )
    lista_generos = ["Todos"] + sorted({g for g in (generos_padrao + generos_csv) if g})

    col_busca, col_genero = st.columns([2, 1])
    with col_busca:
        pesquisa_livro = st.text_input("Pesquisar por título, autor ou gênero:")
    with col_genero:
        genero_selecionado = st.selectbox("Filtrar por gênero:", lista_generos)

    df_exibir = df_base.copy() if not df_base.empty else pd.DataFrame()

    if not df_exibir.empty and genero_selecionado != "Todos" and "genero" in df_exibir.columns:
        df_exibir = df_exibir[
            df_exibir["genero"].astype(str).str.strip().str.lower() == genero_selecionado.lower()
        ]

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

    df_alunos_exibir = st.session_state.alunos
    if pesquisa_aluno and not df_alunos_exibir.empty:
        df_alunos_exibir = df_alunos_exibir[
            df_alunos_exibir["nome"].astype(str).str.contains(pesquisa_aluno, case=False, na=False)
        ]

    st.dataframe(df_alunos_exibir, use_container_width=True, hide_index=True)


def tela_emprestimos():
    st.title("Controle Operacional de Empréstimos")
    exibir_subtitulo("Controle de saídas, devoluções, multas e quitações")
    exibir_citacao_diaria()

    col_e1, col_e2 = st.columns(2)

    with col_e1:
        st.subheader("Realizar Empréstimo")
        with st.form("form_emp"):
            alunos_disponiveis = (
                st.session_state.alunos["nome"].tolist()
                if not st.session_state.alunos.empty
                else []
            )
            livros_disponiveis = (
                st.session_state.livros[st.session_state.livros["estoque"] > 0]["titulo"].tolist()
                if not st.session_state.livros.empty
                else []
            )

            sel_aluno = st.selectbox("Aluno", alunos_disponiveis)
            sel_livro = st.selectbox("Livro Disponível", livros_disponiveis)

            data_padrao = date.today() + timedelta(days=14)
            sel_data_estimada = st.date_input("Data Estimada de Devolução", value=data_padrao)

            btn_realizar = st.form_submit_button("Efetivar Empréstimo")
            if btn_realizar:
                if not alunos_disponiveis or not livros_disponiveis:
                    st.error("Certifique-se de que há alunos e livros com estoque cadastrados.")
                else:
                    sucesso, msg = realizar_emprestimo(sel_aluno, sel_livro, sel_data_estimada)
                    if sucesso:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    with col_e2:
        st.subheader("Registrar Devolução")
        ativos = (
            st.session_state.emprestimos[st.session_state.emprestimos["status"] == "Ativo"]
            if not st.session_state.emprestimos.empty
            else pd.DataFrame()
        )

        if not ativos.empty:
            if "data_devolucao_estimada" in ativos.columns:
                opcoes_emp = ativos.apply(
                    lambda x: (
                        f"ID: {x['id_emp']} | {x['aluno_nome']} - {x['livro_titulo']} "
                        f"(Devolução: {x['data_devolucao_estimada']})"
                    ),
                    axis=1,
                ).tolist()
            else:
                opcoes_emp = ativos.apply(
                    lambda x: f"ID: {x['id_emp']} | {x['aluno_nome']} - {x['livro_titulo']}",
                    axis=1,
                ).tolist()

            emp_escolhido = st.selectbox("Selecione o Empréstimo Ativo", opcoes_emp)

            with st.form("form_dev"):
                dias_atraso = st.number_input(
                    "Dias de Atraso (Multa R$ 2,50/dia)", min_value=0, value=0, step=1
                )
                btn_dev = st.form_submit_button("Confirmar Devolução")

                if btn_dev:
                    id_ext = int(emp_escolhido.split("|")[0].replace("ID:", "").strip())
                    sucesso_dev, multa = registrar_devolucao(id_ext, dias_atraso)
                    if sucesso_dev:
                        if multa > 0:
                            st.warning(
                                f"Devolução registrada com atraso! Aplicada multa de R$ {multa:.2f}."
                            )
                        else:
                            st.success("Devolução realizada pontualmente sem multas!")
                        st.rerun()
                    else:
                        st.error("Não foi possível registrar a devolução.")
        else:
            st.info("Não há empréstimos ativos para devolução no momento.")

    st.markdown("---")
    st.subheader("Quitação de Multas Pendentes")
    alunos_com_multa = (
        st.session_state.alunos[st.session_state.alunos["multa_pendente"] > 0]
        if not st.session_state.alunos.empty
        else pd.DataFrame()
    )

    if not alunos_com_multa.empty:
        with st.form("form_quitar_multa"):
            aluno_multado = st.selectbox(
                "Selecione o Aluno com Multa", alunos_com_multa["nome"].tolist()
            )
            valor_atual = float(
                alunos_com_multa[alunos_com_multa["nome"] == aluno_multado]["multa_pendente"].values[0]
            )
            st.info(f"O aluno selecionado possui uma multa pendente de: **R$ {valor_atual:.2f}**")

            btn_quitar = st.form_submit_button("Confirmar Pagamento da Multa")
            if btn_quitar:
                quitar_multa_aluno(aluno_multado)
                st.success(
                    f"Multa de {aluno_multado} quitada com sucesso! "
                    "O aluno foi desbloqueado para novos empréstimos."
                )
                st.rerun()
    else:
        st.success("Nenhum aluno possui multa pendente no momento.")

    st.markdown("---")
    st.subheader("Histórico de Empréstimos Ativos e Encerrados")
    if not st.session_state.emprestimos.empty:
        st.dataframe(st.session_state.emprestimos, use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum histórico registrado.")


def tela_relatorio():
    st.title("Painel de Relatório")
    exibir_subtitulo("Indicadores consolidados do acervo, circulação e multas")
    exibir_citacao_diaria()

    col1, col2, col3 = st.columns(3)

    total_livros = (
        int(st.session_state.livros["estoque"].sum())
        if not st.session_state.livros.empty and "estoque" in st.session_state.livros.columns
        else 0
    )
    total_alunos = len(st.session_state.alunos)

    ativos_df = (
        st.session_state.emprestimos[st.session_state.emprestimos["status"] == "Ativo"]
        if not st.session_state.emprestimos.empty and "status" in st.session_state.emprestimos.columns
        else pd.DataFrame()
    )
    total_ativos = len(ativos_df)

    receita_total = (
        float(st.session_state.alunos["multa_pendente"].sum())
        if not st.session_state.alunos.empty and "multa_pendente" in st.session_state.alunos.columns
        else 0.0
    )

    multas_registradas_emp = (
        float(st.session_state.emprestimos["multa_gerada"].fillna(0).sum())
        if not st.session_state.emprestimos.empty
        and "multa_gerada" in st.session_state.emprestimos.columns
        else 0.0
    )
    receita_acumulada = max(multas_registradas_emp, receita_total)

    with col1:
        st.metric("Total de Exemplares", total_livros)
    with col2:
        st.metric("Alunos Cadastrados", total_alunos)
    with col3:
        st.metric("Pendências Ativas", total_ativos)

    col_r1, col_r2 = st.columns(2)
    with col_r1:
        st.metric("Receita de Multas Pendentes", f"R$ {receita_total:.2f}")
    with col_r2:
        st.metric("Receita Acumulada com Multas", f"R$ {receita_acumulada:.2f}")

    st.markdown("---")
    st.subheader("Livros com Maior Volume de Empréstimos")
    if not st.session_state.emprestimos.empty and "livro_titulo" in st.session_state.emprestimos.columns:
        ranking = st.session_state.emprestimos["livro_titulo"].value_counts().reset_index()
        ranking.columns = ["Título do Livro", "Total de Empréstimos"]
        st.dataframe(ranking, use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum dado de empréstimo registrado.")

    st.subheader("Alertas de Estoque Baixo")
    if not st.session_state.livros.empty and "estoque" in st.session_state.livros.columns:
        escassez = st.session_state.livros[st.session_state.livros["estoque"] <= 1]
        if not escassez.empty:
            st.dataframe(escassez, use_container_width=True, hide_index=True)
        else:
            st.success("Nenhum livro em situação crítica de estoque no momento.")

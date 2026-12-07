from datetime import timedelta
from datetime import date

import streamlit as st
import pandas as pd
from componentes_ui import exibir_citacao_diaria, exibir_subtitulo
from servicos import (
    cadastrar_livro, excluir_livro, cadastrar_aluno,
    realizar_emprestimo, registrar_devolucao, quitar_multa_aluno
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
                f_genero = st.selectbox("Gênero", ["Romance", "Ficção Científica", "Infantil", "Didático", "Suspense", "Biografia", "Outros"])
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
    pesquisa_livro = st.text_input("Pesquisar por título ou autor:")
    
    df_exibir = st.session_state.livros
    if pesquisa_livro:
        df_exibir = df_exibir[
            df_exibir["titulo"].str.contains(pesquisa_livro, case=False, na=False) | 
            df_exibir["autor"].str.contains(pesquisa_livro, case=False, na=False)
        ]
        
    # Se for Administrador, exibimos a tabela interativa com botões de exclusão ao lado de cada livro
    if st.session_state.perfil == "Administrador" and not df_exibir.empty:
        st.write("Gerencie os exemplares diretamente na lista abaixo:")
        
        # Iteramos sobre cada livro para criar uma linha limpa com as informações e um botão de excluir
        for index, row in df_exibir.iterrows():
            col_info1, col_info2, col_info3, col_info4 = st.columns([3, 2, 1, 1])
            with col_info1:
                st.write(f"**{row['titulo']}**")
            with col_info2:
                st.write(f"Autor: {row['autor']}")
            with col_info3:
                st.write(f"Estoque: {row['estoque']}")
            with col_info4:
                # Botão de exclusão individual para cada livro
                if st.button("Excluir", key=f"exc_{row['id']}={index}"):
                    excluir_livro(row['titulo'])
                    st.success(f"Livro '{row['titulo']}' excluído com sucesso!")
                    st.rerun()
            st.markdown("<hr style='margin: 5px 0;'>", unsafe_allow_html=True)
    else:
        # Se for Aluno (ou se a busca não retornar nada), exibe apenas a tabela padrão somente leitura
        st.dataframe(df_exibir, use_container_width=True)

def tela_alunos():
    st.title("Gestão e Base de Alunos")
    exibir_subtitulo("Cadastro e acompanhamento dos estudantes matriculados")
    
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
    if pesquisa_aluno:
        df_alunos_exibir = df_alunos_exibir[df_alunos_exibir["nome"].str.contains(pesquisa_aluno, case=False, na=False)]
        
    st.dataframe(df_alunos_exibir, use_container_width=True)

def tela_emprestimos():
    st.title("Controle Operacional de Empréstimos")
    exibir_subtitulo("Controle de saídas, devoluções, multas e quitações")
    exibir_citacao_diaria()
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        st.subheader("Realizar Empréstimo")
        with st.form("form_emp"):
            alunos_disponiveis = st.session_state.alunos["nome"].tolist() if not st.session_state.alunos.empty else []
            livros_disponiveis = st.session_state.livros[st.session_state.livros["estoque"] > 0]["titulo"].tolist()
            
            sel_aluno = st.selectbox("Aluno", alunos_disponiveis)
            sel_livro = st.selectbox("Livro Disponível", livros_disponiveis)
            
            # Caixa de seleção da data estimada de devolução (padrão de 14 dias)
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
        ativos = st.session_state.emprestimos[st.session_state.emprestimos["status"] == "Ativo"] if not st.session_state.emprestimos.empty else pd.DataFrame()
        
        if not ativos.empty:
            opcoes_emp = ativos.apply(lambda x: f"ID: {x['id_emp']} | {x['aluno_nome']} - {x['livro_titulo']} (Devolução: {x['data_devolucao_estimada']})", axis=1).tolist()
            emp_escolhido = st.selectbox("Selecione o Empréstimo Ativo", opcoes_emp)
            
            with st.form("form_dev"):
                dias_atraso = st.number_input("Dias de Atraso (Multa R$ 2,50/dia)", min_value=0, value=0, step=1)
                btn_dev = st.form_submit_button("Confirmar Devolução")
                
                if btn_dev:
                    id_ext = int(emp_escolhido.split("|")[0].replace("ID:", "").strip())
                    _, multa = registrar_devolucao(id_ext, dias_atraso)
                    if multa > 0:
                        st.warning(f"Devolução registrada com atraso! Aplicada multa de R$ {multa:.2f}.")
                    else:
                        st.success("Devolução realizada pontualmente sem multas!")
                    st.rerun()
        else:
            st.info("Não há empréstimos ativos para devolução no momento.")

    st.markdown("---")
    st.subheader("Quitação de Multas Pendentes")
    alunos_com_multa = st.session_state.alunos[st.session_state.alunos["multa_pendente"] > 0] if not st.session_state.alunos.empty else pd.DataFrame()
    
    if not alunos_com_multa.empty:
        with st.form("form_quitar_multa"):
            aluno_multado = st.selectbox("Selecione o Aluno com Multa", alunos_com_multa["nome"].tolist())
            valor_atual = alunos_com_multa[alunos_com_multa["nome"] == aluno_multado]["multa_pendente"].values[0]
            st.info(f"O aluno selecionado possui uma multa pendente de: **R$ {valor_atual:.2f}**")
            
            btn_quitar = st.form_submit_button("Confirmar Pagamento da Multa")
            if btn_quitar:
                quitar_multa_aluno(aluno_multado)
                st.success(f"Multa de {aluno_multado} quitada com sucesso! O aluno foi desbloqueado para novos empréstimos.")
                st.rerun()
    else:
        st.success("Nenhum aluno possui multa pendente no momento.")
            
    st.markdown("---")
    st.subheader("Histórico de Empréstimos Ativos e Encerrados")
    if not st.session_state.emprestimos.empty:
        st.dataframe(st.session_state.emprestimos, use_container_width=True)
    else:
        st.info("Nenhum histórico registrado.")
        
def tela_relatorio():
    st.title("Painel de Relatório")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_livros = st.session_state.livros["estoque"].sum() if not st.session_state.livros.empty else 0
    total_alunos = len(st.session_state.alunos)
    
    ativos_df = st.session_state.emprestimos[st.session_state.emprestimos["status"] == "Ativo"] if not st.session_state.emprestimos.empty else pd.DataFrame()
    total_ativos = len(ativos_df)
    
    receita_total = st.session_state.alunos["multa_pendente"].sum() if not st.session_state.alunos.empty else 0.0
    
    with col1:
        st.metric("Total de Exemplares", total_livros)
    with col2:
        st.metric("Alunos Cadastrados", total_alunos)
    with col3:
        st.metric("Pendências Ativas", total_ativos)
    with col4:
        st.metric("Receita de Multas Pendentes", f"R$ {receita_total:.2f}")

    st.markdown("---")
    st.subheader("Livros com Maior Volume de Empréstimos")
    if not st.session_state.emprestimos.empty:
        ranking = st.session_state.emprestimos["livro_titulo"].value_counts().reset_index()
        ranking.columns = ["Título do Livro", "Total de Empréstimos"]
        st.dataframe(ranking, use_container_width=True)
    else:
        st.info("Nenhum dado de empréstimo registrado.")
        
    st.subheader("Alertas de Estoque Baixo")
    if not st.session_state.livros.empty:
        escassez = st.session_state.livros[st.session_state.livros["estoque"] <= 1]
        if not escassez.empty:
            st.dataframe(escassez, use_container_width=True)
        else:
            st.success("Nenhum livro em situação crítica de estoque no momento.")
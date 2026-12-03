import streamlit as st
import pandas as pd
from datetime import date, datetime
import os

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Biblioteca Escolar PSVS", layout="wide", initial_sidebar_state="expanded")

# --- PERSISTÊNCIA EM ARQUIVOS CSV ---
ARQUIVO_LIVROS = "livros.csv"
ARQUIVO_ALUNOS = "alunos.csv"
ARQUIVO_EMPRESTIMOS = "emprestimos.csv"
ARQUIVO_RECOMENDACOES = "recomendacoes.csv"

def carregar_dados(caminho, colunas_padrao):
    if os.path.exists(caminho):
        try:
            return pd.read_csv(caminho)
        except Exception:
            return pd.DataFrame(colunas_padrao)
    return pd.DataFrame(colunas_padrao)

def salvar_dados(df, caminho):
    df.to_csv(caminho, index=False)

# Inicialização dos Dados em Memória / CSV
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

if "recomendacoes" not in st.session_state:
    st.session_state.recomendacoes = carregar_dados(ARQUIVO_RECOMENDACOES, [
        {"tema": "Ficcao Cientifica", "livro": "Duna"}
    ])

# Estado de Autenticação
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False
if "perfil" not in st.session_state:
    st.session_state.perfil = None


# --- ROTINAS LÓGICAS (FUNÇÕES DE NEGÓCIO) ---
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

def realizar_emprestimo(aluno_nome, livro_titulo):
    df_alunos = st.session_state.alunos
    df_livros = st.session_state.livros
    
    idx_aluno = df_alunos[df_alunos["nome"] == aluno_nome].index[0]
    idx_livro = df_livros[df_livros["titulo"] == livro_titulo].index[0]
    
    aluno = df_alunos.loc[idx_aluno]
    livro = df_livros.loc[idx_livro]
    
    if livro["estoque"] <= 0:
        return False, "Empréstimo bloqueado: Estoque deste exemplar zerado."
    if aluno["livros_com_aluno"] >= 3:
        return False, f"Empréstimo bloqueado: O estudante {aluno['nome']} atingiu o limite de 3 livros."
    if aluno["multa_pendente"] > 0:
        return False, f"Empréstimo bloqueado: O aluno possui pendência de multa no valor de R$ {aluno['multa_pendente']:.2f}."
        
    st.session_state.livros.loc[idx_livro, "estoque"] -= 1
    st.session_state.alunos.loc[idx_aluno, "livros_com_aluno"] += 1
    
    novo_id_emp = int(st.session_state.emprestimos["id_emp"].max() + 1) if not st.session_state.emprestimos.empty else 1
    novo_emp = pd.DataFrame([{
        "id_emp": novo_id_emp,
        "aluno_id": aluno["id"],
        "aluno_nome": aluno["nome"],
        "livro_id": livro["id"],
        "livro_titulo": livro["titulo"],
        "data_emprestimo": str(date.today()),
        "status": "Ativo"
    }])
    
    st.session_state.emprestimos = pd.concat([st.session_state.emprestimos, novo_emp], ignore_index=True)
    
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
    
    st.session_state.emprestimos.loc[idx_emp, "status"] = "Devolvido"
    st.session_state.livros.loc[idx_livro, "estoque"] += 1
    st.session_state.alunos.loc[idx_aluno, "livros_com_aluno"] -= 1
    
    multa_gerada = 0.0
    if dias_atraso > 0:
        multa_gerada = dias_atraso * 2.50
        st.session_state.alunos.loc[idx_aluno, "multa_pendente"] += multa_gerada
        
    salvar_dados(st.session_state.livros, ARQUIVO_LIVROS)
    salvar_dados(st.session_state.alunos, ARQUIVO_ALUNOS)
    salvar_dados(st.session_state.emprestimos, ARQUIVO_EMPRESTIMOS)
    
    return True, multa_gerada

def quitar_multa_aluno(aluno_nome):
    df_alunos = st.session_state.alunos
    idx_aluno = df_alunos[df_alunos["nome"] == aluno_nome].index[0]
    
    valor_quitado = df_alunos.loc[idx_aluno, "multa_pendente"]
    st.session_state.alunos.loc[idx_aluno, "multa_pendente"] = 0.0
    
    salvar_dados(st.session_state.alunos, ARQUIVO_ALUNOS)
    return True, valor_quitado

def adicionar_recomendacao(tema, livro):
    tema = tema.strip()
    livro = livro.strip()
    if not tema or not livro:
        return False, "Preencha o tema e o livro sugerido."
    
    df_rec = st.session_state.recomendacoes
    novo_df = pd.DataFrame([{"tema": tema, "livro": livro}])
    st.session_state.recomendacoes = pd.concat([df_rec, novo_df], ignore_index=True)
    salvar_dados(st.session_state.recomendacoes, ARQUIVO_RECOMENDACOES)
    return True, "Recomendação enviada com sucesso!"


# --- TELA DE LOGIN ---
if not st.session_state.autenticado:
    st.title("Acesso ao Sistema - Biblioteca PSVS")
    st.markdown("<h4 style='color: #713F50; margin-top: -15px;'>Selecione o perfil e insira a senha</h4>", unsafe_allow_html=True)
    
    with st.form("form_login"):
        tipo_usuario = st.selectbox("Perfil de Acesso", ["Aluno", "Administrador"])
        senha = st.text_input("Senha", type="password")
        btn_entrar = st.form_submit_button("Entrar")
        
        if btn_entrar:
            if tipo_usuario == "Administrador":
                if senha == "admpsvs":
                    st.session_state.autenticado = True
                    st.session_state.perfil = "Administrador"
                    st.success("Login de Administrador realizado com sucesso!")
                    st.rerun()
                else:
                    st.error("Senha de Administrador incorreta.")
            elif tipo_usuario == "Aluno":
                if senha == "alunopsvs":
                    st.session_state.autenticado = True
                    st.session_state.perfil = "Aluno"
                    st.success("Login de Aluno realizado com sucesso!")
                    st.rerun()
                else:
                    st.error("Senha de Aluno incorreta.")
    st.stop()


# --- NAVEGAÇÃO APÓS AUTENTICAÇÃO ---
st.sidebar.title("Biblioteca PSVS")
st.sidebar.write(f"Logado como: **{st.session_state.perfil}**")
st.sidebar.markdown("---")

# Restrição de Menu com base no Perfil
if st.session_state.perfil == "Administrador":
    menu = st.sidebar.radio("Navegação", [
        "Catálogo de Livros", 
        "Gestão de Alunos", 
        "Empréstimos e Devoluções",
        "Painel de Resumo (Relatório)"
    ])
else:
    menu = st.sidebar.radio("Navegação", [
        "Catálogo de Livros"
    ])

# --- QUADRO LATERAL: MAIS EMPRESTADOS E RECOMENDAÇÕES ---
st.sidebar.markdown("---")
st.sidebar.subheader("Mais Procurados:")
if not st.session_state.emprestimos.empty:
    top_livros = st.session_state.emprestimos["livro_titulo"].value_counts().head(3).reset_index()
    top_livros.columns = ["Livro", "Total"]
    st.sidebar.dataframe(top_livros, use_container_width=True, hide_index=True)
else:
    st.sidebar.info("Nenhum empréstimo registrado ainda.")

st.sidebar.markdown("---")
st.sidebar.subheader("Recomendações dos Alunos")

with st.sidebar.expander("Enviar Sugestão"):
    with st.form("form_sugestao_sidebar"):
        sug_tema = st.text_input("Tema / Gênero")
        sug_livro = st.text_input("Título do Livro")
        btn_enviar_rec = st.form_submit_button("Enviar")
        if btn_enviar_rec:
            sucesso_r, msg_r = adicionar_recomendacao(sug_tema, sug_livro)
            if sucesso_r:
                st.success(msg_r)
                st.rerun()
            else:
                st.error(msg_r)

if not st.session_state.recomendacoes.empty:
    st.sidebar.markdown("Sugestões Cadastradas:")
    st.sidebar.dataframe(st.session_state.recomendacoes, use_container_width=True, hide_index=True)

st.sidebar.markdown("---")
if st.sidebar.button("Sair / Logout"):
    st.session_state.autenticado = False
    st.session_state.perfil = None
    st.rerun()


# ==========================================
# FUNÇÃO AUXILIAR: RETÂNGULO DE MOTIVAÇÃO DIÁRIA
# ==========================================
def exibir_citacao_diaria():
    st.markdown(
        """
        <div style="background-color: #FCE4EC; padding: 15px; border-radius: 8px; border-left: 5px solid #23395B; margin-bottom: 20px;">
            <p style="color: #23395B; margin: 0; font-size: 15px; font-weight: 500;">
                <b>Incentivo do dia:</b> "Um leitor vive mil vidas antes de morrer. O homem que nunca lê vive apenas uma." - George R.R. Martin
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# TELA 1: CATÁLOGO DE LIVROS
# ==========================================
if menu == "Catálogo de Livros":
    st.title("Catálogo e Consulta de Livros")
    st.markdown("<h4 style='color: #713F50; margin-top: -15px;'>Gerenciamento e busca de exemplares do acervo</h4>", unsafe_allow_html=True)
    
    exibir_citacao_diaria()
    
    if st.session_state.perfil == "Administrador":
        with st.expander("Gerenciar Acervo (Cadastrar / Excluir)", expanded=False):
            tab_cad, tab_exc = st.tabs(["Cadastrar Novo Livro", "Excluir Livro"])
            
            with tab_cad:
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
                            
            with tab_exc:
                with st.form("form_excluir_livro"):
                    if not st.session_state.livros.empty:
                        livros_cadastrados = st.session_state.livros["titulo"].tolist()
                        livro_para_excluir = st.selectbox("Selecione o livro para excluir", livros_cadastrados)
                        btn_exc = st.form_submit_button("Confirmar Exclusão")
                        
                        if btn_exc:
                            excluir_livro(livro_para_excluir)
                            st.success(f"Livro '{livro_para_excluir}' excluído com sucesso!")
                            st.rerun()
                    else:
                        st.info("Não há livros cadastrados no acervo para excluir.")
                        
        st.markdown("---")
                    
    st.subheader("Consultar / Filtrar Acervo")
    pesquisa_livro = st.text_input("Pesquisar por título ou autor:")
    
    df_exibir = st.session_state.livros
    if pesquisa_livro:
        df_exibir = df_exibir[
            df_exibir["titulo"].str.contains(pesquisa_livro, case=False, na=False) | 
            df_exibir["autor"].str.contains(pesquisa_livro, case=False, na=False)
        ]
        
    st.dataframe(df_exibir, use_container_width=True)


# ==========================================
# TELA 2: GESTÃO DE ALUNOS (Apenas Admin)
# ==========================================
elif menu == "Gestão de Alunos":
    st.title("Gestão e Base de Alunos")
    st.markdown("<h4 style='color: #713F50; margin-top: -15px;'>Cadastro e acompanhamento dos estudantes matriculados</h4>", unsafe_allow_html=True)
    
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
    if pesquisa_aluno:
        df_alunos_exibir = df_alunos_exibir[df_alunos_exibir["nome"].str.contains(pesquisa_aluno, case=False, na=False)]
        
    st.dataframe(df_alunos_exibir, use_container_width=True)


# ==========================================
# TELA 3: EMPRÉSTIMOS E DEVOLUÇÕES (Apenas Admin)
# ==========================================
elif menu == "Empréstimos e Devoluções":
    st.title("Controle Operacional de Empréstimos")
    st.markdown("<h4 style='color: #713F50; margin-top: -15px;'>Controle de saídas, devoluções, multas e quitações</h4>", unsafe_allow_html=True)
    
    exibir_citacao_diaria()
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        st.subheader("Realizar Empréstimo")
        with st.form("form_emp"):
            alunos_disponiveis = st.session_state.alunos["nome"].tolist() if not st.session_state.alunos.empty else []
            livros_disponiveis = st.session_state.livros[st.session_state.livros["estoque"] > 0]["titulo"].tolist()
            
            sel_aluno = st.selectbox("Aluno", alunos_disponiveis)
            sel_livro = st.selectbox("Livro Disponível", livros_disponiveis)
            
            btn_realizar = st.form_submit_button("Efetivar Empréstimo")
            if btn_realizar:
                if not alunos_disponiveis or not livros_disponiveis:
                    st.error("Certifique-se de que há alunos e livros com estoque cadastrados.")
                else:
                    sucesso, msg = realizar_emprestimo(sel_aluno, sel_livro)
                    if sucesso:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
                        
    with col_e2:
        st.subheader("Registrar Devolução")
        ativos = st.session_state.emprestimos[st.session_state.emprestimos["status"] == "Ativo"] if not st.session_state.emprestimos.empty else pd.DataFrame()
        
        if not ativos.empty:
            opcoes_emp = ativos.apply(lambda x: f"ID: {x['id_emp']} | {x['aluno_nome']} - {x['livro_titulo']}", axis=1).tolist()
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


# ==========================================
# TELA 4: PAINEL DE RESUMO / RELATÓRIO (Apenas Admin)
# ==========================================
elif menu == "Painel de Resumo (Relatório)":
    st.title("Painel de Controle e Indicadores")
    st.markdown("<h4 style='color: #713F50; margin-top: -15px;'>Indicadores operacionais e métricas consolidadas</h4>", unsafe_allow_html=True)
    
    exibir_citacao_diaria()
    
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
        st.metric("Multas / Receita Pendente", f"R$ {receita_total:.2f}")

    st.markdown("---")
    st.subheader("Livros com Maior Volume de Empréstimos")
    if not st.session_state.emprestimos.empty:
        ranking = st.session_state.emprestimos["livro_titulo"].value_counts().reset_index()
        ranking.columns = ["Título do Livro", "Total de Empréstimos"]
        st.dataframe(ranking, use_container_width=True)
    else:
        st.info("Nenhum dado de empréstimo registrado.")
        
    st.subheader("Alertas de Estoque Baixo (Zerar / Escassez)")
    if not st.session_state.livros.empty:
        escassez = st.session_state.livros[st.session_state.livros["estoque"] <= 1]
        if not escassez.empty:
            st.dataframe(escassez, use_container_width=True)
        else:
            st.success("Nenhum livro em situação crítica de estoque no momento.")
import streamlit as st

def exibir_subtitulo(texto):
    st.markdown(f"<h4 style='color: #713F50; margin-top: -15px;'>{texto}</h4>", unsafe_allow_html=True)

def exibir_citacao_diaria():
    st.markdown(
        """
        <div style="background-color: #fcd9d9; padding: 15px; border-radius: 8px; border-left: 5px solid #c46060; margin-bottom: 20px;">
            <p style="color: #8f1010; margin: 0; font-size: 15px; font-style: italic; font-weight: 500;">
                "Um leitor vive mil vidas antes de morrer. O homem que nunca lê vive apenas uma." - George R.R. Martin
            </p>
        </div>
        """,    
        unsafe_allow_html=True
    )

def renderizar_sidebar():
    st.sidebar.image("logo_biblioteca.png", width=160)
    st.sidebar.title("Biblioteca PSVS")
    st.sidebar.write(f"Logado como: **{st.session_state.perfil}**")
    if st.sidebar.button("Sair"):
        st.session_state.autenticado = False
        st.session_state.perfil = None
        st.rerun()
    st.sidebar.markdown("---")  
    st.sidebar.subheader("Navegação")
    
    # Restrição de Menu com base no Perfil garantindo que 'menu' sempre exista
    if st.session_state.perfil == "Administrador":
        menu = st.sidebar.radio("Selecione a opção", [
            "Catálogo de Livros", 
            "Gestão de Alunos", 
            "Empréstimos e Devoluções",
            "Painel de Resumo (Relatório)"
        ], key="menu_adm")
    else:
        # Para o aluno, fixamos o menu na única opção permitida
        menu = "Catálogo de Livros"
        st.sidebar.write("Catálogo de Livros")

    st.sidebar.markdown("---")
    st.sidebar.subheader("Mais Procurados:")
    if "emprestimos" in st.session_state and not st.session_state.emprestimos.empty:
        top_livros = st.session_state.emprestimos["livro_titulo"].value_counts().head(3).reset_index()
        top_livros.columns = ["Livro", "Total"]
        st.sidebar.dataframe(top_livros, use_container_width=True, hide_index=True)
    else:
        st.sidebar.info("Nenhum empréstimo registrado ainda.")

    st.sidebar.markdown("---")

    return menu
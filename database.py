import base64
import json
import os
import urllib.error
import urllib.request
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


def _config_github():
    try:
        if "github" in st.secrets:
            sec = st.secrets["github"]
            token = sec.get("token", "").strip()
            repo = sec.get("repo", "").strip()
            branch = sec.get("branch", "main").strip() or "main"
            if token and repo:
                return token, repo, branch
    except Exception:
        pass
    return None


def _sincronizar_github(caminho_arquivo, conteudo_texto):
    cfg = _config_github()
    if not cfg:
        return

    token, repo, branch = cfg
    caminho_limpo = caminho_arquivo.lstrip("./")
    url = f"https://api.github.com/repos/{repo}/contents/{caminho_limpo}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "streamlit-biblioteca-psvs",
    }

    sha_atual = None
    try:
        req_get = urllib.request.Request(f"{url}?ref={branch}", headers=headers, method="GET")
        with urllib.request.urlopen(req_get, timeout=10) as resp:
            dados_get = json.loads(resp.read().decode("utf-8"))
            sha_atual = dados_get.get("sha")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            st.warning(f"Não foi possível consultar {caminho_limpo} no GitHub (HTTP {e.code}).")
            return
    except Exception as e:
        st.warning(f"Falha ao conectar ao GitHub para {caminho_limpo}: {e}")
        return

    payload = {
        "message": f"Atualiza {caminho_limpo} via Streamlit",
        "content": base64.b64encode(conteudo_texto.encode("utf-8")).decode("ascii"),
        "branch": branch,
    }
    if sha_atual:
        payload["sha"] = sha_atual

    try:
        req_put = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={**headers, "Content-Type": "application/json"},
            method="PUT",
        )
        with urllib.request.urlopen(req_put, timeout=10):
            pass
    except urllib.error.HTTPError as e:
        st.warning(f"Não foi possível salvar {caminho_limpo} no GitHub (HTTP {e.code}).")
    except Exception as e:
        st.warning(f"Erro ao enviar {caminho_limpo} para o GitHub: {e}")


def salvar_dados(df, caminho):
    conteudo_csv = df.to_csv(index=False)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo_csv)
    _sincronizar_github(caminho, conteudo_csv)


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

"""Dashboard interativa de alimentação escolar (Streamlit).

Ponto de entrada do app: só orquestra os módulos abaixo, sem lógica própria.
    data.py      -> leitura e limpeza dos dados (planilha do Google Sheets)
    charts.py    -> construção dos gráficos (Plotly)
    formatting.py-> formatação de números para exibição
    filters.py   -> barra lateral (conjunto, filtros, navegação)
    kpis.py      -> cartões de indicadores da Visão geral
    paginas/     -> uma página por arquivo
"""

from __future__ import annotations

import functools
import unicodedata

import pandas as pd
import streamlit as st

import data
import filters
import paginas

st.set_page_config(
    page_title="Alimentação Escolar",
    page_icon="🍽️",
    layout="wide",
)

# Ajustes só para telas estreitas (sem mexer em cor/tema): menos preenchimento,
# métricas menores e um rótulo no botão » que abre as páginas e os filtros.
st.markdown(
    """
    <style>
    /* Indicadores centralizados (rótulo, valor e ícone de ajuda). */
    [data-testid="stMetric"] { text-align: center; }
    [data-testid="stMetricLabel"] { display: flex; width: 100%; justify-content: center; }
    @media (max-width: 640px) {
        .block-container { padding: 3.5rem 0.75rem 1rem; }
        h1 { font-size: 1.75rem !important; }
        [data-testid="stMetricValue"] { font-size: 1.3rem; }
        [data-testid="stMetricLabel"] { font-size: 0.75rem; }
        [data-testid="stExpandSidebarButton"] { width: auto; }
        [data-testid="stExpandSidebarButton"]::after {
            content: "Menu e filtros"; font-size: 0.85rem; margin-left: 0.25rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# O Streamlit marca a página como "en"; leitores de tela precisam de pt-BR.
st.html(
    "<script>document.documentElement.lang = 'pt-BR'</script>",
    unsafe_allow_javascript=True,
)


@st.cache_data(ttl=60)
def carregar_dados() -> pd.DataFrame:
    """Recarrega da planilha do Google Sheets a cada 60s, para refletir edições feitas nela."""
    return data.carregar_combinado()


def main() -> None:
    try:
        df = carregar_dados()
    except Exception:
        st.error(
            "Não foi possível carregar os dados da planilha do Google Sheets. "
            "Verifique se ela ainda está compartilhada como 'qualquer pessoa com "
            "o link pode visualizar' e se as abas mantêm os nomes esperados "
            "(Integrais, Base UMEI, Base Parcial)."
        )
        st.stop()

    df_filtrado, recorte = filters.barra_lateral(df)

    def _slug(nome: str) -> str:
        sem_acento = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
        return sem_acento.lower().replace(" ", "-")

    paginas_navegacao = {
        nome: st.Page(functools.partial(renderizar, df_filtrado), title=nome, url_path=_slug(nome))
        for nome, renderizar in paginas.PAGINAS.items()
    }
    st.session_state["paginas"] = paginas_navegacao  # para os st.page_link
    navegacao = st.navigation(list(paginas_navegacao.values()), position="top")
    st.title(navegacao.title)
    st.caption(f"Alimentação Escolar · Recorte: {recorte}")
    navegacao.run()


if __name__ == "__main__":
    main()

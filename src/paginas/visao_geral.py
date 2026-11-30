"""Página 'Visão geral': KPIs e gráficos agregados para o conjunto/filtro atual."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import charts
import kpis
from data import FLAGS
from formatting import formatar
from ui import cartoes, grafico


def renderizar(df: pd.DataFrame) -> None:
    if df.empty:
        st.warning("Nenhum registro para os filtros selecionados.")
        return

    # Alertas primeiro: é o que pede ação.
    _alertas_minimo(df)
    _alerta_denuncia(df)
    kpis.renderizar(df)
    _acompanhamento(df)

    with st.container(border=True):
        grafico(charts.grafico_evolucao_mensal(df))

    col_esq, col_dir = st.columns(2)
    with col_esq:
        with st.container(border=True):
            grafico(charts.grafico_por_polo(df))
    with col_dir:
        with st.container(border=True):
            grafico(charts.grafico_total_por_tipo(df))

    with st.container(border=True):
        top_n = df["Escola"].nunique()
        if top_n > 5:  # st.slider exige mínimo < máximo
            top_n = st.slider("Quantidade de escolas no ranking", 5, top_n, min(20, top_n))
        grafico(charts.grafico_total_por_escola(df, top_n=top_n))

    with st.container(border=True):
        grafico(charts.grafico_composicao_percentual(df, top_n=top_n))
        st.caption("Mesmas escolas e mesma ordem do ranking acima.")

    if df[charts.REFEICOES].isna().any().any():
        with st.container(border=True):
            grafico(charts.grafico_dados_faltantes(df))

    with st.expander("Mapa de calor: média diária por escola"):
        grafico(charts.heatmap_media_diaria(df))

    with st.expander("Ver dados"):
        st.dataframe(df, use_container_width=True, hide_index=True)


def _alertas_minimo(df: pd.DataFrame) -> None:
    """Aviso curto quando há turmas fora do mínimo do Art. 14 da Res. FNDE 26/2013
    — o detalhe completo mora na página 'Conformidade FNDE'."""
    status = charts.status_fnde_por_turma(df)["Status"]
    nao_conformes = (status == "Não conforme").sum()
    if not nao_conformes:
        return

    st.warning(
        f"⚠️ {nao_conformes} turma(s) abaixo do mínimo de refeições do Art. 14 "
        "da Resolução CD/FNDE nº 26/2013 em algum mês do filtro."
    )
    pagina_fnde = st.session_state.get("paginas", {}).get("Conformidade FNDE")
    if pagina_fnde:
        st.page_link(pagina_fnde, label="Ver detalhes em Conformidade FNDE", icon="➡️")


def _alerta_denuncia(df: pd.DataFrame) -> None:
    if "Denúncia" not in df.columns:
        return
    escolas = df.loc[df["Denúncia"].eq(True), "Escola"].nunique()
    if escolas:
        st.warning(f"🚨 {escolas} escola(s) com denúncia registrada no filtro atual.")


def _acompanhamento(df: pd.DataFrame) -> None:
    """Resumo das flags de acompanhamento da planilha (visita/checklist/reunião/denúncia)."""
    flags_presentes = [c for c in FLAGS if c in df.columns]
    if not flags_presentes:
        return
    tem_flag = df[flags_presentes].eq(True).any(axis=1)
    if not tem_flag.any():
        return

    def escolas_com(flag: str) -> int:
        return df.loc[df[flag].eq(True), "Escola"].nunique()

    with st.container(border=True):
        st.caption(
            "Acompanhamento (escolas com registro na planilha em algum mês do filtro)",
            text_alignment="center",
        )
        cartoes([(flag, formatar(escolas_com(flag))) for flag in flags_presentes])
        with st.expander("Ver registros com acompanhamento"):
            colunas = ["Mês", "Polo", "Escola", "Categoria", *flags_presentes]
            st.dataframe(
                df.loc[tem_flag, colunas].sort_values(["Mês", "Escola"]),
                use_container_width=True,
                hide_index=True,
            )

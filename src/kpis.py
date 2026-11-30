"""Cartões de indicadores (KPIs) exibidos no topo da Visão geral."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from charts import media_diaria_periodo, status_fnde_por_turma
from data import GRUPOS_ORDEM, REFEICOES, total_matriculados
from formatting import formatar
from ui import cartoes


def _media_dia(df: pd.DataFrame) -> float:
    """Média, entre as escolas, das refeições/dia de cada uma no período."""
    return media_diaria_periodo(df).mean()


def renderizar(df: pd.DataFrame) -> None:
    grupos_presentes = df["Grupo categoria"].dropna().unique()
    matriculados = total_matriculados(df)
    total_refeicoes = df["Total de refeições"].sum()
    per_capita = total_refeicoes / matriculados if matriculados else float("nan")
    nao_conformes = (status_fnde_por_turma(df)["Status"] == "Não conforme").sum()

    itens = [
        ("Escolas/Unidades", formatar(df["Escola"].nunique())),
        ("Matriculados", formatar(matriculados)),
        (
            "Total de refeições",
            formatar(total_refeicoes),
            f"Soma dos meses filtrados. Refeições por matriculado nos meses filtrados: {formatar(per_capita, 1)}.",
        ),
    ]
    # Com categorias de escalas muito diferentes, uma média única não diz nada:
    # ela aparece só por categoria, logo abaixo.
    if len(grupos_presentes) < 2:
        itens.append(("Média/dia (total)", formatar(_media_dia(df), 1)))
    itens += [
        ("Polos", formatar(df["Polo"].nunique())),
        (
            "Fora do mínimo FNDE",
            formatar(nao_conformes),
            "Turmas que, em algum mês do filtro, serviram menos que o mínimo do Art. 14 da "
            "Resolução CD/FNDE nº 26/2013 (creche/tempo integral: 3; creche "
            "parcial: 2). Ver a página 'Conformidade FNDE' para detalhes.",
        ),
    ]

    with st.container(border=True):
        cartoes(itens)
    _renderizar_por_tipo(df)
    _renderizar_por_categoria(df, grupos_presentes)


def _renderizar_por_tipo(df: pd.DataFrame) -> None:
    with st.container(border=True):
        st.caption("Somatório por tipo de refeição", text_alignment="center")
        cartoes([(tipo, formatar(df[tipo].sum())) for tipo in REFEICOES])


def _renderizar_por_categoria(df: pd.DataFrame, grupos_presentes) -> None:
    grupos = [g for g in GRUPOS_ORDEM if g in grupos_presentes]
    if len(grupos) < 2:
        return

    with st.container(border=True):
        st.caption("Medidores por categoria", text_alignment="center")
        for grupo in grupos:
            sub = df[df["Grupo categoria"] == grupo]
            st.markdown(f"**{grupo}**", text_alignment="center")
            cartoes(
                [
                    ("Escolas", formatar(sub["Escola"].nunique())),
                    ("Total", formatar(sub["Total de refeições"].sum())),
                    ("Média/dia", formatar(_media_dia(sub), 1)),
                ]
            )

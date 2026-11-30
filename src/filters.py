"""Barra lateral: filtros (Mês, Conjunto, Período, Território, Polo, Categoria, Escola). A navegação entre
páginas fica numa navbar no topo (ver main.py), não mais aqui.

Os multiselects começam vazios (nada pré-selecionado como "pill") e nenhuma
seleção equivale a "todas as opções" — isso evita uma barra lateral gigante
com uma pill por escola/categoria logo de cara, o que é especialmente ruim
no celular, onde a barra ocupa a tela inteira."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from data import ordenar_meses


def _selecionados_ou_todos(selecionados: list, opcoes: list) -> list:
    return selecionados if selecionados else opcoes


def barra_lateral(df: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Devolve os dados filtrados e a descrição do recorte ativo."""
    with st.sidebar:
        st.subheader("Filtros")

        meses = ordenar_meses(df["Mês"].dropna().unique())
        meses_selecionados = st.multiselect("Mês", meses, placeholder="Todos os meses")
        df_mes = df[df["Mês"].isin(_selecionados_ou_todos(meses_selecionados, meses))]

        conjuntos = sorted(df_mes["Conjunto"].dropna().unique())
        conjuntos_selecionados = st.multiselect(
            "Conjunto de dados", conjuntos, placeholder="Todos os conjuntos"
        )
        df_conjunto = df_mes[df_mes["Conjunto"].isin(_selecionados_ou_todos(conjuntos_selecionados, conjuntos))]

        periodos = sorted(df_conjunto["Período"].dropna().unique())
        periodos_selecionados = st.multiselect("Período", periodos, placeholder="Todos os períodos")
        df_periodo = df_conjunto[df_conjunto["Período"].isin(_selecionados_ou_todos(periodos_selecionados, periodos))]

        territorios = sorted(df_periodo["Território"].unique())
        territorios_selecionados = st.multiselect(
            "Território", territorios, placeholder="Todos os territórios"
        )
        df_territorio = df_periodo[
            df_periodo["Território"].isin(_selecionados_ou_todos(territorios_selecionados, territorios))
        ]

        polos = sorted(df_territorio["Polo"].dropna().unique())
        polos_selecionados = st.multiselect("Polo", polos, placeholder="Todos os polos")
        df_polo = df_territorio[df_territorio["Polo"].isin(_selecionados_ou_todos(polos_selecionados, polos))]

        categorias = sorted(df_polo["Categoria"].dropna().unique())
        categorias_selecionadas = st.multiselect(
            "Categoria", categorias, placeholder="Todas as categorias"
        )
        df_categoria = df_polo[
            df_polo["Categoria"].isin(_selecionados_ou_todos(categorias_selecionadas, categorias))
        ]

        escolas = sorted(df_categoria["Escola"].dropna().unique())
        escolas_selecionadas = st.multiselect(
            "Escola", escolas, placeholder="Todas as escolas"
        )
        df_filtrado = df_categoria[
            df_categoria["Escola"].isin(_selecionados_ou_todos(escolas_selecionadas, escolas))
        ]

    selecoes = (
        meses_selecionados, conjuntos_selecionados, periodos_selecionados,
        territorios_selecionados, polos_selecionados,
        categorias_selecionadas, escolas_selecionadas,
    )
    partes = [
        ", ".join(s) if len(s) <= 3 else f"{len(s)} selecionados" for s in selecoes if s
    ]
    return df_filtrado, " · ".join(partes) or "todos os dados"

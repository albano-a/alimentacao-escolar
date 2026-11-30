"""Componentes de tela reutilizados pelas páginas."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st


def cartoes(itens: list[tuple]) -> None:
    """Indicadores (rótulo, valor[, ajuda]) que quebram de linha conforme a
    largura, sem cortar os números."""
    with st.container(horizontal=True, horizontal_alignment="center", gap="medium"):
        for rotulo, valor, *ajuda in itens:
            st.metric(rotulo, valor, help=ajuda[0] if ajuda else None, width="content")


def grafico(fig: go.Figure) -> None:
    """Mostra um gráfico Plotly com o título fora da figura (quebra linha no
    celular), legenda horizontal e números no padrão brasileiro."""
    titulo = fig.layout.title.text
    if titulo:
        st.markdown(f"**{titulo}**")
    # Legenda no topo para não cair sobre os rótulos do eixo; no mapa, embaixo.
    mapa = fig.data[0].type == "scattermap"
    fig.update_layout(
        title_text="",
        separators=",.",
        legend=dict(
            orientation="h", x=0, title_text="",
            yanchor="top" if mapa else "bottom", y=-0.02 if mapa else 1.02,
        ),
    )
    st.plotly_chart(fig, width="stretch")

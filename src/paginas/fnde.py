"""Página 'Conformidade FNDE': controle da quantidade mínima de refeições exigida
pelo Art. 14 da Resolução CD/FNDE nº 26/2013, Seção II (Da Oferta da Alimentação
nas Escolas).

https://www.gov.br/fnde/pt-br/acesso-a-informacao/legislacao/resolucoes/2013/resolucao-cd-fnde-no-26-de-17-de-junho-de-2013
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

import charts
from formatting import formatar
from ui import cartoes, grafico

_URL_RESOLUCAO = (
    "https://www.gov.br/fnde/pt-br/acesso-a-informacao/legislacao/resolucoes/2013/"
    "resolucao-cd-fnde-no-26-de-17-de-junho-de-2013"
)


def renderizar(df: pd.DataFrame) -> None:
    if df.empty:
        st.warning("Nenhum registro para os filtros selecionados.")
        return

    st.info(
        "**O que é verificado:** o Art. 14 da "
        f"[Resolução CD/FNDE nº 26/2013]({_URL_RESOLUCAO}) exige um número mínimo de "
        "refeições conforme a categoria/período da turma: creche em tempo integral ou "
        "tempo integral (Mais Educação) → **mínimo 3 refeições** (cobrindo 70% das "
        "necessidades nutricionais diárias); creche em período parcial → **mínimo 2** "
        "(30%). Para educação básica em período parcial fora de creche, a resolução "
        "não fixa uma quantidade mínima — 1 refeição já atende a 20% e 2 ou mais "
        "atende a 30% — por isso essas turmas aparecem como **não avaliáveis** aqui. "
        "Meses sem nenhuma refeição lançada também não são avaliados.\n\n"
        "**Janeiro é mês de exceção:** a Fundação Municipal de Saúde é responsável "
        "pela alimentação nos cursos de férias, então não há avaliação de conformidade.\n\n"
        "**O que NÃO é verificado:** os percentuais de necessidades nutricionais "
        "diárias, os limites de sódio/açúcar/gordura (Art. 16) e os testes de "
        "aceitabilidade (Art. 17) exigem dados de composição nutricional que esta "
        "planilha não registra — só é possível conferir a *quantidade* de refeições."
    )

    status = charts.status_fnde_por_turma(df)["Status"]
    conformes = (status == "Conforme").sum()
    nao_conformes = (status == "Não conforme").sum()
    avaliaveis = conformes + nao_conformes
    pct_conforme = (conformes / avaliaveis * 100) if avaliaveis else float("nan")

    with st.container(border=True):
        cartoes(
            [
                ("Turmas avaliáveis", formatar(avaliaveis)),
                ("Conformes", formatar(conformes)),
                ("Não conformes", formatar(nao_conformes)),
                ("% de conformidade", formatar(pct_conforme, 1) + "%" if avaliaveis else "—"),
            ]
        )

    st.caption(
        "Contagem por turma: conta como não conforme se ficou abaixo do mínimo em "
        "qualquer mês do filtro."
    )

    with st.container(border=True):
        grafico(charts.grafico_conformidade_fnde(df))

    nao_conformes_df = df.loc[df["Conforme FNDE (Art. 14)"] == False]  # noqa: E712
    if not nao_conformes_df.empty:
        with st.container(border=True):
            st.warning(
                f"⚠️ {nao_conformes} turma(s) abaixo do mínimo exigido, em "
                f"{len(nao_conformes_df)} registro(s) mensal(is)."
            )
            colunas = [
                "Mês", "Conjunto", "Polo", "Escola", "Categoria", "Período",
                "Matriculados",
                *[c for c in charts.REFEICOES if c in nao_conformes_df.columns],
                "Refeições servidas", "Mínimo FNDE (Art. 14)",
            ]
            st.dataframe(
                nao_conformes_df[colunas].sort_values(["Período", "Refeições servidas"]),
                use_container_width=True,
                hide_index=True,
            )

    with st.expander("Ver registros não avaliáveis (sem piso fixo, sem refeições lançadas ou janeiro)"):
        colunas = ["Mês", "Conjunto", "Polo", "Escola", "Categoria", "Período", "Refeições servidas"]
        st.dataframe(
            df.loc[df["Conforme FNDE (Art. 14)"].isna(), colunas],
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Ver todos os dados de conformidade"):
        colunas = [
            "Mês", "Conjunto", "Polo", "Escola", "Categoria", "Período",
            "Refeições servidas", "Mínimo FNDE (Art. 14)", "Conforme FNDE (Art. 14)",
        ]
        st.dataframe(df[colunas], use_container_width=True, hide_index=True)

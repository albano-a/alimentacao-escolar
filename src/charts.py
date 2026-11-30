"""Funções de construção de gráficos (Plotly) reutilizadas pela dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from data import ordenar_meses

REFEICOES = ["Desjejum", "Lanche", "Almoço", "Janta"]
CORES_REFEICOES = {
    "Desjejum": "#4C78A8",
    "Lanche": "#F58518",
    "Almoço": "#54A24B",
    "Janta": "#E45756",
}
# Cor fixa por polo (pelo número), igual em todos os gráficos e com qualquer filtro.
_PALETA_POLOS = ["#83c9ff", "#0068c9", "#ffabab", "#ff2b2b", "#7defa1", "#29b09d", "#ffd16a"]


def cores_polo(polos) -> dict:
    def numero(polo) -> int:
        return int("".join(filter(str.isdigit, str(polo))) or 1)

    return {p: _PALETA_POLOS[(numero(p) - 1) % len(_PALETA_POLOS)] for p in polos}


def _maiores_escolas(dados: pd.DataFrame, coluna: str, top_n: int | None) -> pd.DataFrame:
    """Ordena do maior para o menor e corta nas `top_n` primeiras."""
    dados = dados.sort_values(coluna, ascending=False)
    return dados.head(top_n) if top_n else dados


def _barras_por_escola(fig: go.Figure, escolas: list) -> go.Figure:
    """Uma linha legível por escola, na ordem dada (primeira no topo), mesmo
    quando a cor divide as barras em várias séries."""
    fig.update_yaxes(
        categoryorder="array", categoryarray=escolas[::-1], title="",
        # Nomes longos encurtados no eixo (completos no hover), para sobrar
        # espaço às barras no celular.
        tickmode="array", tickvals=escolas,
        ticktext=[e if len(e) <= 24 else e[:23] + "…" for e in escolas],
    )
    fig.update_xaxes(nticks=4)
    fig.update_layout(height=max(400, 28 * len(escolas) + 120))
    return fig


def _agrupar_por_escola(df: pd.DataFrame, colunas: list[str]) -> pd.DataFrame:
    """Soma as colunas informadas por escola, evitando que uma escola com mais de
    uma modalidade/turma cadastrada (ex.: E.F. e E.J.A. na mesma escola) apareça
    duplicada nos gráficos."""
    chave = [c for c in ["Polo", "Escola"] if c in df.columns]
    return df.groupby(chave, as_index=False)[colunas].sum()


def grafico_total_por_escola(df: pd.DataFrame, top_n: int | None = None) -> go.Figure:
    """Ranking horizontal do total de refeições por escola."""
    dados = _maiores_escolas(
        _agrupar_por_escola(df, ["Total de refeições"]), "Total de refeições", top_n
    )
    fig = px.bar(
        dados,
        x="Total de refeições",
        y="Escola",
        orientation="h",
        color="Polo",
        color_discrete_map=cores_polo(dados["Polo"]),
        category_orders={"Polo": sorted(dados["Polo"].unique())},
        title="Total de refeições por escola",
    )
    fig.update_xaxes(tickformat=",.0f")
    return _barras_por_escola(fig, dados["Escola"].tolist())


def grafico_total_por_tipo(df: pd.DataFrame) -> go.Figure:
    """Soma geral de refeições servidas por tipo (desjejum, lanche, almoço, janta)."""
    cols = [c for c in REFEICOES if c in df.columns]
    totais = df[cols].sum().reset_index()
    totais.columns = ["Refeição", "Quantidade"]
    fig = px.bar(
        totais, x="Refeição", y="Quantidade", color="Refeição",
        color_discrete_map=CORES_REFEICOES,
        title="Total de refeições por tipo",
    )
    fig.update_layout(showlegend=False, xaxis_title="")
    fig.update_yaxes(tickformat=",.0f")
    return fig


def grafico_composicao_percentual(df: pd.DataFrame, top_n: int | None = None) -> go.Figure:
    """Participação percentual de cada tipo de refeição por escola (100% empilhado),
    para as `top_n` escolas com mais refeições."""
    cols = [c for c in REFEICOES if c in df.columns]
    pct = _agrupar_por_escola(df, cols)
    pct["_total"] = pct[cols].sum(axis=1)
    pct = _maiores_escolas(pct, "_total", top_n)
    pct[cols] = pct[cols].div(pct["_total"], axis=0) * 100
    fig = px.bar(
        pct, y="Escola", x=cols, orientation="h",
        title="Composição percentual das refeições por escola",
        color_discrete_map=CORES_REFEICOES,
    )
    fig.update_layout(xaxis_title="Participação (%)", legend_title="Refeição", barmode="stack")
    fig.update_traces(hovertemplate="%{y}<br>%{fullData.name}: %{x:.1f}%<extra></extra>")
    return _barras_por_escola(fig, pct["Escola"].tolist())


def grafico_por_polo(df: pd.DataFrame) -> go.Figure:
    """Total de refeições agregado por polo."""
    agregado = df.groupby("Polo", as_index=False)["Total de refeições"].sum()
    agregado = agregado.sort_values("Total de refeições", ascending=False)
    fig = px.bar(
        agregado, x="Polo", y="Total de refeições", color="Polo",
        color_discrete_map=cores_polo(agregado["Polo"]),
        title="Total de refeições por polo",
    )
    fig.update_layout(xaxis_title="", showlegend=False)
    fig.update_yaxes(tickformat=",.0f")
    return fig


def heatmap_media_diaria(df: pd.DataFrame) -> go.Figure:
    """Mapa de calor da média diária de refeições por escola e tipo."""
    cols = [c for c in REFEICOES if c in df.columns]
    # Meses sem nenhuma refeição lançada não contam como dias letivos.
    mensal = df.dropna(subset=cols, how="all").groupby(["Escola", "Mês"]).agg(
        {**{c: "sum" for c in cols}, "Dias letivos": "max"}
    )
    periodo = mensal.groupby("Escola").sum()
    heat = periodo[cols].div(periodo["Dias letivos"], axis=0).round(1).fillna(0)
    fig = px.imshow(
        heat,
        color_continuous_scale="YlOrRd",
        aspect="auto",
        labels=dict(x="Tipo de refeição", y="Escola", color="Refeições/dia"),
        title="Média diária de refeições por escola",
    )
    fig.update_layout(height=max(400, 22 * len(heat)))
    return fig


def grafico_evolucao_mensal(df: pd.DataFrame) -> go.Figure:
    """Total de refeições por mês, empilhado por tipo. Meses sem nenhum
    lançamento ficam de fora."""
    cols = [c for c in REFEICOES if c in df.columns]
    mensal = df.groupby("Mês")[cols].sum(min_count=1).dropna(how="all")
    meses = ordenar_meses(mensal.index)
    fig = px.bar(
        mensal.loc[meses].reset_index(), x="Mês", y=cols,
        color_discrete_map=CORES_REFEICOES,
        title="Total de refeições por mês",
    )
    fig.update_layout(xaxis_title="", yaxis_title="Refeições", legend_title="Refeição")
    fig.update_xaxes(
        tickmode="array", tickvals=meses, ticktext=rotulos_curtos(meses)
    )
    fig.update_yaxes(tickformat=",.0f")
    return fig


def rotulos_curtos(meses: list) -> list:
    """"Fevereiro/2026" vira "Fev" (ou "Fev/26" se houver mais de um ano)."""
    anos = {m.split("/")[-1] for m in meses}
    return [m[:3] + (f"/{m[-2:]}" if len(anos) > 1 else "") for m in meses]


_CORES_CONFORMIDADE = {
    "Conforme": "#4C9BE8",
    "Não conforme": "#F58518",
    "Não avaliável": "#B0B0B0",
}


def status_fnde_por_turma(df: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por turma (não por turma/mês): não conforme se falhou em
    qualquer mês do filtro."""
    return (
        df.groupby(["Conjunto", "Período", "Escola", "Categoria"])["Conforme FNDE (Art. 14)"]
        .apply(_status_fnde_por_escola)
        .reset_index(name="Status")
    )


def grafico_conformidade_fnde(df: pd.DataFrame) -> go.Figure:
    """Quantidade de turmas conformes/não conformes/não avaliáveis por categoria,
    segundo o mínimo de refeições do Art. 14 da Resolução CD/FNDE nº 26/2013."""
    contagem = (
        status_fnde_por_turma(df)
        .groupby(["Categoria", "Status"], as_index=False)
        .size()
        .rename(columns={"size": "Turmas"})
    )
    fig = px.bar(
        contagem, x="Categoria", y="Turmas", color="Status",
        color_discrete_map=_CORES_CONFORMIDADE,
        category_orders={"Status": list(_CORES_CONFORMIDADE.keys())},
        title="Conformidade FNDE (Art. 14) por categoria",
    )
    fig.update_layout(xaxis_title="", xaxis_tickangle=-30)
    return fig


def _status_fnde_por_escola(serie: pd.Series) -> str:
    """Resume várias turmas de uma escola num único status: uma turma não
    conforme já marca a escola inteira, senão conforme só se todas avaliáveis
    estiverem ok, senão não avaliável."""
    if (serie == False).any():  # noqa: E712
        return "Não conforme"
    if serie.notna().any() and serie.dropna().all():
        return "Conforme"
    return "Não avaliável"


def grafico_mapa_escolas(df: pd.DataFrame) -> go.Figure:
    """Mapa com uma marcação por escola (requer colunas latitude/longitude já
    casadas via localizacao.py), colorida pela conformidade FNDE (Art. 14) e
    com o tamanho proporcional ao total de refeições servidas."""
    status = (
        df.groupby("Escola")["Conforme FNDE (Art. 14)"]
        .apply(_status_fnde_por_escola)
        .rename("Status FNDE")
    )
    cols_refeicoes = [c for c in REFEICOES if c in df.columns]
    agregado = df.groupby(
        ["Escola", "Polo", "latitude", "longitude"], as_index=False
    ).agg(
        **{
            "Total de refeições": ("Total de refeições", "sum"),
            "Conjunto": ("Conjunto", lambda s: " / ".join(sorted(set(s)))),
            **{c: (c, "sum") for c in cols_refeicoes},
        }
    )
    agregado = agregado.merge(status, on="Escola")

    fig = px.scatter_map(
        agregado,
        lat="latitude", lon="longitude",
        color="Status FNDE", size="Total de refeições",
        hover_name="Escola",
        hover_data={
            "Polo": True, "Conjunto": True, "Total de refeições": True,
            **{c: True for c in cols_refeicoes},
            "latitude": False, "longitude": False,
        },
        color_discrete_map=_CORES_CONFORMIDADE,
        category_orders={"Status FNDE": list(_CORES_CONFORMIDADE.keys())},
        zoom=10.5, height=650,
        title="Escolas no mapa",
    )
    fig.update_layout(map_style="carto-darkmatter", margin=dict(l=0, r=0, t=40, b=0))
    return fig


def grafico_dados_faltantes(df: pd.DataFrame) -> go.Figure:
    """Quantidade de valores ausentes por coluna de refeição (indica meses/tipos sem oferta)."""
    cols = [c for c in REFEICOES if c in df.columns]
    faltantes = pd.DataFrame(
        {
            "Refeição": cols,
            "Escolas sem registro": [df.loc[df[c].isna(), "Escola"].nunique() for c in cols],
        }
    )
    fig = px.bar(
        faltantes, x="Refeição", y="Escolas sem registro", color="Refeição",
        color_discrete_map=CORES_REFEICOES,
        title="Escolas sem registro em alguma turma/mês, por refeição",
    )
    fig.update_layout(showlegend=False, xaxis_title="")
    return fig


def grafico_perfil_escola(linha: pd.Series) -> go.Figure:
    """Composição das refeições de uma única escola (donut)."""
    cols = [c for c in REFEICOES if c in linha.index and pd.notna(linha[c])]
    fig = px.pie(
        names=cols, values=[linha[c] for c in cols],
        color=cols, color_discrete_map=CORES_REFEICOES,
        hole=0.55, title="Composição de refeições da escola",
    )
    fig.update_traces(textinfo="percent+label")
    return fig


def media_diaria_por_escola_mes(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega do grão turma/mês para escola/mês e recalcula a média/dia.

    Somar a coluna ``Média/dia`` entre turmas/meses infla a escola (era o bug
    do gráfico Escola x polo x geral). Aqui soma os totais e divide pelos dias
    letivos do mês (máximo entre as turmas — são sempre iguais no mesmo
    escola/mês), obtendo uma média/dia por escola/mês comparável."""
    cols = [c for c in REFEICOES if c in df.columns]
    chaves = [c for c in ["Mês", "Escola", "Polo", "Período"] if c in df.columns]
    if not chaves:
        return pd.DataFrame()
    agregado = df.groupby(chaves, as_index=False).agg(
        **{c: (c, lambda s: s.sum(min_count=1)) for c in cols},
        **({"Dias letivos": ("Dias letivos", "max")} if "Dias letivos" in df.columns else {}),
    )
    dias = agregado.get("Dias letivos")
    for c in cols:
        media = f"Média/dia - {c}"
        agregado[media] = (agregado[c] / dias).round(1) if dias is not None else pd.NA
    total = agregado[cols].sum(axis=1, min_count=1) if cols else pd.NA
    agregado["Média/dia - Total"] = (total / dias).round(1) if dias is not None else pd.NA
    return agregado


def media_diaria_periodo(df: pd.DataFrame) -> pd.Series:
    """Média de refeições/dia de cada escola no período: total ÷ dias letivos
    dos meses com algum lançamento. É a única definição usada nos cartões."""
    mensal = media_diaria_por_escola_mes(df)
    cols = [c for c in REFEICOES if c in mensal.columns]
    mensal = mensal.dropna(subset=cols, how="all")
    total = mensal[cols].sum(axis=1).groupby(mensal["Escola"]).sum()
    return total / mensal.groupby("Escola")["Dias letivos"].sum()


def grafico_comparacao_escola(linhas_escola: pd.DataFrame, df: pd.DataFrame) -> go.Figure:
    """Compara a média/dia da escola com a média do polo e a média geral, por mês.

    Tudo no grão escola/mês (ver ``media_diaria_por_escola_mes``) e restrito ao
    mesmo período da escola (Integral ou Parcial), para não misturar escalas
    muito diferentes. Cada faceta é um tipo de refeição, com um grupo de barras
    por mês."""
    escola = linhas_escola["Escola"].iloc[0] if "Escola" in linhas_escola.columns else "Escola"
    polo = linhas_escola["Polo"].iloc[0] if "Polo" in linhas_escola.columns else None
    periodo = linhas_escola["Período"].iloc[0] if "Período" in linhas_escola.columns else None

    base = df
    if "Período" in df.columns and pd.notna(periodo):
        base = df.loc[df["Período"] == periodo]
    base = media_diaria_por_escola_mes(base)
    media_cols = [f"Média/dia - {c}" for c in REFEICOES if f"Média/dia - {c}" in base.columns]
    rotulos = [c.replace("Média/dia - ", "") for c in media_cols]

    meses = ordenar_meses([m for m in linhas_escola["Mês"].dropna().unique()]) if "Mês" in linhas_escola.columns else []
    escola_mes = base.loc[base["Escola"] == escola].set_index("Mês") if not base.empty else pd.DataFrame()
    nome_escola = str(escola)
    nome_polo = f"Média do {polo} ({periodo})" if polo and periodo else f"Média do {polo}" if polo else "Média do polo"
    nome_geral = f"Média geral ({periodo})" if periodo else "Média geral"

    registros = []
    for mes in meses:
        vals_escola = [escola_mes.loc[mes, c] if mes in getattr(escola_mes, "index", []) else pd.NA for c in media_cols]
        polo_vals = base.loc[(base["Polo"] == polo) & (base["Mês"] == mes), media_cols].mean() if polo else pd.Series(dtype=float)
        geral_vals = base.loc[base["Mês"] == mes, media_cols].mean()
        for rot, ve, vp, vg in zip(
            rotulos, vals_escola,
            [polo_vals.get(c, pd.NA) for c in media_cols],
            [geral_vals.get(c, pd.NA) for c in media_cols],
        ):
            registros.append({"Mês": mes, "Refeição": rot, "Média/dia": ve, "Referência": nome_escola})
            registros.append({"Mês": mes, "Refeição": rot, "Média/dia": vp, "Referência": nome_polo})
            registros.append({"Mês": mes, "Refeição": rot, "Média/dia": vg, "Referência": nome_geral})
    comparacao = pd.DataFrame(registros)
    titulo_periodo = f" — {periodo}" if periodo else ""
    fig = px.bar(
        comparacao, x="Mês", y="Média/dia", color="Referência",
        facet_col="Refeição", facet_col_wrap=1, barmode="group", facet_row_spacing=0.07,
        category_orders={
            "Mês": meses, "Refeição": rotulos,
            "Referência": [nome_escola, nome_polo, nome_geral],
        },
        title=f"Escola x média do polo x média geral por mês{titulo_periodo} (refeições/dia)",
    )
    fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    fig.update_layout(height=800)
    fig.update_xaxes(title="", tickmode="array", tickvals=meses, ticktext=rotulos_curtos(meses))
    return fig

# Changelog

## 2026-12-03

- Janeiro passou a ser mês de exceção: não tem avaliação de conformidade FNDE, pois a
  Fundação Municipal de Saúde é responsável pela alimentação nos cursos de férias.
  As refeições de janeiro continuam nos totais.

## 2026-11-29

- "Regime" passou a se chamar "Período".
- "Conjunto" mostra só o tipo de unidade, sem repetir Integral/Parcial.
- Novo filtro de Período na barra lateral.
- Novo filtro de Território (Divisão por Território 2026).
- Indicadores centralizados nos cartões.

## 2026-11-28

### Corrigido: dados corretos exibidos de forma errada
- Matriculados não são mais somados mês a mês (contam uma vez por escola em cada conjunto).
- O mapa de calor mostra o total do período dividido pelos dias letivos, em vez de somar médias.
- A conformidade FNDE conta turmas, não registros de turma/mês.
- Meses sem nenhuma refeição lançada não são mais marcados como "não conforme".
- Os cartões de acompanhamento e os dados faltantes contam escolas, não registros.
- O ranking não quebra quando o filtro tem 5 escolas ou menos.
- A média/dia usa um só cálculo: total dividido pelos dias letivos dos meses com
  lançamento. Os cartões gerais mostram a média entre as escolas, por isso os valores
  mudaram em relação à versão anterior.

### Corrigido: design
- Os números dos cartões não são mais cortados; os cartões quebram de linha.
- O ranking aparece em ordem de total, com o nome de todas as escolas.
- Cada polo tem a mesma cor em todos os gráficos.
- A comparação escola × polo × geral ficou legível no celular (uma refeição por faixa).
- A conformidade usa azul e laranja no lugar de verde e vermelho.
- Números dos textos e gráficos seguem o padrão brasileiro.

### Alterado
- Alertas de FNDE e de denúncia no topo da Visão geral, com link para a página de conformidade.
- Cada página tem título próprio e mostra o recorte filtrado.
- A composição percentual mostra as mesmas escolas do ranking.
- No celular, o botão da barra lateral mostra "Menu e filtros" e o título é menor.
- A página é marcada como `pt-BR`.

### Adicionado
- Gráfico de total de refeições por mês.
- No mapa, tabela opcional com as escolas não conformes.
- `src/ui.py`, com os componentes de cartões e gráficos.

### Removido
- Gráfico "Dias letivos × Total de refeições".

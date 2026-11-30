# Plano: nova versão da dashboard de Alimentação Escolar

## 1. Objetivo

Substituir o Streamlit e a planilha do Google Sheets por um sistema próprio:

- frontend em **SvelteKit + Tailwind CSS**, publicado no **Vercel**;
- banco **SQL em um servidor**, que passa a ser a fonte oficial dos dados;
- **formulários no site** para o preenchimento mensal, feito por cada escola ou pela equipe central;
- **sistema de usuários** com login e permissões;
- **Alembic** para versionar e alterar as tabelas.

Definido: o banco roda em Docker em um servidor mantido pelo responsável do projeto; a consulta continua pública por enquanto; as refeições contam **pratos servidos**.

## 2. Arquitetura

```
Navegador ──> SvelteKit (Vercel) ──HTTPS──> API FastAPI ──> PostgreSQL
                                            └──── mesmo servidor ────┘
```

| Camada | Escolha | Motivo |
|---|---|---|
| Frontend | SvelteKit (Svelte 5, TypeScript), Tailwind CSS, `adapter-vercel` | Pedido; formulários nativos com validação no servidor |
| API | FastAPI + Pydantic | O Alembic é Python, e as regras atuais (FNDE, médias) são reaproveitadas |
| Banco | PostgreSQL | SQL robusto, com bom suporte no Alembic |
| ORM e migrações | SQLAlchemy 2 + Alembic | Pedido |
| Gráficos | Apache ECharts | Funciona bem no celular |
| Mapa | MapLibre GL | Mesmo motor do mapa atual |
| Servidor | Docker Compose: `postgres` (com volume persistente), `api`, `caddy` (HTTPS) | Simples de instalar e restaurar |

Decisões:

- O navegador fala só com o SvelteKit, que chama a API pelo lado do servidor. Assim não há CORS e o token não fica exposto no navegador.
- O PostgreSQL **não** fica aberto para a internet.
- Os tipos do frontend são gerados a partir do OpenAPI da API.

## 3. Estrutura do repositório

```
backend/
  app/            main.py, db.py, models/, schemas/, routers/, services/
  alembic/        env.py, versions/
  scripts/        importar_planilha.py
  tests/
frontend/
  src/routes/     (publico)/, (restrito)/preencher/, (restrito)/admin/
  src/lib/        componentes/, graficos/, api/
deploy/           compose.yaml, Caddyfile, backup.sh
src/              Streamlit atual (removido só no fim)
```

O código novo fica em pastas separadas, e o Streamlit continua no ar até a virada.

## 4. Banco de dados

| Tabela | Campos principais | Regra |
|---|---|---|
| `polo` | id, nome | nome único |
| `territorio` | id, nome | nome único |
| `categoria` | id, nome, grupo, eh_creche, ordem | as 6 categorias atuais |
| `escola` | id, nome, conjunto, periodo, polo_id, territorio_id (opcional), latitude, longitude, ativa | nome único |
| `escola_categoria` | escola_id, categoria_id, ativa | define as linhas do formulário |
| `registro_mensal` | id, escola_id, ano, mes, dias_letivos, matriculados, visita_tecnica, checklist, reuniao, denuncia, status, versao, criado_por, atualizado_por, enviado_em | único por escola, ano e mês |
| `mes_referencia` | ano, mes, aberto, prazo (opcional) | único por ano e mês |
| `refeicao` | registro_id, categoria_id, desjejum, lanche, almoco, janta | único por registro e categoria; inteiros ≥ 0 ou nulos |
| `usuario` | id, nome, email, senha_hash (nulo até o primeiro acesso), papel, ativo, ultimo_acesso | e-mail único, sem diferenciar maiúsculas |
| `sessao` | id, usuario_id, token_hash, criada_em, expira_em, revogada_em | permite encerrar acessos |
| `token_acesso` | id, usuario_id, tipo, token_hash, expira_em, usado_em | convite e troca de senha, uso único |
| `usuario_escola` | usuario_id, escola_id | uma escola pode ter vários usuários, e um usuário várias escolas |
| `historico` | id, usuario_id, tabela, registro_id, antes, depois, quando | toda alteração |

Princípios:

- **Vazio é diferente de zero.** Nulo significa "não lançado"; zero significa "não houve refeição".
- **Totais, médias e conformidade não são gravados.** A API calcula a partir dos dados brutos.
- Período e conjunto ficam na escola, porque hoje nenhuma escola tem mais de um. Se isso mudar, uma migração move o campo.
- `status` do registro: `rascunho` ou `enviado`. Só os enviados entram nos indicadores.
- `versao` detecta duas pessoas editando o mesmo registro, como a escola e a equipe central.

## 5. Alembic

- Primeira migração cria o esquema; a segunda insere categorias, polos e territórios.
- Fluxo de mudança: alterar o modelo → `alembic revision --autogenerate` → **revisar o arquivo** → testar `upgrade` e `downgrade` → commit.
- O autogenerate não detecta renomeações (gera apagar e criar). Renomeações são escritas à mão.
- Na implantação: backup, depois `alembic upgrade head`, depois subir a API.
- A integração contínua roda `upgrade head` em um banco vazio e `alembic check`.

## 6. Migração da planilha

Script `importar_planilha.py`, que reaproveita a leitura de [src/data.py](src/data.py).

1. Salvar uma cópia em CSV das três abas, com a data. O script lê dessa cópia.
2. Rodar em modo de simulação e gerar um relatório de conflitos.
3. Corrigir os conflitos com quem preenche a planilha.
4. Importar em uma única transação. Rodar de novo não pode duplicar dados.
5. Conferir os resultados contra a dashboard atual.

Também são migrados os territórios ([src/territorios.py](src/territorios.py)) e as coordenadas ([src/localizacao.py](src/localizacao.py)). Com isso, o site deixa de consultar o GeoSIG a cada acesso.

### Conflitos já encontrados (30/11/2026)

| Caso | Tratamento proposto |
|---|---|
| E.M. Helena Antipoff, março: duas linhas de "E.F. 1º e 2º ciclo" | Confirmar se uma é de outra categoria |
| E.M. Noronha Santos: matriculados diferentes entre turmas no mesmo mês (9 casos) | Confirmar o valor correto |
| Marcação de visita ou checklist difere entre turmas (3 casos) | Marcar a escola se qualquer turma estiver marcada, como hoje |
| 53 linhas sem dias letivos | Importar como nulo |
| 19 creches comunitárias sem território | Manter sem território |
| 53 escolas com mais almoços por dia que matriculados | Esperado, porque a contagem é de pratos. Importar como está |

### Números de conferência

Retrato atual, a recalcular no dia da importação: 117 escolas, 2.059 linhas, fevereiro a outubro de 2026, 28.977 matriculados, 10.564.552 refeições; turmas conformes 152, não conformes 31, não avaliáveis 72.

## 7. Formulários

### Preenchimento mensal (tela principal)

Há dois caminhos para o mesmo formulário:

- **Escola:** entra e vê direto os meses pendentes das suas escolas.
- **Equipe central:** vê as pendências de todas, filtra por território ou polo e preenche ou corrige qualquer escola. O registro guarda quem fez cada alteração.

Passos:

1. Escolher o mês (e a escola, quando houver mais de uma).
2. Informar dias letivos e matriculados (sugeridos a partir do mês anterior, para confirmação).
3. Preencher uma grade de categoria × refeição, em **pratos servidos**. No celular, um bloco por categoria.
4. Marcar visita técnica, checklist, reunião e denúncia.
5. Salvar rascunho ou enviar.

Depois de enviado, a escola pode corrigir enquanto o mês estiver aberto. A equipe central fecha o mês e pode reabri-lo.

Validações:

| Regra | Ação |
|---|---|
| Número negativo ou não inteiro | bloqueia |
| Dias letivos fora de 0 a 31, ou acima dos dias do mês | bloqueia |
| Refeições lançadas sem dias letivos | bloqueia o envio |
| Valor muito diferente do mês anterior | avisa |
| Outra pessoa alterou o registro durante a edição | avisa, sem sobrescrever |

### Cadastros (administrador)

Escolas, categorias por escola, polos, territórios e usuários. Escolas e usuários são desativados, nunca apagados. A equipe central também abre e fecha os meses.

## 8. Telas de consulta

Paridade com o site atual:

- **Visão geral:** alertas, indicadores, acompanhamento, evolução mensal, polo, tipo, ranking, composição, dados faltantes, mapa de calor e tabela.
- **Resumo por escola:** indicadores, composição e comparação com polo e média geral.
- **Conformidade FNDE:** resumo por turma e listas de não conformes e não avaliáveis.
- **Mapa:** escolas por situação.
- **Filtros:** mês, conjunto, período, território, polo, categoria e escola, guardados na URL para compartilhar a visão.
- **Acesso:** estas telas são públicas por enquanto. A opção `CONSULTA_PUBLICA` permite exigir login no futuro sem mudar o código.

Novo: painel de **pendências de preenchimento** por mês e exportação em CSV.

Os textos passam a dizer **pratos**: "pratos por dia" e "pratos por matriculado".

As regras de agregação atuais viram testes antes de serem portadas: matriculados contados uma vez por escola, média por dia sobre meses com lançamento, e mês sem refeição não avaliado.

## 9. Usuários, login e segurança

### Papéis

| Papel | Consultar | Preencher | Administrar |
|---|---|---|---|
| Visitante (sem login) | dados públicos | — | — |
| Escola | dados públicos e o histórico das suas escolas | suas escolas, em meses abertos | — |
| Equipe central | tudo, inclusive denúncias | todas as escolas | meses e usuários de escola |
| Administrador | tudo | todas as escolas | cadastros e todos os usuários |

### Fluxos

- **Criação de conta:** feita pela equipe central ou pelo administrador, sem cadastro aberto. Aceita criação em lote por CSV.
- **Primeiro acesso:** link de convite de uso único, no qual a pessoa define a senha.
- **Esqueci a senha:** link com prazo curto, enviado por e-mail. Sem serviço de e-mail, a equipe gera o link e entrega à pessoa.
- **Login e saída:** e-mail e senha, com opção de encerrar todas as sessões.
- **Desativação:** bloqueia o acesso e encerra as sessões, mantendo o histórico.
- **Primeiro administrador:** criado por um comando no servidor.

### Funcionamento

- A API é a única que autentica. Ela gera um token de sessão aleatório e grava só o hash no banco.
- O SvelteKit guarda o token em cookie `httpOnly`, `Secure` e `SameSite=Lax`, e o repassa à API.
- A sessão expira por inatividade e por tempo máximo.
- As permissões são conferidas **na API**, em cada requisição, incluindo o vínculo do usuário com a escola.

### Segurança

- Senhas com Argon2 e limite de tentativas de login.
- As rotas públicas têm respostas próprias, **sem denúncias**, histórico ou dados de usuários.
- Segredos em variáveis de ambiente, fora do Git.
- LGPD: dos alunos, apenas totais; dos usuários, só nome, e-mail e papel.
- Backup diário do banco, com cópia fora do servidor e **teste de restauração**.
- Testes de permissão: uma escola não altera nem vê dados restritos de outra.

## 10. Etapas

| # | Etapa | Pronto quando |
|---|---|---|
| 1 | Base: pastas, Docker Compose, FastAPI, Alembic, SvelteKit, integração contínua | sobe localmente com um comando |
| 2 | Modelos (inclusive usuários), migrações e importação | números de conferência batem |
| 3 | API de consulta pública e regras portadas | testes das regras passam |
| 4 | Telas de consulta | mesmos valores do site atual, em desktop e celular |
| 5 | Login, convites, troca de senha e permissões | testes de permissão passam |
| 6 | Formulários, pendências, abertura de meses e histórico | um mês preenchido por uma escola e outro pela equipe central |
| 7 | Implantação no servidor e no Vercel, backup | HTTPS ativo e restauração testada |
| 8 | Piloto com poucas escolas | um ciclo mensal sem erro de dados |
| 9 | Contas para todas as escolas e virada: planilha só leitura, Streamlit desligado | todos preenchendo no site |

Antes da virada, a planilha continua sendo a fonte oficial e a importação é repetida. Depois, **só o site recebe dados**, para não existirem duas versões.

## 11. Riscos

| Risco | Como reduzir |
|---|---|
| Resistência a trocar a planilha | formulário parecido com ela e piloto antes da virada |
| Escolas com dificuldade de acesso | convite simples e equipe central preenchendo quando preciso |
| Perda de dados no servidor | backup externo e restauração testada |
| Números diferentes do site atual | testes de conferência nas etapas 2 a 4 |
| Falha no servidor | backup externo automático e restauração documentada |
| Termos do plano do Vercel | confirmar qual plano permite uso por órgão público |

## 12. Perguntas em aberto

| Pergunta | Padrão adotado se não houver resposta |
|---|---|
| Todas as escolas têm um e-mail para o login? | sim |
| Há serviço de e-mail (SMTP) para convites e senhas? | não no início; a equipe gera os links |
| Há prazo mensal e aprovação dos envios? | sem aprovação, com prazo opcional e histórico |
| Existe login institucional (Google ou Microsoft)? | e-mail e senha |
| Haverá domínio próprio? | subdomínio para a API |

## Fora do escopo desta versão

Aplicativo nativo, preenchimento sem internet, dados nutricionais e integração com outros sistemas.

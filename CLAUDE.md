# Contexto do projeto

Projeto de portfólio: reimplementação da arquitetura de RAG para tarefas analíticas publicada pela Grab
(artigo: https://engineering.grab.com/transforming-the-analytics-landscape-with-RAG-powered-LLM).
Sistema de relatórios analíticos automáticos e investigação de fraude, com LLM e RAG.

Objetivo: usar o projeto na candidatura a uma vaga de Engenheiro de Software Júnior (Python, IA, automação),
que pede Python, APIs REST, SQL e NoSQL, RAG, busca vetorial, agentes de IA, Git e, como diferencial, AWS.

Sobre o autor: estudante de Ciência da Computação, foco em dados e IA. Está aprendendo enquanto constrói,
então explique as decisões técnicas e prefira código simples e legível a soluções rebuscadas.

## Ideia central

A IA não gera SQL livre. Existe um catálogo de consultas prontas e validadas; o RAG escolhe qual consulta
executar a partir da pergunta em linguagem natural, o sistema executa nos dados reais e o LLM resume o resultado.
Isso deixa o sistema seguro, auditável e sem dados inventados.

## Componentes

1. **Data-Arks**: API FastAPI em que cada consulta SQL ou função Python vira um endpoint.
   Cada consulta tem nome, descrição em linguagem natural, parâmetros e SQL.
   Meta: 15 a 20 consultas. Exemplos: `transacoes_suspeitas_por_conta`, `volume_diario_por_tipo`,
   `contas_com_muitos_destinos`, `valores_fora_do_padrao`, `resumo_fraudes_semana`.
2. **Spellvault**: repositório de prompts fora do código (YAML ou tabela SQLite), com nome, versão e texto.
   Exemplos: `resumo_relatorio_semanal`, `explicar_investigacao_fraude`.
3. **Report Summarizer**: em horário agendado, executa as consultas de um relatório, gera o resumo com o LLM
   e publica no Slack os dados mais o resumo.
4. **Bot A***: investigação sob demanda no Slack. O RAG compara a pergunta com as descrições do catálogo,
   escolhe as consultas mais relevantes, extrai parâmetros (ex.: ID da conta), executa e resume.

Fluxo do bot:
```
Slack -> Bot A* -> RAG escolhe consultas no catálogo
                -> Data-Arks executa no banco
                -> Spellvault fornece o prompt
                -> LLM resume -> resposta no Slack
```

## Dados

Dataset PaySim (Kaggle): transações simuladas de dinheiro móvel com rótulo de fraude.
Usar uma amostra (cerca de 200 mil linhas) carregada no SQLite. Não versionar o CSV original no Git.

## Stack

| Parte | Tecnologia |
|---|---|
| Data-Arks | Python, FastAPI, Pydantic, SQLite (Postgres depois) |
| Spellvault | YAML ou tabela SQLite, versionado |
| RAG sobre o catálogo | sentence-transformers (modelo multilíngue local) + ChromaDB |
| LLM | API do Claude ou da OpenAI |
| Entrega | Slack Bolt para Python |
| Agendamento | APScheduler |
| Exploração | pandas, notebook |
| Testes | pytest |
| Depois | Docker, AWS Lambda + EventBridge |

## Restrições do ambiente

- Desenvolvimento no Windows, com `venv` do Python. **Sem Docker no computador atual**: o Docker entra depois,
  em outro PC. Não dependa de Docker para rodar nada agora.
- Toda configuração (chaves de API, caminhos, URL do banco, tokens do Slack) fica no `.env`, lido com python-dotenv.
  Manter um `.env.example` sem segredos. Nunca commitar o `.env`.
- Usar `pathlib` e caminhos relativos, nada de caminhos fixos do Windows, para o projeto rodar igual no Linux/Docker.
- Manter o `requirements.txt` sempre atualizado.

## Ordem de construção

1. Baixar o PaySim, explorar com pandas e carregar a amostra no SQLite.
2. Escrever as consultas e montar o Data-Arks.
3. Montar o Spellvault com 2 ou 3 prompts.
4. Report Summarizer, testado no terminal antes de ligar ao Slack.
5. Bot A* com RAG sobre o catálogo.
6. Integração com o Slack.
7. README com diagrama, GIF do bot e seção de decisões de projeto.

## README

Deixar claro que é uma reimplementação da arquitetura publicada pela Grab, com link para o artigo,
e explicar por que a IA escolhe consultas prontas em vez de gerar SQL.

## Convenções

- Código e nomes em português ou inglês, mas consistentes dentro do projeto.
- Commits pequenos e descritivos.
- Funções curtas, com type hints.

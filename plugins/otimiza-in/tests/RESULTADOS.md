# Registro de validação

## 0.22.2 — 13/12/2026

Atualização da apresentação, das referências de versão e do guia de uso. A matriz mantém 39 cenários por ambiente, sem transferir resultados de conversas de versões anteriores. A conferência dos dados de apresentação não equivale à inspeção visual da página em cada aplicativo.

## 0.22.1 — 12/12/2026

Em Windows e Python 3.12, 53 testes automatizados passaram. Dez testes adicionais cobrem leitura de UTF-8 por entrada padrão, quebras LF e CRLF, limites, rejeição de entrada ambígua, migração e validação fora da pasta do pacote, métricas e coerência da identificação de versão. Os subprocessos desses testes usam a biblioteca padrão sem carregar pacotes de terceiros. Test-Json aprovou os dois exemplos correntes.

A matriz contém 39 cenários por ambiente. Os registros de conversas novas permanecem NAO_EXECUTADO. Um teste de processo fora da pasta de instalação não equivale a uma sessão de Work na nuvem ou a uma execução no aplicativo móvel.

## 0.22.0 — 12/12/2026

Em cópia local do pacote, 43 testes automatizados passaram, incluindo os 30 casos já existentes e 13 novas verificações de preferências, estados históricos, auditoria, agrupamento, duplicatas, divergências, janelas, valores ausentes, execução por linha de comando e estrutura dos cenários. Test-Json também aceitou os exemplos de estado 2.2.0 e auditoria 2.1.0.

A matriz atual tem 35 cenários para cada um de três ambientes. Os registros iniciam como NAO_EXECUTADO. Testes do código não representam execuções do modelo em conversas novas, nem comprovam mudança de distribuição no LinkedIn. As seções seguintes são históricas.

## 0.21.0 — 30/11/2026

A suíte Python executou 30 testes com sucesso, incluindo os quatro comandos do utilitário. O Test-Json do PowerShell também aceitou os exemplos atuais de estado e auditoria contra seus respectivos schemas.

A regressão de auditoria parcial cobre dez critérios fora do recorte, uma pendência essencial, uma falha observada e um post longo cuja abertura foi o único item examinado. A regressão de integridade aceita o original e rejeita outra redação com o mesmo comprimento. A de retomada grava e relê um estado com fontes citadas e consultadas; preserva campos, rascunho e preferência por referências sem links. A migração foi exercitada com estados 1.3.0 e 2.0.0.

Os 23 cenários conversacionais têm materiais e registros independentes para Chat, Work e Codex. O teste de estrutura da matriz não executa o modelo. Não houve execução desses cenários em conversas limpas da versão 0.21.0 nesta atualização. As observações históricas abaixo pertencem às versões indicadas.

## Histórico de 0.20.0 e 0.20.1

Data da revisão: 01/11/2026, America/Sao_Paulo.

- 23 testes automatizados da suíte test_editorial.py passaram em 0.20.0 e novamente em 0.20.1, incluindo subcasos dos limiares de atenção e a execução real dos quatro comandos do helper. validate-audit permanece somente para testes internos e leitura histórica.
- Os exemplos correntes de auditoria e estado passaram também no validador independente Test-Json do PowerShell.
- O ZIP fornecido pelo usuário e o pacote instalado 0.19.2 contêm os mesmos textos, desconsiderando somente diferenças de quebras de linha.
- Fonte atual confirmada pelo Plugin Creator: 0.19.2. A atualização preserva identidade, apresentação, prompts, país de distribuição e ausência de servidores MCP.
- A regra de ativação e sua configuração foram verificadas estaticamente. O histórico relata a exceção de descoberta no Work; não há reprodução desse diagnóstico nesta suíte.

## Matriz comportamental histórica de 0.20.1

Os 18 cenários de behavioral-cases.json são um roteiro reproduzível, não resultados automáticos de modelos. Seus campos NAO_EXECUTADO indicam que a matriz completa por ambiente não foi executada. A versão 0.20.1 acrescenta casos para complementação, atualização temporal, universo fechado e auditoria somente textual.

## Execuções observadas no Work, versão 0.20.0

- Geração com artigo anexado e fontes fornecidas: post com 2.183 pontos de código Unicode, exatamente três hashtags, duas em português e uma em inglês. A resposta distinguiu relato de workshop, recomendações e achados históricos, com limites de acesso às fontes. Não houve publicação em rede social.
- /debug de alegação de redução de erros em 70% sem evidência: resposta textual com NÃO PRONTO e REVISAR ANTES DE PUBLICAR, mantendo a alegação e a pendência identificáveis.
- Exportação de estado pedida no mesmo teste: texto de 69 pontos de código preservado integralmente, estado PENDENTE, fase RASCUNHO e pendência essencial explícita. O JSON de estado passou também no helper local.

Essas execuções não comprovam toda a matriz de Chat, Work e Codex. O pedido posterior retirou a geração de JSON de auditoria do fluxo em 0.20.1; a exportação de estado continua separada.

O artigo sobre governança de IA em saúde mental fornecido nesta revisão é material para teste de geração. Seu conteúdo integral não foi incorporado ao pacote distribuído. O cenário exige três hashtags, duas em português e uma em inglês, além de fidelidade, atribuição e preservação de limitações.

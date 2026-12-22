# AnvisaLegis | Auditoria 2.3.1

Consulte atos da Anvisa, reconstrua a redação aplicável em uma data e organize requisitos e prazos por dispositivo.

**12 habilidades** · [Instalação e atualização](DISTRIBUICAO.md) · [Histórico](CHANGELOG.md)

## Como começar

Informe tipo, número e ano do ato, data de referência e pergunta. Escolha entre pesquisa em fontes oficiais e análise restrita aos documentos anexados. Selecione **AnvisaLegis | Auditoria** e use `/menu` para consultar os atalhos ou `/versao` para conferir a versão. Você também pode escrever o pedido em linguagem natural.

> /vigencia Reconstrua a redação deste artigo na data indicada. Cite os atos que o alteraram e destaque as fontes pendentes.

## Funcionalidades · AnvisaLegis | Auditoria 2.3.1

- /integral — **Auditoria integral**. Examine cada dispositivo e registre a cobertura da norma e dos anexos.
- /comparar — **Comparação normativa**. Compare redações e diferencie renumerações de mudanças nos requisitos.
- /anexos — **Anexos e listas**. Confira listas, tabelas, unidades, adendos e notas de cada versão.
- /prazos — **Prazos regulatórios**. Confirme o marco inicial, a regra de contagem e as exceções de cada prazo.
- /consulta — **Consulta normativa**. Localize atos, publicações e fontes oficiais ou explore o portal AnvisaLegis.
- /exportar — **Exportação regulatória**. Gere relatórios, planilhas e arquivos JSON e confira a consistência dos dados.
- /extrair — **Extração normativa**. Extraia obrigações, vedações, exceções, prazos e sanções por dispositivo.
- /relacoes — **Relações normativas**. Mapeie remissões e conflitos e identifique referências sem texto de destino.
- /matriz — **Matriz de compliance**. Relacione cada requisito ao destinatário, ao fundamento e ao controle proposto.
- /vigencia — **Reconstrução temporal**. Reconstrua a redação aplicável e os efeitos de cada alteração na data indicada.
- /transferir — **Integração com PharmaAI**. Prepare um registro com fontes, datas e pendências para uso no PharmaAI.
- /integridade — **Integridade documental**. Detecte páginas ausentes, duplicatas e falhas na leitura do documento.

Informe a data de referência e o ato ou anexe os documentos. Escolha consulta em fontes oficiais ou análise restrita aos anexos. Para continuar no PharmaAI Governance, use /transferir e anexe o registro ao pedido de /evidencias no outro plugin. A transferência é manual.

## Aplicações guiadas

Para controlados, comece com /consulta e use /integral para conciliar receituário e escrituração. Use /prazos para testar datas de transição, /anexos para listas e /extrair para software como dispositivo médico (SaMD).

Em /integridade, confira um arquivo da base 2.0.0 e identifique lacunas de evidência.

## Análise de dados sob demanda

- /indicadores — Calcule taxas, bases, exclusões e lacunas.
- /dashboard — Filtre rodadas e confira séries em painel local.

Use estes atalhos com /exportar. Anexe as rodadas e identifique o corte. Peça o exercício fictício Horizonte para praticar. Painéis e indicadores utilizam dados fornecidos ou validados. Nenhuma rotina recorrente é criada.

## Resultados e limites

Gere uma matriz com requisitos, destinatários, evidências e lacunas. Use /indicadores e /dashboard para comparar rodadas. Com /transferir, prepare o registro para revisão manual no PharmaAI Governance. O plugin é independente e não tem vínculo oficial com a Anvisa. Confirme as conclusões nas fontes vigentes na data de referência. A consulta externa, a leitura de anexos e a exportação de planilhas dependem do ambiente.

Consulte o [guia de indicadores e o exercício Horizonte](skills/exportar-auditoria/references/ANALISE.md). O painel HTML é local. A exportação XLSX requer XlsxWriter e openpyxl. A reconciliação opcional usa pandas.

## Exemplos para iniciar uma conversa

- Audite esta RDC artigo por artigo e extraia obrigações, vedações, exceções, prazos e sanções.
- Reconstrua a redação desta norma na data indicada e explique os efeitos de alterações, revogações e suspensões.
- Compare os atos anexos, identifique inconsistências e gere uma matriz de compliance com evidências por dispositivo.

## Exemplos por habilidade

- `/integral` — Audite somente o documento anexo e indique os dispositivos que ficaram sem análise.
- `/comparar` — Compare as duas versões e mostre o que mudou para os destinatários da norma.
- `/anexos` — Confira se a substância consta da lista e examine as exceções dos adendos anexos.
- `/prazos` — Identifique os prazos de transição e indique o que falta para calcular cada vencimento.
- `/consulta` — Localize o texto oficial da RDC nº 1.000/2025 e indique a fonte de cada conclusão.
- `/exportar` — Exporte a matriz em JSON, confira os vínculos e informe quais testes foram realizados.
- `/extrair` — Extraia os deveres e as dispensas desta norma e cite os trechos que os fundamentam.
- `/relacoes` — Confira as remissões deste ato e sinalize referências a dispositivos ausentes.
- `/matriz` — Monte uma matriz de requisitos aplicáveis à farmácia e separe as propostas de controle.
- `/vigencia` — Mostre a redação deste artigo antes e depois da alteração e indique quando passou a valer.
- `/transferir` — Prepare esta consulta para o PharmaAI e preserve as fontes, os trechos e as pendências.
- `/integridade` — Verifique a integridade dos arquivos e identifique falhas que possam mudar a conclusão.

## Estrutura e validação

Execute `python -B -m unittest discover -s tests` na raiz deste pacote. Para testar o comportamento em conversa, use [os casos de avaliação](evals/rotas.json). Confira a seleção explícita, a resposta a dados ausentes e os limites de cada pedido. Registre a versão, o resultado e os desvios. A suíte automatizada não valida o mérito de uma conclusão regulatória.

### Compatibilidade

Consulta 1.1.0 com leitura de 1.0.0. A matriz, o mapa, o registro de sessão e as partes do Analista usam seus contratos 1.0.0. O registro de intercâmbio tem versão independente 2.0.0.

## Privacidade e uso seguro

Use dados fictícios ou previamente anonimizados. Para o modo fechado use apenas os documentos escolhidos. Para o modo aberto pesquise o número do ato e a autoridade em vez do conteúdo de um caso. Evite dados pessoais em trechos de diários e anexos. Entregue registros de intercâmbio apenas com fonte previamente saneada.

O JSON de transferência pode conservar a fonte integral. O conversor recusa alguns padrões de identificação e entradas acima de 10 MiB. Confira trechos, links, campos livres e arquivos exportados antes de compartilhar.

[Bruno Corrêa Souto](https://www.linkedin.com/in/brunocsouto) · [Licenças](LICENSE) · [Privacidade](PRIVACY.md) · [Distribuição](DISTRIBUICAO.md)

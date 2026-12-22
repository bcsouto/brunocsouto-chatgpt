# AnvisaLegis | Auditoria 2.3.0

Selecione o plugin e descreva a tarefa. Os atalhos são opcionais. Use /menu para consultar esta lista e /versao para conferir a versão instalada.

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

- /indicadores — calcular taxas, bases, exclusões e lacunas.
- /dashboard — filtrar rodadas e conferir séries em painel local.

Use estes atalhos com /exportar. Anexe as rodadas e identifique o corte. Peça o exercício fictício Horizonte para praticar. Painéis e indicadores utilizam dados fornecidos ou validados. Nenhuma rotina recorrente é criada.

## Como começar

O AnvisaLegis | Auditoria ajuda a verificar qual redação de uma norma se aplicava na data de interesse. É um plugin independente, sem vínculo oficial com a Anvisa.

Para começar, informe o tipo, o número e o ano do ato, a data de referência e a sua pergunta. Peça uma pesquisa em fontes oficiais ou anexe os documentos e solicite uma análise restrita a eles. Use /menu para ver os atalhos e /versao para conferir a versão.

Audite artigo por artigo, incluindo anexos, tabelas e notas. Extraia obrigações, vedações, exceções, sanções e prazos. Compare versões, reconstrua alterações, suspensões e revogações e identifique remissões inconsistentes. A matriz de compliance registra quais dispositivos foram examinados e quais pontos continuam pendentes.

Use /exportar para obter relatórios, planilhas ou JSON. As verificações de estrutura e coerência dependem dos recursos da conversa, assim como a pesquisa externa e a leitura de arquivos. Para continuar no PharmaAI Governance, peça /transferir e anexe o registro à outra conversa. O envio é manual.

## Exemplos para iniciar uma conversa

- Audite esta RDC artigo por artigo e extraia obrigações, vedações, exceções, prazos e sanções.
- Reconstrua a redação desta norma na data indicada e explique os efeitos de alterações, revogações e suspensões.
- Compare os atos anexos, identifique inconsistências e gere uma matriz de compliance com evidências por dispositivo.

## Exemplos por habilidade

- /integral — Audite somente o documento anexo e indique os dispositivos que ficaram sem análise.
- /comparar — Compare as duas versões e mostre o que mudou para os destinatários da norma.
- /anexos — Confira se a substância consta da lista e examine as exceções dos adendos anexos.
- /prazos — Identifique os prazos de transição e indique o que falta para calcular cada vencimento.
- /consulta — Localize o texto oficial da RDC nº 1.000/2025 e indique a fonte de cada conclusão.
- /exportar — Exporte a matriz em JSON, confira os vínculos e informe quais testes foram realizados.
- /extrair — Extraia os deveres e as dispensas desta norma e cite os trechos que os fundamentam.
- /relacoes — Confira as remissões deste ato e sinalize referências a dispositivos ausentes.
- /matriz — Monte uma matriz de requisitos aplicáveis à farmácia e separe as propostas de controle.
- /vigencia — Mostre a redação deste artigo antes e depois da alteração e indique quando passou a valer.
- /transferir — Prepare esta consulta para o PharmaAI e preserve as fontes, os trechos e as pendências.
- /integridade — Verifique a integridade dos arquivos e identifique falhas que possam mudar a conclusão.

## Estrutura e validação

O manifesto portátil e o manifesto de compatibilidade mantêm a mesma identidade e apresentação. Cada módulo tem instruções e recursos locais. Os atalhos são pedidos em linguagem natural após selecionar o plugin. Não criam comandos globais. Acesso à web, leitura de anexos, geração de arquivos e execução dependem do ambiente. Não há servidor próprio, vigilância automática, envio externo ou memória garantida.

As referências técnicas consultadas em 13/12/2026 foram [Package your plugin](https://developers.openai.com/plugins/build/plugins), [Build skills](https://developers.openai.com/plugins/build/skills) e [Plugins no ChatGPT](https://help.openai.com/pt-br/articles/20001256-plugins-in-chatgpt).

Execute `python -B -m unittest discover -s tests` na raiz do pacote. Para avaliar o comportamento em chat novo, use evals/rotas.json. Em cada módulo, confira o atalho e a formulação indireta, a resposta com dados ausentes, a não ativação fora de escopo e o critério indicado. Registre versão, pedido, resultado observado e desvio. Verificação de arquivos e testes de código não demonstram por si sós a qualidade das conclusões.

## Compatibilidade

Consulta 1.1.0 com leitura de 1.0.0. A matriz, o mapa, o registro de sessão e as partes do Analista usam seus contratos 1.0.0. O registro de intercâmbio tem versão independente 2.0.0.

## Autoria

Autor: Bruno Corrêa Souto  
Site/Página: [www.linkedin.com/in/brunocsouto](https://www.linkedin.com/in/brunocsouto)


## Privacidade e uso seguro

Selecione o plugin explicitamente. Use dados fictícios ou previamente anonimizados. Para o modo fechado use apenas os documentos escolhidos. Para o modo aberto pesquise o número do ato e a autoridade em vez do conteúdo de um caso. Evite dados pessoais em trechos de diários e anexos. Entregue registros de intercâmbio apenas com fonte previamente saneada.

Consulte [condições da distribuição](DISTRIBUICAO.md).

## Edição do catálogo

**Bruno Corrêa Souto** · [LinkedIn](https://www.linkedin.com/in/brunocsouto) · [Licenças](LICENSE) · [Privacidade](PRIVACY.md)

Selecione AnvisaLegis | Auditoria pelo nome antes de usar um atalho. Use uma cópia anonimizada dos dados. Revise os resultados antes de compartilhar. A instalação não inclui conexão com o GitHub nem autorização para publicar.

**Transferência de evidências** · O JSON convertido conserva a origem integral. Remova informações restritas antes de usar. O conversor recusa alguns padrões de identificação e entradas acima de 10 MiB. Revise também trechos, links, campos livres e o CSV.

Consulte o [guia de indicadores e exercício Horizonte](skills/exportar-auditoria/references/ANALISE.md). Execute os testes na raiz com `python -B -m unittest discover -s tests`. Os testes estendidos requerem pandas, XlsxWriter e openpyxl.

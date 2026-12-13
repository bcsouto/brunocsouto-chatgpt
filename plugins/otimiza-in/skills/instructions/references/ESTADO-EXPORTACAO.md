# Estado e exportação | contrato 2.2.0

Aplique a prioridade do [núcleo](../SKILL.md). Mantenha o contexto disponível; exporte JSON somente sob pedido. Estado é um retrato recuperável do trabalho, sem promessa de memória persistente, aprovação factual ou publicação automática.

## Campos e preservação

- `fase`: ENTRADA | FONTES | ANGULOS | GERACAO | RASCUNHO | POS_GERACAO.
- `status_fontes`: PENDENTE | FORNECIDAS | AUTORAL. FORNECIDAS exige referência nomeada; AUTORAL não recebe atribuições externas. PENDENTE pode preservar referências já conhecidas enquanto outras faltam.
- `fontes_nomeadas`: cada fonte mantém `nome` e `data`, inclusive `data: null` quando desconhecida. O campo `data` preserva o valor recebido ou herdado, sem deduzir seu significado. Metadados opcionais incluem `url` pública, `identificador`, `localizacao` (página, seção ou dispositivo), `data_publicacao`, `data_consulta` e `procedencias`. Esta lista aceita `CITADA_NO_MATERIAL` e `CONSULTADA_DIRETAMENTE`, inclusive ambas quando o percurso ocorreu. Só registre data de consulta para fonte efetivamente aberta. Omita metadados desconhecidos e links temporários. Na retomada, conserve os valores literalmente; consulte a origem novamente quando o pedido exigir atualidade. No texto corrente, preserve fontes efetivamente usadas e atribuições ainda pendentes identificadas em pendencias_essenciais.
- `angulo_escolhido`: inteiro positivo ou null. Não invente escolha; geração direta usa null e não exige passar por ANGULOS.
- `tom`, `forma`, `alertas` e `preferencias_editoriais`: preservam as convenções anteriores. Alertas são informações; não apagam texto nem determinam sozinhos bloqueio.
- `ultimo_post`: texto completo corrente ou null, sem cercas nem relatório. Pode ser rascunho, texto com ressalvas ou texto longo. Não é sinônimo de post aprovado. Não há teto de armazenamento no schema.
- `estado_editorial`: SEM_TEXTO | RASCUNHO | PENDENTE | PRONTO_NO_ESCOPO.
- `pendencias_essenciais`: lista de questões materiais ainda não resolvidas, identificando a afirmação e a evidência ou decisão necessária. Lista vazia não constitui auditoria.
- `limite_editorial`: {max_characters, source, reason}. Padrão: 2900, PADRAO, null. Pedido explícito: número solicitado ou null para ausência de teto numérico, PEDIDO_USUARIO e razão fiel ao pedido.

## Preferências opcionais de escrita

Em preferencias_editoriais, idiomas_hashtags é uma lista com um código por hashtag, em ordem, por exemplo ["pt-BR", "pt-BR", "en"]. Repetição é válida. Use códigos de idioma em minúsculas, com região opcional em maiúsculas. Se quantidade_hashtags tiver valor numérico, o comprimento deve coincidir. Lista vazia indica zero. Na ausência de distribuição explícita, omita a lista. Uma mudança de quantidade invalida a distribuição antiga incompatível. Não invente idiomas restantes.

explicacao_siglas admite conforme_publico, primeira_ocorrencia_pt_br e sem_expansao. intensidade_revisao admite conservadora, ampla e reescrita conforme [estilo](ESTILO.md). Preserve os campos explícitos aplicáveis à retomada. Instrução atual prevalece. Não aplique escolhas locais a material novo sem indicação de preferência geral. Na migração, não preencha os campos novos por suposição. Não anexe à exportação métricas, textos de outros autores ou capturas da conta.

## Estados coerentes

Sem texto, use SEM_TEXTO e uma fase anterior à entrega; pendências podem permanecer registradas. Com texto e pendência essencial, use PENDENTE e fase RASCUNHO. Com texto ainda não avaliado integralmente, use RASCUNHO e fase RASCUNHO. PRONTO_NO_ESCOPO exige avaliação atual completa sem bloqueios conforme [auditoria](AUDITORIA.md), fontes resolvidas, nenhuma pendência essencial e texto dentro do limite aplicável; a fase é POS_GERACAO. Essa avaliação é textual; não gere JSON de auditoria para satisfazer a regra. Após complementação ou atualização autorizada, preserve a versão corrente inteira e as fontes usadas, sem restaurar a base anterior nem atribuir prontidão por herança.

Validade estrutural não atribui prontidão. O helper verifica também o comprimento contra o limite aplicável quando PRONTO_NO_ESCOPO é declarado. Se o texto exceder o limite, preserve-o como RASCUNHO e registre a ação necessária. Nunca trunque, apague ou substitua por null para fazer uma exportação passar.

Um rascunho com alegação não sustentada conserva a ressalva junto da alegação, além da pendência estruturada; a importação não remove essas ressalvas.

## Continuidade

A versão indicada pelo operador passa a ser a base conforme [colaboração](CRIACAO-REVISAO.md#colaboração-entre-versões). Uma comparação não troca a base. Um fragmento só é integrado quando a integração for inequívoca; nunca substitua o post inteiro por ele.

Após edição substantiva, preserve o texto e volte a RASCUNHO ou PENDENTE até a nova avaliação. Mudança só em relatório não altera o texto. /debug isolado não reescreve ultimo_post, mas pode atualizar sua situação editorial e pendências. O relatório de /revisar fica fora de ultimo_post. Reconte a versão completa quando houver executor.

Material ou objetivo substantivamente novo redefine o trabalho corrente. Preferências gerais explícitas persistem; ajustes locais são reavaliados. Não invente conteúdo perdido nem descarte silenciosamente um rascunho ao exportar.

## Importação e compatibilidade

O schema corrente é [session-state.schema.json](session-state.schema.json), versão 2.2.0. Os estados [1.3.0](legacy/session-state-1.3.0.schema.json), [2.0.0](legacy/session-state-2.0.0.schema.json) e [2.1.0](legacy/session-state-2.1.0.schema.json) continuam disponíveis para leitura e migração.

Com Python 3, `editorial_helper.py migrate-state estado-antigo.json` aceita estado 1.3.0, 2.0.0 ou 2.1.0 e retorna um estado 2.2.0 em stdout, sem sobrescrever o arquivo original. Preserva texto, fontes, preferências e alertas; um texto legado retorna como rascunho para nova avaliação, nunca como aprovação automática. Alertas legados bloqueantes tornam-se pendências de reavaliação identificadas como herdadas. Sem executor, faça a mesma conversão explicitamente, declarando que a validação automatizada não foi executada.

Não troque somente schema_version. Um estado legado sem texto não contém um rascunho recuperável: não o reconstrua por suposição. Auditorias históricas não são migradas automaticamente; exigem nova conferência e contagem.

Use `validate-state` para validar o contrato e a coerência do texto corrente. As extensões de fonte são opcionais. A migração preserva limites e pendências dos contratos 2.0.0 e 2.1.0. Não atribua consulta direta nem preencha datas ou URLs a partir do nome de uma fonte herdada.

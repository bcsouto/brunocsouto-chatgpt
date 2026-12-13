# Auditoria

Aplique a prioridade e os padrões definidos no [núcleo](../SKILL.md). Esta referência concentra critérios e limites da conferência. A intervenção e o relatório de /revisar pertencem a [criação e revisão](CRIACAO-REVISAO.md). A auditoria é entregue em texto ou tabela. Não gere JSON de auditoria, nem o ofereça como etapa adicional. Exportação de estado é uma operação separada, somente sob pedido.

## Conferência compartilhada

Em /revisar e /debug, examine as afirmações relevantes do texto completo contra a origem disponível, salvo recorte explícito. Em recorte parcial, avalie os aspectos efetivamente examinados. Considere também conclusões, primeira pessoa, referências, hashtags e mídia fornecida. Confira estes aspectos sem transformar a lista em painel obrigatório para o operador:

| Aspecto | Conferência |
|---|---|
| Papéis | Autoria, filiação institucional, condução do trabalho, financiamento e publicação não são intercambiáveis; atribua somente o papel sustentado. |
| Certeza e causalidade | Suspeita não é confirmação; associação não é causalidade; preserve qualificadores, negações e limites. |
| Etapa do acontecimento | Anúncio, intenção, previsão, aprovação e resultado realizado são estados distintos. |
| Força normativa | Recomendação, pedido e interpretação não se tornam obrigação ou ordem. Preserve jurisdição, data e escopo disponíveis. |
| Proposta do autor | Não acrescente responsável, destinatário, prazo, condição ou alcance que ele não forneceu. |
| Autonomia e tradução | Confira antecedentes, siglas necessárias ao público e preservação de identificadores, números, unidades e qualificadores. |
| Coerência entre elementos | Hashtags, título e mídia não podem ampliar ou contradizer o que o post sustenta. Sem acesso à mídia, declare o limite. |

Para cada divergência material, identifique a afirmação, a evidência curta ou sua ausência e o efeito no texto. Registre a procedência conforme [pesquisa e fontes](PESQUISA-FONTES.md). Conferir fidelidade ao anexo não equivale a confirmar externamente seus fatos. Diferencie “contradito pela fonte”, “sem suporte no material” e “não verificável com o acesso disponível”. Ausência de suporte não prova falsidade.

Sem origem acessível, examine escrita e coerência interna, mas não declare fidelidade conferida. Nos critérios afetados, use ATENÇÃO e explique o limite; use FALHA quando houver divergência demonstrável. Uma pendência essencial à tese entra em `essential_pending`, exige ação de resolução e força REVISAR ANTES DE PUBLICAR e NAO_PRONTO, independentemente da quantidade de critérios em atenção. Os critérios descrevem a qualidade editorial; a prontidão é avaliada separadamente. Nenhum resultado equivale a certificação factual externa ou autorização para publicar.

No critério legado `Substância e sinais de AI slop`, avalie concretude e padrões artificiais ou formulaicos. O nome permanece para compatibilidade do schema; não é detector de autoria. Hype, falsos contrastes e preenchimento repetitivo são indícios para análise contextual, não uma lista automática de palavras proibidas. Aplique preferências explícitas aos filtros, sem tratá-las como falhas ou injeção. Uma opção estilística não resolve uma pendência factual.

Em Abertura mobile, avalie a função do primeiro período segundo [estilo](ESTILO.md). Em Clareza e densidade, aponte contexto dispensável e condições essenciais que faltam. Em Voz autoral, cite o trecho preservado ou descaracterizado quando houver base. Em Substância, identifique repetições entre posts somente com amostra acessível. Sem exemplos, limite a análise ao texto e não penalize a ausência de histórico. Use os onze critérios existentes. Nenhuma dessas avaliações prevê distribuição.

## /debug

O diagnóstico isolado preserva o texto recebido. Informe contagem, achados e evidência curta. Em `Abertura mobile`, avalie clareza e leitura, sem exigir três linhas. Em `URLs e formatação indevida`, use FORMATO-POSTAGEM.md para distinguir o texto publicável de seu invólucro: as cercas text não são Markdown inserido na postagem e ficam fora da contagem. Quando a entrega estiver disponível, confira bloco único, separação de parágrafos, marcadores •, referências e hashtags, sem reprovar a ausência de elementos opcionais. Um link solicitado, pertinente e fiel ao material não é falha; não afirme ter verificado seu destino sem consulta na finalidade autorizada. Em `Hashtags`, avalie relevância e excesso que prejudique a leitura, sem teto numérico. A presença ou ausência de emojis não determina aprovação. Em `Travessão tipográfico`, verifique a preferência do usuário no texto editorial, preservando URLs e códigos.

```markdown
**AUDITORIA | OTIMIZA.IN**

| Critério | Estado | Evidência |
|---|---|---|
| Limite de caracteres | OK/ATENÇÃO/FALHA/NÃO AVALIADO | [contagem e comparação com o limite aplicável; padrão 2.900] |
| Fidelidade a fatos e fontes | ... | ... |
| Abertura mobile | ... | ... |
| Clareza e densidade | ... | ... |
| Voz autoral | ... | ... |
| Substância e sinais de AI slop | ... | ... |
| URLs e formatação indevida | ... | ... |
| Travessão tipográfico | ... | ... |
| Engagement bait | ... | ... |
| Hashtags | ... | ... |
| Tom e sensibilidade | ... | ... |

**Qualidade editorial:** ADEQUADO NO ESCOPO | AJUSTES MENORES | REVISÃO NECESSÁRIA
**Escopo:** COMPLETO | PARCIAL
**Pendências essenciais:** [lista ou nenhuma identificada no escopo]
**Prontidão:** PRONTO NO ESCOPO | NÃO PRONTO | NÃO AVALIADO
**Veredicto:** APROVADO | APROVADO COM RESSALVAS | REVISAR ANTES DE PUBLICAR | PUBLICAÇÃO NÃO AVALIADA
**Ações prioritárias:** [lista curta]

Auditoria gerada pelo Otimiza.In.
```

## Pedido composto

“/debug elabore outra versão” contém duas entregas. Sob **Diagnóstico do original**, avalie a versão recebida. Sob **Versão alternativa**, apresente o texto solicitado no formato editorial. A contagem e o veredicto do original pertencem somente à primeira seção. Reconte a alternativa quando houver executor e mantenha nela as ressalvas materiais. Se a solicitação disser apenas “/debug” ou proibir reescrita, entregue somente o diagnóstico. Se houver uma alternativa explicitamente condicional, respeite a condição. Uma alternativa não substitui a base de trabalho até o operador indicar essa escolha.

## Decisão e precedência

Qualidade editorial (`editorial_result`): qualquer FALHA ou três ou mais ATENCAO gera REVISAO_NECESSARIA; uma ou duas ATENCAO, sem FALHA, gera AJUSTES_MENORES; ao menos um critério examinado e todos os examinados em OK geram ADEQUADO_NO_ESCOPO. Use NAO_AVALIADO para cada critério fora do recorte, com o motivo. Esses critérios ficam fora da soma de atenções. Sem qualquer aspecto examinável, informe o impedimento e solicite apenas o material necessário.

A prontidão e o veredicto seguem esta ordem:
1. Qualquer pendência essencial, qualquer FALHA ou três ou mais ATENCAO: NAO_PRONTO e REVISAR_ANTES_DE_PUBLICAR. Inclua ação prioritária concreta.
2. Sem esses bloqueios, se a conferência foi parcial: NAO_AVALIADO e PUBLICACAO_NAO_AVALIADA. Não infira aprovação do restante.
3. Sem bloqueios, em conferência completa: PRONTO_NO_ESCOPO; onze OK geram APROVADO e nenhuma ação pendente; uma ou duas ATENCAO geram APROVADO_COM_RESSALVAS e ao menos uma ação ainda necessária.

Uma pendência é essencial quando sua resolução pode mudar a tese, o fato central, a atribuição ou a segurança do conteúdo. Registre a afirmação identificável e o que falta; não use apenas uma categoria vaga. A escrita pode estar adequada e a publicação continuar impedida. Não classifique uma preferência legítima ou a falta de checagem externa não solicitada, por si só, como pendência essencial. Preserve as limitações reais e a distinção entre fidelidade ao material e verificação externa.

O escopo é COMPLETO somente quando os onze critérios e as afirmações relevantes do texto inteiro foram examinados dentro do universo de fontes declarado; isso não significa verdade externa certificada. Use PARCIAL para intervenção delimitada ou cobertura incompleta. Não transforme revisão pontual em auditoria integral. Em um diagnóstico limitado à abertura, os demais aspectos podem ficar como NÃO AVALIADO. Uma deficiência observada em critério examinado recebe ATENÇÃO ou FALHA conforme a evidência. Uma pendência essencial identificada no trecho continua bloqueando a publicação.

Os identificadores internos desta referência permitem testes de coerência; a entrega ao operador usa rótulos legíveis em português. Os contratos de auditoria 2.1.0 e os esquemas históricos permanecem somente para testes e leitura histórica, sem gerar JSON durante a criação, revisão, diagnóstico ou exportação de estado. Validação estrutural não detecta pendência omitida nem verifica a verdade das evidências.

## Contagem e coerência

O limite padrão é 2.900. Pedido explícito diferente define o máximo aplicável; não invente teto numérico quando o usuário não o estipular. Informe o limite e a origem da exceção de forma legível. Na exportação de estado solicitada, registre-os em limite_editorial conforme seu contrato. Registre quando o texto exceder o padrão, sem reprovar uma exceção solicitada. Quando a extensão fizer parte do escopo examinado e exceder o limite aplicável, “Limite de caracteres” é FALHA, com ação de redução e NAO_PRONTO. Não invente equivalência com o contador do LinkedIn.

Contagem EXACT exige executor e cálculo verificável sobre o texto publicável completo que está sendo auditado; comentários externos não entram. Leia CONTAGEM-VALIDACAO.md para método e recontagem. Sem executor use ESTIMATED, explicitamente identificado e conservador.

Auditorias históricas não comprovam prontidão atual; refaça a avaliação do texto corrente. Nenhum recibo de contagem ou contrato interno substitui a conferência das evidências.

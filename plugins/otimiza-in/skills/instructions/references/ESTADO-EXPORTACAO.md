# Estado editorial 2.3.0

[Contrato atual](session-state.schema.json) e [exemplo](../assets/session-state.example.json). Exporte apenas sob pedido. Use o arquivo ou texto recebido para retomar, sem promessa de persistência. Não gere auditoria JSON.

## Campos

- fase segue ENTRADA, FONTES, ANGULOS, GERACAO, RASCUNHO ou POS_GERACAO. Sem escolha explícita, angulo_escolhido é null. Preserve tom, forma e alertas conforme o contrato. Campo forma descreve recurso retórico e admite null.
- status_fontes admite AUTORAL sem fontes, FORNECIDAS com fonte identificável ou PENDENTE com fontes parciais ou ausentes. Em fontes_nomeadas registre nome e data literal, inclusive null. Metadados opcionais incluem identificador, localizacao, url pública estável, data_publicacao, data_consulta e procedencias. Use datas normalizadas AAAA-MM-DD reais. Data incompleta fica em data literal. Procedências CITADA_NO_MATERIAL e CONSULTADA_DIRETAMENTE podem coexistir. data_consulta só para fonte realmente aberta. Inspecione permissões e remova parâmetros privados ou omita a URL. Não dependa só do filtro automático.
- ultimo_post guarda a base completa sem cercas ou relatório, inclusive longa e pendente. null apenas sem texto. Um trecho ou comparação não substitui o todo. pendencias_essenciais identifica alegação e providência. Conserve ressalvas junto das afirmações. Limite em limite_editorial com max_characters, source e reason. Padrão 2900, PADRAO e null. Exceção PEDIDO_USUARIO com razão fiel e número ou null. Verifique [ambos os limites](CONTAGEM-VALIDACAO.md).
- Quando conhecidos, preserve publico, objetivo, formato_editorial, versao_plugin que produziu a redação, versao_base escolhida e destino. Abordagens aceitas em formato_editorial são aprovacao, atualizacao_regulatoria, estudo, comparacao, tecnologia, governanca, projeto, opiniao ou noticia. Destino padrão feed. Outros valores incluem legenda, artigo, roteiro e outro. Não deduza versão de origem a partir da ferramenta de importação.
- Em preferencias_editoriais preserve tom, sem_travessao, referencias_sem_links, quantidade_hashtags e idiomas_hashtags quando indicados. Um idioma por hashtag na ordem solicitada, como pt-BR, pt-BR, en. Zero admite lista vazia. Remova distribuição incompatível quando a quantidade mudar. Não invente idiomas restantes. explicacao_siglas admite conforme_publico, primeira_ocorrencia_pt_br ou sem_expansao. intensidade_revisao admite conservadora, ampla ou reescrita. Em tracos_autorais use apenas descrições consentidas. Não exporte métricas individuais, capturas de conta ou amostras alheias.

## Coerência e retomada

Sem texto, SEM_TEXTO em fase anterior à entrega. Com pendência essencial e texto, PENDENTE em RASCUNHO. Com avaliação incompleta, edição substancial ou excesso de limite, RASCUNHO em RASCUNHO salvo pendência essencial. PRONTO_NO_ESCOPO em POS_GERACAO exige avaliação completa atual sem bloqueio, fontes resolvidas e ambos os limites aplicáveis atendidos. Estrutura válida não dá aprovação.

Pedidos atuais prevalecem. Preserve preferências gerais, sem transferir ajustes locais para assunto novo. /debug pode atualizar prontidão e pendências, sem mudar o original. Não herde aprovação ou consulta externa de um estado importado. Reconfira fatos sujeitos a mudança quando necessário. Nunca trunque, descarte ou restaure silenciosamente uma versão.

## Migração

O [utilitário](../scripts/editorial_helper.py) lê [1.3.0](legacy/session-state-1.3.0.schema.json), [2.0.0](legacy/session-state-2.0.0.schema.json), [2.1.0](legacy/session-state-2.1.0.schema.json) e [2.2.0](legacy/session-state-2.2.0.schema.json). migrate-state devolve cópia atualizada sem sobrescrever origem ou promover rascunho. Reavalie alertas históricos. Se dados legados forem incompatíveis, preserve o original, identifique o campo e regularize a cópia sem inventar valor ou divulgar segredos. Sem executor faça conversão explícita e informe a limitação. Não substitua apenas o número do contrato.

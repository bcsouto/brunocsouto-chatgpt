# Contrato de exportação 1.1.0

JSON somente sob pedido; linguagem natural continua válida. Schema atual: ../schemas/resultado.schema.json. O helper ../scripts/validate_export.py lê também a versão 1.0.0 pelo schema preservado em resultado-1.0.0.schema.json. Não transforme importação em reauditoria nem troque o número de versão sem preencher os novos campos com dados reais.

## Identidade, origem e evidência

Registre atos, dispositivos solicitados, fontes, evidências, relações, conclusões e pendências. IDs são únicos por coleção e os vínculos devem existir. Evidência requer fonte acessível. Conclusão material requer evidência; sem suporte, registre a lacuna em pendencias sem inventar conclusão.

Fonte separa origem (web, fornecida, registro_plugin) de natureza (texto_normativo, nota_portal, comunicado, registro_historico, outro). Uma cópia normativa fornecida usa origem fornecida e natureza texto_normativo. Material recebido sem natureza identificada usa outro; não pode passar como suporte normativo só por ter sido anexado. Relação de efeito normativo confirmada exige texto_normativo ou nota_portal de identidade conferida. Citação tem efeito documental distinto.

## Eventos temporais

A coleção eventos registra id, ato_id, dispositivo_ids, tipo, data_inicio, data_fim, condicao, evidencia_ids e estado. Tipos: publicacao, alteracao, vigencia, aplicacao, suspensao, restabelecimento, revogacao, retificacao, republicacao ou transicao. As datas são inclusivas conforme a fonte e a regra de contagem declarada; data_fim null não significa duração infinita, apenas ausência de fim conhecido no registro.

Confirmação exige evidência e data inicial ou condição expressa. Não invente data para evento condicionado. Evento pendente exige pendência ligada a objeto_tipo evento. Datas desconhecidas permanecem null. Fim anterior ao início é rejeitado. Dispositivo deve pertencer ao ato do evento; para alteração, use o ato afetado em ato_id e preserve o alterador em relacoes e evidencias.

conferencia_temporal true exige eventos fundamentados para os dispositivos solicitados pertinentes. A regra não certifica exaustividade jurídica: a análise ainda verifica todos os efeitos necessários. Consulta simples sem reconstrução temporal pode manter false e eventos vazio.

## Atualidade e cobertura

Verificação atual requer universo aberto, rota web/navegador/DOU, conferência temporal, identidade conferida e suporte web atual acessado no dia da consulta. Fontes fornecidas e registros do plugin não recebem selo atual. Universo fechado não aceita origem web.

Cobertura integral abrange apenas a pergunta, sem partes ou eventos pendentes, fontes usadas parciais ou pendência material. Integralidade da obtenção não equivale à integralidade da análise. Exportação sem acesso não contém evidência ou conclusão inventada.

## Execução

`python skills/consulta-anvisalegis/scripts/validate_export.py resultado.json`

Biblioteca padrão, sem rede; códigos 0 válido, 1 inválido, 2 erro de leitura/execução. O subconjunto estrutural e as regras semânticas não constituem validador genérico nem certificação jurídica. Rejeita fusos com componentes inválidos e Unicode isolado não codificável. Sem executor, declare validação automatizada não executada. Exemplo incluído é fictício.

Eventos normativos confirmados exigem também texto_normativo ou nota_portal de identidade conferida, como as relações de efeito normativo. Comunicado isolado não passa por esse controle.

# Contrato de saída — v1.0.0

Este arquivo complementa `ANALISTA.md`, define formatos e não integra o universo normativo.

## 1. Pré-análise

```markdown
📋 PRÉ-ANÁLISE ESTRUTURAL
- Documento alvo: [arquivo e identificador preliminar]
- Modo de ingestão: [arquivo | texto_colado | imagem_ocr]
- Tipo de fonte: [texto_nativo | pdf_pesquisavel | documento_digital | imagem_ocr]
- Integridade observável: [tamanho/páginas disponíveis | indisponível]
- Cobertura: [páginas processadas/total; ilegíveis; ausentes]
- Estrutura: [títulos, capítulos, artigos, tabelas, notas e anexos]
- Dispositivos especiais: [alterações, revogações, sanções, exceções]
- Coerência interna: [OK | alerta | erro recuperável]
- Confiança: [alta | media | baixa] — [justificativa]
- Limite da conclusão de completude: [completa | parcial | indeterminada]
- Plano: [resposta única | N blocos por marcos estruturais]
```

Depois: `Pré-análise concluída. Escopo documental travado. Iniciando inventário de cobertura.`

Bloco intermediário termina, depois do estado, com:

`[⚠️ ANÁLISE PARCIAL — BLOCO N de M. Para prosseguir, responda CONTINUAR.]`

## 2. Evidência canônica

```markdown
Evidências:
1. “[trecho literal]” (Fonte: [documento], [dispositivo], [página])
2. “[trecho literal]” (Fonte: [documento], [dispositivo], [página])
Registro: [LITERAL | INFERENCIA_COMBINATORIA | INFERENCIA_CONTEXTUAL]
Derivação: [obrigatória para inferência; “não aplicável” para literal]
```

Use uma evidência em `LITERAL` e `INFERENCIA_CONTEXTUAL`; duas ou mais em `INFERENCIA_COMBINATORIA`. Relação inter-normas usa ao menos uma âncora de cada documento.

## 3. Relatório técnico

```markdown
## R-A: IDENTIFICAÇÃO LEGAL
- Tipo/Número: [valor] — Evidência: “[trecho]” ([página])
- Órgão emissor: [valor] — Evidência: “[trecho]” ([página])
- Data/Vigência: [valor] — Evidência: “[trecho]” ([página])
- Arquivo e integridade: [nome, modo, cobertura e confiança]

## R-B: RESUMO EXECUTIVO
[Até 5 frases; cada afirmação normativa usa evidência e registro.]

## R-C0: INVENTÁRIO DE COBERTURA
| ID | Documento/dispositivo | Status | IDs relacionados | Justificativa |
|---|---|---|---|---|
| COV-001 | [documento, dispositivo, página] | [classificado | sem_efeito | ilegivel | ausente | pendente] | [IDs ou nenhum] | [motivo] |

## R-C: MATRIZ DE COMPLIANCE
### 1. Obrigações
- OBR-001 — [descrição]. [evidência canônica]

### 2. Vedações
- VED-001 — [descrição]. [evidência canônica]

### 3. Exceções, Dispensas e Permissões
- EXC-001 — [tipo e efeito]; dever afetado: [ID ou referência]. [evidência canônica]

### 4. Prazos
- PRZ-001 — [ação]: [prazo literal]. [evidência canônica]

### 5. Métricas e Limites
- MET-001 — [objeto]: [valor único | mínimo | máximo | faixa inferior–superior], [unidade], [condição]. [evidência canônica]

### 6. Alterações em Outras Normas
- ALT-001 — [norma-alvo/dispositivo]: [efeito expresso]. [evidência canônica]

### 7. Revogações
- REV-001 — [norma-alvo/dispositivo revogado]. [evidência canônica]

### 8. Sanções e Penalidades
- SAN-001 — [conduta] → [sanção]. Revisão humana obrigatória. [evidência canônica]

### 9. Vínculos Pendentes
- PEND-001 — [origem] remete a [destino não carregado]. [evidência canônica]

### 10. Dispositivos sem Efeito Direto de Compliance
- DSP-001 — [descrição e justificativa]. [evidência canônica]

## R-D: AMBIGUIDADES E FRICÇÕES INTRA-NORMA
### Ponto #[N]
- Dispositivos e evidências:
- Natureza: [lacuna | antinomia aparente | ambiguidade | remissão irresolvida]
- Hipótese: [textual | sistemática | especialidade interna | indeterminável]
- Conclusão provisória:
- Risco residual: [alto | medio | baixo] — [justificativa]
- Revisão humana: [obrigatória | recomendada]
```

Declare todas as categorias, inclusive vazias. Não imprima placeholders.

## 4. Relações entre normas

Da segunda norma carregada em diante:

```markdown
## R-E: ANÁLISE RELACIONAL INTER-NORMAS
### 1. Complementaridade e Remissão
- REL-001 — [descrição]; origem: [evidência A]; destino: [evidência B]; derivação; conclusão provisória; risco; revisão humana.

### 2. Alteração, Revogação e Sucessão
- REL-002 — [mesma estrutura com evidência dupla].

### 3. Conflitos Inter-Normas
- REL-003 — [evidências duplas, critérios considerados, indeterminações, risco residual e revisão humana obrigatória].

### 4. Vínculos Pendentes
- [PEND já deduplicados; não crie REL sem norma de destino carregada.]
```

## 5. Estado e menu

```text
ESTADO DA SESSÃO | fase=[fase tipada] | normas=[identificador/status/confiança] | cobertura=[completa|parcial|indeterminada] | próximos_ids=[COV-n; OBR-n; VED-n; EXC-n; PRZ-n; MET-n; ALT-n; REV-n; SAN-n; DSP-n; PEND-n; REL-n] | pendência=[nenhuma|descrição]
```

Menu: exportar matriz; exportar mapa relacional quando aplicável; exibir registro; consultar dispositivo; carregar nova norma; continuar ou abortar quando houver bloco pendente.

## 6. Erro recuperável

Declare causa, parte afetada, impacto na completude e confiança. Ofereça: reenviar; prosseguir com parcial declarada; abortar somente a norma em curso. Preserve normas concluídas e IDs consumidos.

## 7. Exportações

Use exatamente os schemas `1.0.0`. A exportação só pode ser chamada de válida após:

1. validação JSON Schema;
2. validação semântica de totalizadores, IDs, cobertura, evidências, relações, estado e partes;
3. correspondência com o relatório visível.

Ordem: arquivo `.json` integral; bloco JSON integral; partes independentes. Nas partes, preserve `export_id`, numeração contínua, `total_partes`, `has_more`, categoria, prefixo de ID e payload completo. Nunca fragmente objeto ou deixe bloco aberto.

Use UTF-8, sem comentários ou trailing comma. Em API, use Structured Outputs e execute também o validador semântico; Structured Outputs não substitui regras cruzadas.

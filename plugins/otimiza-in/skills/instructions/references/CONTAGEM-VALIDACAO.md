# Contagem e validação

Conte o conteúdo publicável inteiro, inclusive espaços, quebras, referências, URLs, assinatura e hashtags. Exclua cercas, relatório e rótulos. EXACT exige cálculo efetivamente executado sobre a redação final nesta sessão. Reconte após cada alteração publicável. ESTIMATED identifica estimativa sem executor. Use margem padrão de 2.600 para redação com teto de 2.900. Adapte a margem a limite menor. Evite prometer encaixe se incerto.

1. Compare a extensão com o pedido editorial. Padrão de 2.900 pontos de código Unicode. Exceção explícita admite inteiro positivo ou ausência de teto numérico com justificativa.
2. Compare separadamente com o canal. [Feed e legenda](LINKEDIN.md) admitem nominalmente 3.000 caracteres. Acima disso, mesmo sob exceção editorial, marque FALHA no limite do canal e NÃO PRONTO para o feed. Preserve o rascunho longo e indique versão compatível. Artigo, roteiro ou outro destino só por indicação real. Nunca mude o destino para aprovar.
3. Sem cálculo, se a estimativa ultrapassa um limite aplicável indique revisão. Perto da fronteira, informe conferência necessária. A unidade local não reproduz necessariamente a interface. Contagem fora de revisão parcial não afeta o veredicto do trecho.

## Cálculo opcional

Python 3.8+ com biblioteca padrão. A partir da raiz do pacote use o [utilitário](../scripts/editorial_helper.py). Na pasta da habilidade remova o prefixo skills/instructions/. Aceita arquivo ou entrada padrão com hífen, UTF-8 sem quebra adicional. Exemplos independentes.

    python -B skills/instructions/scripts/editorial_helper.py count post.txt
    python -B skills/instructions/scripts/editorial_helper.py count - --limit 3500 --destino feed
    python -B skills/instructions/scripts/editorial_helper.py count texto.txt --no-limit --destino artigo
    python -B skills/instructions/scripts/editorial_helper.py validate-state estado.json
    python -B skills/instructions/scripts/editorial_helper.py migrate-state anterior.json

O recibo informa padrão, pedido e canal em campos distintos. SHA-256 vincula bytes da redação, sem validar fatos. Conte sem normalizar. CRLF vale dois, LF um. Acento combinante conta separadamente. BOM inicial do arquivo é excluído. Preserve espaços e quebra final reais. Sem script, um executor pode contar os pontos de código da mesma redação. Não declare validação de estado sem o contrato correto.

Saída técnica JSON, códigos 0 para execução válida, 1 para rejeição de contrato e 2 para erro de entrada ou execução. count pode retornar 0 com limites excedidos. Examine os indicadores. Validação confere estrutura e coerência declarada, não a verdade. validate-audit é manutenção interna de contratos anteriores, sem geração de auditoria JSON.

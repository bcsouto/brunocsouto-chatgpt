# /desempenho

Analise os dados disponíveis com autorização. Não acesse conta automaticamente, publique, monitore ou altere o texto. Use identificadores locais. O estado editorial não recebe métricas individuais. Se a definição de um indicador ou o algoritmo estiver em questão, verifique [fontes oficiais](LINKEDIN.md).

## Comparação

1. Identifique fonte, unidade, período, fuso, coleta, filtros e dias incompletos. Separe totais, rankings, posts originais, republicações e promoções. Em capturas considere cortes e cartões repetidos. Idade arredondada não fornece data exata. Use só dados visíveis sem exigir JSON ou planilha.
2. Não some série diária e acumulada, períodos sobrepostos ou alcance único de posts distintos. Não divida impressões da conta por posts novos. Ranking selecionado não representa a conta. Analise somente o que estiver disponível e peça apenas a lacuna essencial.
3. Compare janelas equivalentes, por exemplo 24 e 168 horas separadas. Não reconstrua o passado com totais atuais. Alinhe tema, formato e distribuição. Verifique definição de engajamentos e versão realmente documentada. Confira mudanças de classificação antes de comparar.
4. Informe tamanho da amostra, mediana, extremos, volume, diferenças absolutas e limitações. Crescimento percentual indefinido se base zero. Valores ausentes não são zero. Ações por mil usam apenas o mesmo intervalo e denominador positivo. Não some indicadores sobrepostos. Diferencie alcance estimado, impressões, proporção fora da rede, salvamentos, envios, visitas, seguidores e cliques. Uma taxa maior pode acompanhar menor volume.
5. Separe achado, hipótese, lacuna e próximo teste de uma dimensão. Considere frequência, horário, assunto, repetição, audiência e promoção antes de atribuir causa. Um aviso de conteúdo genérico indica percepção dos leitores, não prova penalização. Não deduza pesos do ranking a partir de interações.

## Cálculo opcional

Use [desempenho.py](../scripts/desempenho.py) com dados UTF-8 de trabalho, uma lista de observações por id e janela. Execute a partir da raiz do pacote ou ajuste o caminho. Entrada padrão com hífen. Não forneça ranking ou totais da conta como série por post.

    python -B skills/instructions/scripts/desempenho.py dados.json

    [{"id":"p1","data":"2026-01-02","grupo":"A","tema":"normas","formato":"texto","distribuicao":"original organico","horas":24,"impressoes":200,"salvamentos":4,"percentual_fora_da_rede":25}]

Obrigatórios até impressoes no exemplo. Data de publicação constante, horas inteiras positivas. Contagens não negativas. Opcionais alcance, engajamentos, definicao_engajamentos, versao_plugin, motivo_reclassificacao, salvamentos, envios, visitas_perfil, seguidores_ganhos, cliques_links, reacoes, comentarios, republicacoes, impressoes_fora_da_rede, impressoes_na_rede, percentual_fora_da_rede e percentual_na_rede de 0 a 100. Use só medidas conhecidas. Não estime contagens exatas a partir de percentuais arredondados.

O cálculo elimina duplicatas idênticas, rejeita divergências na mesma janela e sinaliza mudança entre janelas. Se houver reclassificação justificada, documente-a. Separe versões e definições distintas. Omita a taxa conjunta incompleta. Se o indicador agregado de engajamento tiver definição desconhecida, não o compare até esclarecê-la. O sinal comparacao_pendente representa divergências de classificação ou alcance. Verifique também os avisos de composição das interações. Para alcance parcial informe a cobertura. Percentuais agregados a partir de percentuais fornecidos são ponderados por impressões e estimados.

## Teste editorial

Para avaliar preferência, mantenha material, fontes, configuração e critérios constantes. Alterne a ordem, oculte versões quando possível e registre precisão, voz, clareza, densidade e utilidade. Admita empate ou insuficiência. Repita decisões instáveis. Não publique duplicatas. Preferência de redação e resposta observada da audiência são medidas distintas.

## Comparabilidade por indicador

Mostre cobertura como observações disponíveis sobre n. Um zero observado conta, uma célula ausente não. Use cobertura e metricas_incompletas por grupo. Se engajamento_com_definicao_e_base for falso, não compare a taxa. O valor descritivo por_mil pode existir sem definição confirmada. engajamento_pendente resume essa limitação no conjunto. Além disso, verifique comparacao_pendente, diferenças de janela, definição, composição e método de coleta. Compare apenas grupos compatíveis e declare limites de amostra.

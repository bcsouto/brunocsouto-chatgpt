# Perfis de diagnóstico e tratamento

Os perfis orientam a escolha dos argumentos. Combine no máximo os que explicam a foto. São critérios de leitura visual, sem classificador automático.

| Perfil | Intervenção inicial | O que conferir |
| --- | --- | --- |
| Selfie | F2+ moderado, iluminar sombras seletivamente | Pele, assimetria, fios, dentes e brilho natural |
| Grupo | Uma região por rosto. Ajustes de luz por plano | Todas as pessoas, inclusive pequenas, mãos e acessórios |
| Noturna | --detail night, preservar pretos, limitar lâmpadas | Ruído de cor no escuro e sombras dos olhos |
| Antiga | Neutralizar desbotamento com referência. IA apenas onde autorizada | Datas, papel, bordas, texto, marcas e grão |
| Preto e branco | Manter L em L. Para RGB acromático, evitar curvas de cor divergentes | Gradação tonal, sem colorir ou remover sépia por rotina |
| Colorização | Variante solicitada, manter a base monocromática | Cor inferida, plausibilidade histórica, discrepâncias de luminância |
| Baixa resolução | Trabalhar na escala nativa. Ampliar depois da aprovação | Detalhes inventados, pixelização e halos |
| Foco suave | Comparar --adaptive --deblur 0.25 com controle sem esse ajuste | Contornos duplos e ruído amplificado |
| JPEG comprimido | Quando houver blocos, comparar --adaptive --deblock 0.35 | Tramas, letras pequenas e textura plana |
| Paisagem | Contraste local em meios-tons, preservar céu e névoa | Halos no horizonte e saturação de verdes |
| Arquitetura | Delimitar áreas claras, evitar mudanças geométricas | Linhas, perspectiva, placas e reflexos |
| Documental | --workflow documental, F0 nas regiões críticas | Texto, assinatura, datas e integridade sem síntese |

Em foto de grupo com luz noturna, coloque em primeiro lugar a restrição facial solicitada. Não clareie todas as sombras se o problema estiver concentrado em um rosto. Faça uma tentativa por hipótese e use como controle a foto original.

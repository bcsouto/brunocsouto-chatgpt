# Proteção por região

A marcação é visual. Aplique a orientação EXIF primeiro e conte as pessoas visíveis. Amplie rostos pequenos para inspecioná-los. Inclua testa, orelhas, queixo, contornos, óculos, acessórios e uma pequena margem. Marque também áreas alheias ao pedido quando precisarem de proteção. Evite deixar bordas de retângulos perceptíveis.

| Nível | Opção repetível | Efeito |
| --- | --- | --- |
| F0 integral | --protect-region | Repõe a origem e compara os pixels decodificados após a exportação. |
| F1 fotométrico | --tone-only-region | Repõe o estágio de luz e cor antes dos filtros de textura. Confere a igualdade nesse estágio. |
| F2 detalhes | --detail-region | Mantém geometria, permite textura convencional. Limita sua contribuição acumulada a 12 níveis por canal sobre o estágio fotométrico, antes das proteções superiores. |
| F2+ avançado | --plus-region | Padrão de melhoria geral. Limite calculado por região de 4 a 20 níveis por canal em relação ao estágio fotométrico, antes de F2/F1/F0. Reforço seletivo nas transições existentes, sem síntese. |
| F2G assistido | --guided-region | Exige --workflow hibrida e --face-ai-authorized. A base usa F2+. Só a operação facial-detail admite contribuição do editor nessas áreas. |
| F3 reconstrução | --reconstruct-region | Declara uma região autorizada para reconstrução. Exige --workflow reconstrutiva e uma máscara aprovada. Não gera por si só. |

Todos usam quatro números de 0 a 1, x inicial, y inicial, x final exclusivo e y final exclusivo. Divida x pela largura e y pela altura. O arredondamento amplia os limites para fora. Para um retângulo de (100, 80) até (300, 240) em 1000 × 800, use 0.1 0.1 0.3 0.3. Calcule para a fonte real. Não reutilize coordenadas de outras imagens.

Quando todas as marcações forem rostos, forneça --faces N. O parâmetro verifica quantidade e duplicatas de retângulos, sem detectar pessoas. Se houver áreas extras, confira a contagem de rostos manualmente e omita esse parâmetro. Até 100 áreas F0, 100 F1 e 100 F2/F3 em conjunto e 100 áreas adicionais F2+, F2G, assunto, cabelo, tecidos e fundo somadas. Nas sobreposições, prevalece F0, depois F1, depois F2 e por fim os demais limites. Na interseção F2+/F2G, a área F2+ continua fechada à geração. Transições externas podem afetar áreas vizinhas. Reveja limites no relatório e na cópia.

Se a cobertura for incerta, corrija as marcações. Para F1 sem marcação confiável, desligue globalmente os filtros de textura e reveja toda a foto. Para F0 não substitua por F1. Se um risco atravessa o rosto protegido, repare apenas fora da proteção. O pedido de corrigir roupa ou cenário não autoriza reconstrução facial.

Em qualquer variante generativa, a composição posterior mantém F0, F1, F2 e F2+ iguais à base. F3 deve ser marcado apenas na pessoa cuja reconstrução foi autorizada. Confira a máscara e as áreas preservadas. Mais detalhes aparentes não provam identidade.

## Decisões específicas

Para F2+, inspecione a definição de cílios, contornos dos olhos, sorriso, barba, cabelo e armação. Não desenhe cílios, pupilas, dentes ou poros ausentes. Pouco sinal limita o ganho. Verifique o plano de cada região e procure mudanças indesejadas. Um pedido de “máxima qualidade” sozinho não autoriza F2G.

F2G permite inferência de textura em área facial autorizada, mesmo quando a intenção é preservar a identidade. Requer máscara, revisão de alinhamento, verificação dos olhos e dentes e uma alternativa convencional. Um veto visual prevalece sobre o índice numérico. F3 continua separado e exige autorização específica para criar feições ausentes.

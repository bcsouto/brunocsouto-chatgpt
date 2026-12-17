# Perfil de evidências do AI RMF 1.0

Os identificadores foram cotejados com o [NIST AI 100-1](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf). As perguntas são uma adaptação autoral de trabalho. Se o foco for IA generativa, verificar também a edição aplicável do [perfil NIST AI 600-1](https://doi.org/10.6028/NIST.AI.600-1). Não confundir perfil com certificação, requisito legal ou validação do sistema.

| ID | Pergunta de auditoria |
|---|---|
| GOVERN 1.1 | Qual registro liga cada obrigação ao controle implantado? |
| GOVERN 1.2 | Como a política incorpora segurança, equidade e transparência? |
| GOVERN 1.3 | Como a tolerância determina a intensidade da revisão? |
| GOVERN 1.4 | Que decisão demonstra a priorização de riscos? |
| GOVERN 1.5 | Quem revisa o processo e em que frequência? |
| GOVERN 1.6 | Quais sistemas faltam no inventário e quem o mantém? |
| GOVERN 1.7 | Como retirar o modelo sem interromper o serviço? |
| GOVERN 2.1 | Como uma dúvida chega à pessoa com poder de decisão? |
| GOVERN 2.2 | Que exercício comprova competência de equipe e parceiros? |
| GOVERN 2.3 | Qual dirigente assume a decisão de risco? |
| GOVERN 3.1 | Que perspectivas participaram da decisão? |
| GOVERN 3.2 | Onde termina a autonomia do sistema e começa a intervenção humana? |
| GOVERN 4.1 | Que prática incentiva contestação de resultados? |
| GOVERN 4.2 | Que danos potenciais foram documentados e comunicados? |
| GOVERN 4.3 | Como são testados e reportados incidentes? |
| GOVERN 5.1 | Como foram ouvidos os grupos afetados? |
| GOVERN 5.2 | Que retorno externo motivou mudança ou recusa justificada? |
| GOVERN 6.1 | Como são tratados direitos e riscos de insumos externos? |
| GOVERN 6.2 | Que contingência foi ensaiada para falha de terceiro? |
| MAP 1.1 | Em qual contexto e para quem o uso foi definido? |
| MAP 1.2 | Que especialidades e lacunas de competência foram mapeadas? |
| MAP 1.3 | Qual objetivo institucional fundamenta o uso? |
| MAP 1.4 | Que valor adicional existe sobre a rotina atual? |
| MAP 1.5 | Que risco é inaceitável neste contexto? |
| MAP 1.6 | Quais requisitos podem ser verificados em teste? |
| MAP 2.1 | Que tarefa cabe a cada componente? |
| MAP 2.2 | Onde o resultado perde validade e como isso é comunicado? |
| MAP 2.3 | Que desenho de avaliação sustenta a integridade da análise? |
| MAP 3.1 | Qual benefício esperado tem uma linha de base? |
| MAP 3.2 | Que custos financeiros e humanos surgem com o erro? |
| MAP 3.3 | Quais usos ficam fora do escopo? |
| MAP 3.4 | Como se confere a proficiência do operador? |
| MAP 3.5 | Como a supervisão pode interromper uma decisão? |
| MAP 4.1 | Qual origem, licença e dependência de cada componente? |
| MAP 4.2 | Que controle interno cobre cada dependência? |
| MAP 5.1 | Qual frequência e gravidade são plausíveis por grupo? |
| MAP 5.2 | Quem mantém o diálogo com os afetados? |
| MEASURE 1.1 | Quais riscos têm medida e quais permanecem sem medida? |
| MEASURE 1.2 | Qual evidência revê a adequação da métrica e do controle? |
| MEASURE 1.3 | Quem avaliou o sistema de forma independente? |
| MEASURE 2.1 | Quais amostras, ferramentas e versões permitem repetir o teste? |
| MEASURE 2.2 | Quais salvaguardas se aplicam à participação humana? |
| MEASURE 2.3 | Que resultado se obteve no cenário de uso? |
| MEASURE 2.4 | Que indicador identifica desvios durante a operação? |
| MEASURE 2.5 | Que evidência sustenta validade, confiabilidade e limites? |
| MEASURE 2.6 | Como se testa a resposta segura diante de falhas? |
| MEASURE 2.7 | Que teste autorizado demonstra resiliência? |
| MEASURE 2.8 | Que registro permite atribuir e explicar uma decisão? |
| MEASURE 2.9 | Que explicação o usuário consegue interpretar corretamente? |
| MEASURE 2.10 | Que risco de exposição foi avaliado? |
| MEASURE 2.11 | Qual disparidade entre grupos foi investigada? |
| MEASURE 2.12 | Qual é o impacto ambiental estimado e sua incerteza? |
| MEASURE 2.13 | Como se testa a eficácia da própria avaliação? |
| MEASURE 3.1 | Como riscos novos entram no acompanhamento? |
| MEASURE 3.2 | Como se monitora um risco sem métrica confiável? |
| MEASURE 3.3 | Que canal recebe correções e recursos? |
| MEASURE 4.1 | Como a experiência prática mudou o método de medição? |
| MEASURE 4.2 | Como especialistas e afetados interpretaram os resultados? |
| MEASURE 4.3 | Que tendência foi verificada com as partes relevantes? |
| MANAGE 1.1 | Qual decisão sobre prosseguir é suportada pelas evidências? |
| MANAGE 1.2 | Como foram priorizados os riscos para tratamento? |
| MANAGE 1.3 | Que resposta foi escolhida para cada risco prioritário? |
| MANAGE 1.4 | Quem conhece e assume as consequências residuais? |
| MANAGE 2.1 | Como o custo de tratar o risco se compara à alternativa sem IA? |
| MANAGE 2.2 | Como preservar o benefício durante a operação? |
| MANAGE 2.3 | Que plano abrange falhas imprevistas e recuperação? |
| MANAGE 2.4 | Qual responsável pode suspender, substituir ou retirar o sistema? |
| MANAGE 3.1 | Como são monitoradas as alterações de terceiros? |
| MANAGE 3.2 | Qual revisão acompanha a troca de modelo pré-treinado? |
| MANAGE 4.1 | Que plano reúne vigilância, contestação, reversão e mudança? |
| MANAGE 4.2 | Que melhoria foi medida depois da implantação? |
| MANAGE 4.3 | Quem recebeu a comunicação do incidente e acompanhou a correção? |

## Conferência opcional

Para conferir quantitativamente um perfil, use Python 3 local, se disponível, e [cobertura.py](../scripts/cobertura.py) passando uma lista JSON pela entrada padrão. Aceita somente ID, estado e referência curta da evidência ou justificativa. Use dados fictícios ou desidentificados. Exemplo de entrada

```json
[{"id":"GOVERN 1.1","estado":"documentado","referencia":"Matriz A, linha 3"},{"id":"MAP 1.2","estado":"pendente"}]
```

O exemplo dá 2 itens avaliados dos 72, um documentado, um pendente e 70 não examinados. Estados permitidos são documentado, parcial, pendente e excluido. Justifique exclusões e forneça referência para evidência parcial ou documentada. Os itens ausentes ficam fora do recorte avaliado, sempre visíveis como não examinados. Para cobertura integral, revise todos. A conferência não autentica evidências. Sem Python, use as mesmas regras na tabela e descreva a conferência manual.

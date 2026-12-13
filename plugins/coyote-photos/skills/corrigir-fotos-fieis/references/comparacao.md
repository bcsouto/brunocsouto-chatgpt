# Comparação visual e escolha

Confirme que a referência é a fotografia original, e identifique os candidatos pela ordem informada. Em comparações, não altere as fotografias. Use o painel automático de antes/depois para triagem e compare os arquivos na mesma escala. Reveja em tamanho nativo os rostos, objetos conhecidos e pelo menos uma área escura e uma de alto brilho. Noite exige conferir a atmosfera e o ruído. Mais pixels ou brilho não definem o vencedor.

## Comparação ocultando nomes

Para duas a doze versões com a mesma composição e proporção, use [comparacao.py](../scripts/comparacao.py) com pasta nova. O programa sorteia letras sem mostrar a origem no painel. Mantenha a original em separado como referência. Só consulte chave.json após a avaliação. Não chame de teste cego independente se o avaliador já conhece as versões. Uma segunda execução sorteia uma nova ordem.

~~~sh
python comparacao.py rodada1 candidata1.png candidata2.png candidata3.png
python comparacao.py rodada2 candidata1.png candidata2.png candidata3.png --region 0.2 0.3 0.6 0.7
~~~

Confirme a equivalência de enquadramento. O programa verifica proporção, sem registro geométrico automático. O painel não substitui a conferência dos arquivos originais. Se houver o mesmo nome em diretórios diferentes, use o índice de entrada na chave.

## Critérios de avaliação

Descreva diferenças com exemplos da própria cena. Separe naturalidade, fidelidade e impacto. Em comparações pontuadas, atribua de 0 a 10 a cada item na ordem da tabela e aplique a função score. Opiniões visuais continuam subjetivas.

| Critério | Peso |
| --- | --- |
| Fidelidade facial | 30% |
| Definição de detalhes | 20% |
| Naturalidade | 15% |
| Iluminação e contraste | 15% |
| Redução de ruído | 10% |
| Impacto visual | 10% |

Para fotos sem pessoas, dispense a soma fixa e avalie a fidelidade do assunto e geometria qualitativamente. Se houve alteração facial indevida, use veto=True e descarte essa versão da classificação de fidelidade, ainda que pareça mais bonita. Em F0, compare pixels com a fonte orientada. Para F1, gere um controle com a mesma fotometria sem filtros. Em F2, compare olhos, sorriso e pele com a fonte. Verifique a área fora da máscara na variante com IA. Garanta que a versão selecionada para entrega corresponda à letra julgada.

Os campos changed_pixels, mean_max_delta e share_max_delta_ge_5 medem mudança, não qualidade. Uma correção pequena e localizada pode ser a mais adequada. Se o resultado útil for indistinguível, declare empate ou limite da avaliação.

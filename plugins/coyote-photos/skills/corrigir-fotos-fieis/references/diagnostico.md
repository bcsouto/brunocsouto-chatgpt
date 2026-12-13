# Diagnóstico antes da edição

1. Verifique orientação, resolução, perfil, proporção, compressão, presença de transparência e se há sinais de uma edição anterior. Use a fonte de maior qualidade indicada para o pedido.
2. Inspecione a cena inteira e áreas representativas na escala original. Diferencie ausência de informação, exposição baixa, foco suave, blocos de compressão, reflexos e ruído cromático. Verifique olhos, dentes, cabelo, mãos, letras, acessórios, tecidos, céu e contornos do cenário conforme aplicável.
3. Registre mentalmente ou no relatório de trabalho o alvo, a causa provável, o ajuste mínimo útil e o risco dominante. Em uma selfie noturna pode ser necessário abrir a sombra dos olhos e manter o fundo escuro, sem perder a trama de uma camisa clara.
4. Para diagnóstico numérico, [diagnostico.py](../scripts/diagnostico.py) fornece percentis 2, 10, 50, 90 e 98 e frações de sombra e brilho. A execução do processador registra esses valores da fonte. Uma cópia de controle com --manual permite aferir a linha de base sem ajustes.
5. Se a mediana for baixa e houver pontos brancos isolados, compare o perfil noturno com contenção de realces. Luz mista exige inspeção por área. Não neutralize iluminação quente deliberada. Uma referência neutra deve ser uma superfície conhecida, difusa, limpa e não saturada. Nunca use dentes ou esclera para estimar branco.
6. Sem informação suficiente para confirmar um detalhe, mantenha-o suave ou, se o usuário tiver escolhido reconstrução, descreva-o como inferido. Uma referência de estilo não fornece traços para outra pessoa.

Para diagnóstico sem edição, prefira /diagnostico com regiões marcadas. A saída inclui coordenadas, percentis de luz, indícios de grade JPEG e alvos regionais. --faces valida quantidade de marcações faciais fornecidas. Para cabelo, tecidos, fundo ou assunto secundário use as marcações específicas. Não conte essas áreas como rostos.

# Contraluz com exterior preservado

Use /contraluz para uma pessoa ou um objeto subexposto quando o restante da cena já estiver adequado. Não aplique esta rota a um pedido apenas de análise. Para manchas, desfoque ou ruído dominante escolha o fluxo pertinente. O ajuste é exclusivamente tonal e convencional.

## Preparação

Examine a foto orientada em escala nativa. Conte os rostos e delimite cada um. Use --face para luz sem textura (F1), --protect-region para pixels intocados (F0) e --subject-region para outras áreas subexpostas. Marque cabelo, linha do couro cabeludo e fundo que devam ser excluídos com --hair-region e --background-region. Os retângulos são frações da largura e altura na ordem esquerda, topo, direita, base. O programa não reconhece pessoas, cabelos ou contornos. Use caixas pequenas e confira as margens. Se não conseguir separar uma região, restrinja o efeito ou declare a limitação.

Exemplo de geometria fictícia no diretório scripts. Substitua todas as coordenadas após examinar a fonte.

~~~bash
python pipeline.py contraluz original.png rodada --faces 1 --face .25 .22 .65 .69 --hair-region .24 .12 .66 .29 --subject-region .20 .70 .73 .95 --mode equilibrado
~~~

Informe --faces 0 para objeto sem pessoas. Quando todas as faces estiverem em F0, marque outra região do assunto. Sem alvo editável, explique a restrição. Não combine com textura, ampliação, IA ou edição global. Recomece da fonte para uma variante. A luz não soma ajustes em sobreposições.

## Verificação

Compare o centro do assunto, a linha do cabelo, o limite das máscaras e a parte clara do fundo. Observe sombras sem informação, ruído, mudança de cor e transições artificiais. O ganho nominal máximo por canal é 14, 24 ou 33 níveis em escala de 8 bits conforme a intensidade. O ganho real depende de luminosidade, ruído, largura da região e margem até a saturação. Nenhum detalhe perdido é reconstruído.

Confira no relatório backlight os indicadores outside_unchanged, exclusions_unchanged e peak. A verificação se refere à matriz de pixels na escala nativa. Compare também a cópia reaberta. Não confunda exclusão retangular com proteção anatômica automática. Pico zero indica ausência de correção efetiva. Não declare melhora por existência de arquivo. Um alerta hair_lift indica aumento acima de 12 níveis de luminância média ou de 3,5 pontos percentuais na área de realces da região marcada. É uma heurística para inspeção visual. Não diagnostica perda capilar.

Se a luz continuar insuficiente, ajuste a área ou a intensidade a partir do original e confronte o efeito com a primeira tentativa. Se houver dano visível ou alerta sem solução, não aprove a candidata. Resuma a limitação e preserve a melhor cópia segura.

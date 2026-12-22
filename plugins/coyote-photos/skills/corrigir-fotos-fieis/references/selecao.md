# Planejamento, seleção e auditoria

1. Registre a região prioritária. Classifique cada marcação como rosto protegido, outro assunto, cabelo, tecido ou fundo. O agente interpreta o que aparece na cena. O cálculo não localiza rostos automaticamente.
2. Consulte diagnostico.json. [O diagnóstico](../scripts/diagnostico_regional.py) separa medidas em escala nativa e uma visão geral reduzida. [O planejamento](../scripts/planejamento.py) usa evidência local, tamanho, contraste, estrutura e resíduo para limitar o reforço. Um rosto minúsculo ou sem informação pode ficar suave. O diagnóstico não mede identidade.
3. O fluxo avançado calcula luz, detalhe, contraste e acabamento regional. Em modo máximo, A é natural e B é avançada. Quando necessário, uma revisão reduz a força diante de risco ou reforça o detalhe fraco dentro dos limites da intensidade. Cada tentativa parte da fonte. Se a intervenção continuar insuficiente, reveja a causa, inclusive desfoque, ruído ou cor. Não continue empilhando filtros. Para evitar um quarto candidato, descarte o inferior antes da próxima comparação.
4. Leia selecao.json. [A seleção](../scripts/selecao_candidatos.py) verifica hashes e igualdade de regiões, reavalia contra a fonte e atribui 85% ao grupo prioritário, 10% às demais regiões e 5% à cena, com penalidade para a pior pessoa. Sem pessoas editáveis, use regiões indicadas ou quadro completo. F0 é uma trava de integridade. A melhoria de fundo não deve justificar perda de qualidade facial. A escala do índice não é uma nota de 0 a 10 e não substitui o julgamento visual.
5. Ausência de recomendação, clipping novo, risco estrutural, textura perdida ou índice fraco exigem revisão. A decisão visual final pode vetar a indicação. Inspecione cada rosto em escala nativa e o conjunto na mesma escala. Confira os limites geométricos e as transições. Em caso de empate, prefira o processo mais fiel. Entregue somente a vencedora e seu painel, exceto se o pedido exigir outras versões ou se uma base fiel precisar acompanhar IA.
6. Para comparar C com a base, use o seletor com a fonte original e as candidatas com relatórios adjacentes da mesma rodada. Ele não aceita montagens ou imagens externas de origem diferente. Para outros aplicativos use [comparação visual](comparacao.md). Um veto humano exclui a candidata pelo nome, incluindo a extensão.

~~~sh
python selecao_candidatos.py fonte.jpg rodada/A-natural.png rodada/B-base.png rodada/C.png --veto C.png
~~~

## Métricas internas

[metricas.py](../scripts/metricas.py) mede dispersão da luminância, média da saturação, entropia, proporção nas sombras e realces, resíduo em áreas planas, variância aproximada do laplaciano e magnitude de Sobel em duas direções. As convoluções usam aritmética de 8 bits. O SSIM é estimado em janelas de 8 × 8 sobre a luminância reduzida até 256 pixels por lado. Esses indicadores misturam textura e ruído. Serve como controle de deriva, sem equivalência garantida com bibliotecas científicas ou reconhecimento biométrico.

[A auditoria](../scripts/auditoria_processamento.py) registra a curva efetiva, motivo de seleção, controles manuais, perfil e etapas regionais. Consulte regional para conferir cada marcação, metas, ajustes e alertas. O relatório é anterior à revisão humana. Não atribua um filtro automático desligado à intensidade nem descreva o ganho de um índice como melhora visual comprovada.

## Proteção entre regiões

A prioridade das pessoas ordena os ganhos. Um alerta de risco em qualquer região, inclusive hair_lift, retira a candidata da sugestão automática. Descarte da seleção também a versão sem alteração no alvo. A inspeção visual continua obrigatória.

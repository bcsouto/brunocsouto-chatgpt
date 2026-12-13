# Restauração híbrida, reconstrução e colorização

## Antes do editor

Confirme se o pedido autoriza a operação e a área. Uma solicitação de força, nitidez ou alta resolução não libera criação de detalhes. O fluxo híbrido combina resultado convencional e candidato do editor disponível. [hibrida.py](../scripts/hibrida.py) faz a composição, sem chamar serviços de imagem. O argumento --authorized registra a escolha já autorizada e não substitui o consentimento.

1. Crie uma base nativa com --workflow hibrida ou --workflow reconstrutiva. Para preservar toda a área externa, inclua --manual sem ajustes. Marque F0, F1, F2 ou F2+ conforme o pedido e F3 apenas para reconstrução de rosto autorizada. Guarde o PNG e o relatório da mesma execução. Verifique o original e a base.
2. Defina o alvo em uma máscara PNG de 8 bits em cinza L na orientação e escala exatas da base. Nesta etapa de composição, preto é exterior imutável, branco recebe o candidato, cinza interpola. Faça transições apenas dentro do perímetro autorizado. Use máscara pontual e verifique a sobreposição na foto. Uma máscara de API com transparência usa outra convenção. Não confunda os dois formatos.
3. Use a ferramenta de edição de imagens da sessão sobre a base e descreva a intervenção com [instruções modulares](prompts-openai.md). Havendo suporte, acrescente a original com o papel explícito de referência de identidade. Solicite apenas uma correção por rodada. Verifique cada resultado contra a fonte. Volte à base se houver deriva. Não envie a terceiros nem use modelos, chaves ou parâmetros presumidos.
4. Verifique alinhamento, perspectiva, proporção, registro de bordas e tamanho. Mesmo número de pixels não garante alinhamento. Se diferirem, rejeite ou peça nova execução ao editor a partir da base. Não estique ou cole uma face deslocada. Sem acesso ao arquivo do candidato não declare composição, máscara exata ou proteção verificada.
5. Execute o compositor apenas com a base local recém-gerada e respectivo relatório confiável. Ele valida o hash da base e o formato, exclui F0/F1/F2/F2+ da máscara, verifica a área externa e reabre o PNG. Confira o resultado visualmente. A variante é sempre identificada como produzida com IA.

~~~sh
python correcao_convencional.py entrada.jpg base.png --workflow hibrida --manual --faces 1 --protect-region 0.2 0.2 0.6 0.7
python hibrida.py base.png candidato.png mascara.png reparo.png --authorized repair
~~~

Substitua as coordenadas. Em repair a máscara exige exterior preto. Em reconstruct a base deve ser reconstrutiva. Limite a máscara à perda autorizada, inclusive dentro de F3. Um defeito que cruza outra pessoa continua sujeito à proteção dela. A operação colorize usa um candidato RGB e uma base monocromática para combinar crominância sugerida com luminância da fonte. A conversão para RGB pode variar por arredondamento e saturação. Não prometa cor histórica verdadeira. Áreas protegidas conservam a aparência da base e podem ficar sem cor. Para colorir também os rostos, requer pedido compatível, em variante separada sem travas sobre esses pixels. Preserve o arquivo monocromático. F0 em L exige conservar o original em L.

O relatório e o painel da variante comparam com a base. Inspecione também a fonte original. Se uma saída do editor não passar na verificação, use a cópia convencional identificada, relate a limitação e não atribua o resultado ao fluxo completo.

## F2G e escolha de alvo

Para pedido explícito de refinamento generativo facial, marque apenas as pessoas indicadas com --guided-region. Não use esses limites para editar outras pessoas. Um pedido geral de edição híbrida ou intensa não é essa autorização. Se a pessoa solicitou F2 ou F2+, mantenha o nível. Se não houver defeito relevante fora das áreas protegidas, escolha a base e informe o limite. Evite produzir uma variante de fundo sem utilidade.

~~~sh
python pipeline.py /hibrido fonte.jpg rodada --faces 2 --face-ai-authorized --guided-region .12 .2 .38 .65 --protect-region .48 .20 .73 .63
python hibrida.py rodada/B-base.png candidato.png mascara.png rodada/C.png --authorized facial-detail
python selecao_candidatos.py fonte.jpg rodada/B-base.png rodada/C.png
~~~

Confirme o nome da base em selecao.json. Obtenha o candidato no editor de imagens disponível com autorização correspondente. Compare as feições e rejeite alterações de forma antes de compor. Use uma máscara L feita para a área autorizada. Não passe imagens de tamanho divergente. O [módulo F2G](../scripts/restauracao_hibrida.py) recusa regiões inferiores a 24 pixels no lado menor, similaridade estrutural abaixo de 0,90 e qualquer trecho ativo da máscara fora da união F2G. A contribuição se limita à diferença de alta frequência da luminância próxima a contornos existentes, até cinco níveis por canal após a base. Isso reduz o risco, sem comprovar identidade. Nas outras operações as áreas F2G também ficam bloqueadas.

Confirme os resultados da combinação e a aparência das bordas. Se faltar recurso compatível, entregue a base identificada. Nunca classifique um recorte intermediário ou uma base sem contribuição do editor como resultado híbrido.

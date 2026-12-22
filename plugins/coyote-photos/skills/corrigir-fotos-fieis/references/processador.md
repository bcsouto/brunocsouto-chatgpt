# Processador convencional 0.8.2

Use [correcao_convencional.py](../scripts/correcao_convencional.py) com Python e Pillow disponíveis na sessão. Não requer NumPy, OpenCV, conta de serviço externo, chave de API ou computador pessoal ligado. Não é uma ferramenta MCP e não cria um ambiente de código onde ele não exista.

## Limites de entrada

Os decodificadores ficam restritos a JPEG, PNG e WebP. Use arquivos locais regulares, sem links simbólicos ou junções. Mantenha a pasta de trabalho fora de diretórios compartilhados com processos não confiáveis. A verificação de caminhos não substitui o isolamento do sistema.

- A correção e a seleção do original aceitam até 50 MiB e 32 MP.
- A comparação independente aceita até 160 MiB e 52 MP por imagem opaca RGB ou L.
- A composição híbrida aceita até 160 MiB e 32 MP por imagem. Use máscaras PNG em escala de cinza de 8 bits e bases da mesma versão.
- Relatórios JSON devem ser objetos de até 4 MiB. Não misture resultados de casos diferentes.
- Não use ImageMath nas rotas de processamento. Confira o aviso [GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) ao atualizar o Pillow.

## Formatos e perfis

Aceita JPEG, PNG ou WebP estático (se o Pillow instalado oferecer o respectivo decodificador) de 8 bits, RGB ou L, ou RGBA/LA com alpha totalmente opaco, até 32 MP/50 MiB. Normaliza a orientação EXIF de 1 a 8 na cópia, mantendo a orientação visual. Registra dimensões armazenadas e normalizadas, orientação e retirada de alpha opaco no relatório. Transparência real ou declarada por metadados RGB/L exige editor compatível; não achatar silenciosamente. Não suporta RAW/HDR/HEIC, CMYK, animação ou alta profundidade; não converta silenciosamente.

RGB com ICC sRGB reconhecido é aceito: LittleCMS lê o perfil, verifica espaço RGB, descrição sRGB/IEC e comportamento de cor por transformação de amostras contra sRGB. O nome sozinho não basta. Preserva os bytes do ICC na saída; essa validação não converte a fotografia.

ICC inválido, outro espaço, perfil desconhecido ou perfil de cinza marcado interrompe antes da exportação. Use editor com gestão de cor ou cópia explicitamente convertida para sRGB, preservando o original. Nunca retire o perfil para contornar a validação. Sem ICC, aceita os valores de 8 bits sem atribuir perfil nem converter e registra a ausência. EXIF/GPS não são copiados.

## Curva automática e controles manuais

- Sem controles numéricos de edição, estimar histograma da luminância, percentis e frações de sombra e altas luzes. A curva monotônica varia por foto e intensidade. Aplicar a mesma tabela aos canais. Evitar esticar imagens de tom uniforme. Não há segmentação de pessoas, redes neurais nem síntese. A curva pode mudar a aparência das cores, mas não determina a cor correta de uma fonte de luz.
- Usar `--mode equilibrado` por padrão, `--mode conservador` para pedido leve e `--mode intenso` para maior intensidade. As intensidades relativas da curva são 1, 0,64 e 1,42 respectivamente. A diferença entre resultados depende da foto.
- A curva adaptativa permanece ativa com ajustes globais numéricos. --manual seleciona uma base neutra para ajustes isolados. Regiões de sombras ou realces suprimem a curva global por padrão. --adaptive permite combinar a curva com essas regiões se isso fizer parte do pedido. Nunca combine --manual com --adaptive.
- Para correção apenas local, preferir controle manual de sombras ou realces com a região correspondente. Uma curva automática adicional afeta também o restante da imagem fora da proteção.

## Detalhes e pouca luz

Com curva adaptativa e sem controles manuais de textura, o perfil padrão é `--detail auto`. Mediana de luminosidade abaixo de 108 em 255 ou pelo menos 37% dos pixels abaixo de 76 acionam o perfil de pouca luz. Estes limiares são heurísticas. `--detail night` seleciona esse perfil mesmo sob iluminação mista. `--detail off` desliga o processamento automático de textura. Fotos muito pequenas ou com pouco sinal podem dispensar essa etapa.

1. Estimar irregularidades de luminância e cor separadamente, em até nove amostras na escala nativa. O percentil 75 do resíduo é um indício de ruído, sem identificar a causa. Com pouca evidência, a suavização pode ficar inativa.
2. Concentrar a redução em sombras de baixa variação, preservando transições. Realçar bordas em duas escalas com correção limitada e controle de extremos locais. Preservar grão ou textura intencional com o perfil desligado se necessário. Não inferir detalhes perdidos.
3. A execução por blocos usa margens para evitar emendas. Verificar `detail.profile`, `residual_p75`, `chroma_residual_p75` e `denoise_enabled` no relatório quando presentes. Nenhum valor substitui a comparação.

--manual desliga a curva e o perfil de textura padrão. Para aplicar só o filtro noturno, use --manual --detail night. Se especificar --denoise, mesmo zero, omita --detail auto ou night. Apenas a redução automática será substituída. --sharpen manual substitui a nitidez automática e desativa reforço regional de textura para impedir duplicação. --detail off recusa filtros de textura positivos.

## Preservar a textura sem bloquear a luz

Para cada rosto que possa receber ajustes de luz ou cor, usar `--tone-only-region esquerda topo direita baixo` nas coordenadas normalizadas descritas abaixo. Até 100 áreas por tipo. O script repõe o resultado fotométrico anterior aos filtros de textura nesses retângulos, inclusive quando o filtro é manual. Confere os valores antes da proteção exata e de eventual redução. A chave `tone_only_pre_resize_verified` só confirma essa etapa. As coordenadas constam de `tone_only_regions_pixels_xyxy_exclusive`. Em interseções, a proteção exata tem prioridade. Não usar redimensionamento para prometer igualdade de pixels. A transição externa pode atenuar o efeito também nas vizinhanças da área.

## Proteção exata

Medir cada área na imagem com orientação EXIF já aplicada. Informar `--protect-region esquerda topo direita baixo` com quatro frações de 0 a 1 na ordem x0 y0 x1 y1. Dividir x pela largura e y pela altura. Usar a borda externa após o último pixel à direita e abaixo. O script arredonda para fora. Repetir até 100 vezes. Não inventar coordenadas. Incluir rosto inteiro e margem, inclusive pessoas ao fundo. Conferir sobreposições, que podem proteger partes do cenário.

A proteção repõe a área original após todas as correções, com transição externa de raio relativo ao lado menor (`--protect-feather` entre 0 e 0,05, padrão 0,012, zero para borda dura). Cada núcleo é comparado byte a byte com a entrada decodificada e orientada depois da reabertura do PNG. Falha invalida a exportação. Não combinar proteção com `--max-edge`. Em `protected_regions_pixels_xyxy_exclusive`, conferir contagem e limites. `protected_export_verified` verdadeiro confirma os pixels desses retângulos. Não atesta que todos os rostos estejam cobertos.

## Intervalos manuais

| Controle | Conservador | Equilibrado | Intenso |
| --- | --- | --- | --- |
| --exposure (EV) | −1 a 1 | −1 a 1 | −2 a 2 |
| --contrast | 0,9 a 1,15 | 0,82 a 1,35 | 0,65 a 1,8 |
| --saturation | 0,9 a 1,1 | 0,8 a 1,25 | 0 a 1,7 |
| --gamma | 0,9 a 1,1 | 0,9 a 1,1 | 0,65 a 1,5 |
| --red / --green / --blue | 0,9 a 1,1 | 0,9 a 1,1 | 0,7 a 1,4 |
| --red-curve / --green-curve / --blue-curve | −0,15 a 0,15 | −0,15 a 0,15 | −0,5 a 0,5 |
| --shadows / --highlights | 0 a 0,35 | 0 a 0,55 | 0 a 0,75 |
| --denoise | 0 a 0,15 | 0 a 0,15 | 0 a 0,4 |
| --sharpen | 0 a 0,5 | 0 a 0,8 | 0 a 1,5 |

Gamma abaixo de 1 abre tons. As curvas de canal atenuam a mudança nos extremos. Usar cor só em RGB. Na etapa de sombras, o preto absoluto permanece e o ganho zera quando o canal máximo chega a 244. Realces suavizam tons claros sem recuperar informação saturada. Limitar a ação com `--shadow-region` ou `--highlight-region` repetíveis nas mesmas coordenadas normalizadas. Exigem valor positivo no respectivo controle. `--shadow-feather` e `--highlight-feather` entre 0 e 0,5 suavizam bordas, padrão 0,15. Não são áreas de preservação exata. Mediana misturada e máscara de nitidez vêm depois e podem prejudicar textura.

## Etapas avançadas

Use --workflow avancada por padrão. As opções hibrida e reconstrutiva também usam esses ajustes na base, salvo no fluxo manual. O fluxo natural preserva os controles anteriores. Consulte [modos](modos.md) e [proteções](protecao-facial.md).

1. A curva adaptativa em pouca luz é misturada com 26% da fonte nas modalidades avançadas para preservar profundidade. --neutral-region x0 y0 x1 y1 mede a mediana RGB de uma superfície neutra escolhida visualmente, limita a força da correção e recusa amostras extremas. A operação antecede os ganhos individuais dos canais.
2. Após exposição, cor, sombras e realces, --rolloff 0..1 comprime luminosidades acima de 170 sem inventar detalhe. No fluxo automático, ativa-se apenas se o percentil 98 ultrapassar 197, a mediana ficar abaixo de 170, a amplitude útil superar 50 e não houver --highlights positivo.
3. [Iluminação](../scripts/iluminacao.py) permite abrir sombras em regiões F2+, F2G e assunto quando há sinal de subexposição e não foi solicitada abertura manual positiva. O máximo de máscaras sobrepostas evita somar o mesmo ganho duas vezes. Essa etapa antecede os filtros de textura.
4. --deblock 0..1 suaviza descontinuidades fracas na grade de oito pixels. No JPEG automático avançado a evidência de grade em duas direções deve atingir 0,65 nível médio e a força automática é limitada a 0,48. Confira a presença de blocos alinhados. Rotação, reamostragem e recorte podem deslocar a grade. Em seguida operam os filtros de ruído e nitidez em [detalhes.py](../scripts/detalhes.py).
5. --deblur 0..1 reforça transições suaves por correção residual limitada. Não corrige movimento extenso. Comece em 0.25 se a falta de foco for discreta. Não combine com --sharpen. Evite texto ambíguo e microdetalhe inexistente.
6. --clarity 0..1 atua sobre diferenças de luminância em escala maior, com atenuação nos extremos e bordas fortes. Veja [contraste local](../scripts/contraste_local.py). É automático nas modalidades avançadas com sinal e textura habilitados.
7. [Textura](../scripts/textura.py) usa [contraste em múltiplas escalas](../scripts/contraste_multiescala.py), [nitidez adaptativa](../scripts/nitidez_adaptativa.py) e [limites faciais](../scripts/protecao_facial.py). --regional-strength aceita 0 a 1,35. O reforço local opera no fluxo avançado adaptativo com perfil ativo e sem --sharpen manual. --subject-region, --fabric-region, --hair-region e --background-region usam as mesmas frações normalizadas e são opcionais. Marque somente áreas pertinentes. O fundo recebe menos força. Filtragem isolada de textura depende de composição específica. Esses retângulos não confinam toda a correção.
8. Aplique as proteções, valide e só então exporte. Use --faces para conferir a quantidade de regiões faciais declaradas e --detail-region para limitar a intervenção de textura F2.

Ajustes de cor, textura e iluminação gerais convivem com o perfil adaptativo. Para isolar um controle, selecione --manual. --detail off desativa o perfil de textura e não aceita deblur, deblock, clarity, denoise ou sharpen positivos. A escolha de --manual isolada serve como controle neutro. --deblock 0 desativa o ajuste automático de grade. --diagnose-only exige um novo JSON como destino e não exporta imagens.

## Exemplos de sintaxe

Usar o caminho real do script. As coordenadas são ilustrativas.

~~~sh
python correcao_convencional.py foto.jpg copia.png
python correcao_convencional.py retrato.jpg textura.png --faces 1 --detail-region 0.30 0.15 0.70 0.65 --adaptive --clarity 0.5
python correcao_convencional.py noite.jpg ambiente.png --adaptive --detail night --rolloff 0.65 --shadows 0.12
python correcao_convencional.py grupo.jpg luz.png --detail night --tone-only-region 0.20 0.27 0.40 0.60 --tone-only-region 0.61 0.29 0.78 0.54
python correcao_convencional.py clara.jpg tons.png --detail off
python correcao_convencional.py foto.jpg protegida.png --mode intenso --protect-region 0.2 0.3 0.4 0.6 --protect-region 0.6 0.4 0.8 0.7
python correcao_convencional.py foto.jpg cor.png --manual --green-curve 0.025
python correcao_convencional.py foto.jpg local.png --shadows 0.28 --shadow-region 0.1 0.5 0.6 0.95
~~~

## Exportação

Gerar um PNG novo e os arquivos .comparacao.png e .report.json. Sombras e realces manuais positivos produzem as respectivas máscaras .sombras.png e .realces.png. O script recusa sobrescrita. Para [ampliação](ampliacao.md) use uma derivada separada. Sem proteção, `--max-edge` apenas reduz proporcionalmente se necessário, por Lanczos. `--comparison-edge` afeta só a prévia (64 a 2048, padrão 960). Usar `--limit-note` para descrever em até 500 caracteres um limite observado.

O relatório inclui parâmetros, curvas, mudança antes de qualquer redução, integridade, dimensões, perfil e saturação dos extremos. O limite de aumento da fração de preto ou branco em cada canal é de 0,5, 1 e 2 pontos percentuais nos modos conservador, equilibrado e intenso. Se excedido, recuar. A revisão visual fica pendente no relatório. Inspecionar a imagem mesmo quando os testes de integridade passam. Não oferecer arquivo que falhou.

Para --backlight consulte [contraluz](contraluz.md). O relatório registra a versão do processador e as verificações espaciais.

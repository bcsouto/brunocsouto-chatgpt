# Ampliação após a validação

Preserve a base nativa com o relatório e crie uma derivada. Use [ampliacao.py](../scripts/ampliacao.py) pelo processador em modo manual, sem reaplicar a curva. Não combine --upscale com retângulos, fluxo documental, base híbrida ou --max-edge. A entrada desta etapa é a cópia já validada. Preserve a indicação de IA se a base veio de geração, mesmo que o redimensionamento em si seja convencional.

~~~sh
python correcao_convencional.py aprovada.png ampliada.png --manual --upscale 3840 --resample adaptive --limit-note "Ampliação convencional da cópia validada."
~~~

- --resample lanczos interpola preservando a proporção. Recomendado para F0 ou F1 quando o usuário também pede ampliação em uma segunda cópia.
- --resample adaptive interpola e realça transições com limites locais. Examinar cabelo, letras e bordas em escala nativa. Se surgir halo, usar Lanczos simples.
- --upscale recebe pixels do lado maior, acima do tamanho atual e até 8192, com teto de 52 milhões de pixels e memória suficiente. Use 2048, 3840 ou 7680 como referências de lado maior quando não houver dimensão específica. Em 3:4 vertical, lado maior 3840 gera 2880 × 3840. Especifique largura e altura reais. Não force 16:9 nem corte conteúdo.
- A saída ampliada pode exceder os limites de reentrada de 32 MP ou 50 MiB. Parta sempre da base nativa. Para redução use --max-edge apenas se solicitada, preservando a versão protegida.
- Super-resolução neural depende de recurso específico disponível e autorização compatível com inferência de detalhes. O pacote não incorpora pesos neurais. Nunca chame interpolação ou criação de pixels de recuperação comprovada. Uma ampliação não garante maior fidelidade.

## Escolha da dimensão

[ampliacao_inteligente.py](../scripts/ampliacao_inteligente.py) avalia a geometria e sugere uma derivada. Com /ampliar sem alvo explícito, sugere o dobro do lado maior abaixo de 1600 pixels e mantém o original nos demais casos. Se houver pedido de impressão, use --cm para o lado maior e --ppi para densidade de 72 a 1200, padrão 300. Não misture --edge e --cm. Se a imagem já atender ao tamanho, informe que a base basta. Abaixo de 900 pixels ou em ganho maior que 2×, destaque a limitação de detalhe. Se o limite do programa for excedido, informe a dimensão possível antes de oferecer outra opção. Fora do comando de ampliação, a recomendação é apenas informativa.

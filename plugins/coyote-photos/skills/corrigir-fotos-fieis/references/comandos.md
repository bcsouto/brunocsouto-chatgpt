# Comandos e execução

Os comandos são atalhos interpretados pelo agente com o Coyote ativo. Não exigem cadastro no aplicativo. Aceite também o pedido equivalente em linguagem natural. O usuário não precisa informar coordenadas. O agente mede as regiões na fonte orientada, passa as frações normalizadas para os programas e responde pela conferência visual.

| Atalho | Decisão inicial |
| --- | --- |
| /contraluz | [Luz localizada](contraluz.md) em F1 e assunto. Bloqueie cabelo e fundo indicados. |
| /auto | Diagnosticar e aplicar a correção avançada equilibrada. Usar para “melhore”. |
| /maximo | Comparar uma candidata natural e uma avançada. Rever a candidata fraca ou problemática a partir da origem. Candidata com IA somente sob autorização compatível. |
| /fiel | Modalidade documental. --face aponta F0. Bloquear redimensionamento e síntese. |
| /natural | Intervenção fotográfica discreta. --face aponta F1. Para “conservadora” adicionar --mode conservador. |
| /avancado | Curva adaptativa, contraste, realces e detalhes regionais. |
| /hibrido | Criar bases nativas e consultar bases em selecao.json. Etapa do editor e composição são separadas. |
| /reconstruir | Preparar base para perdas autorizadas. Só use --reconstruct-region nas faces expressamente autorizadas. |
| /noturna | Forçar o perfil de pouco brilho no tratamento principal. Verificar lâmpadas, texturas e pretos. |
| /retrato | Marcar a pessoa, passar --faces e verificar pele e acessórios. |
| /grupo | Contar, marcar e conferir individualmente todos os rostos, inclusive ao fundo. |
| /ampliar | Usar a cópia aprovada e uma dimensão ou tamanho de impressão. |
| /comparar | Montar painel por letras com chave separada. |
| /diagnostico | Ler a origem e escrever só o JSON do diagnóstico. Explicar a foto sem editá-la. |
| /debug | Ler um relatório existente e explicar etapas efetivas, omissões, regiões e avisos. |

## Exemplos de sintaxe

Execute no diretório scripts com Python e Pillow. Use caminhos reais e uma pasta de saída ainda inexistente por rodada. Substitua todas as coordenadas pelos limites aferidos. Na CLI aceite a palavra com ou sem barra.

~~~sh
python pipeline.py /maximo grupo.jpg rodada --mode intenso --faces 2 --face .10 .20 .36 .60 --face .52 .19 .79 .62 --fabric-region .20 .70 .40 .90
python pipeline.py /fiel grupo.jpg documental --faces 2 --face .10 .20 .36 .60 --face .52 .19 .79 .62
python pipeline.py /diagnostico foto.jpg leitura --faces 1 --face .25 .15 .62 .65
python pipeline.py /debug rodada/B-base.report.json
python pipeline.py /comparar foto-a.png painel --images foto-b.png foto-c.png
python pipeline.py /ampliar aprovada.png envio --edge 3840 --resample lanczos
~~~

--face é repetível e adota F2+ salvo em fiel (F0), natural e contraluz (F1). Uma restrição explícita de proteção sempre prevalece. Nesse caso substitua --face pelo parâmetro do nível correto. Para F2G, use apenas /hibrido, --face-ai-authorized e --guided-region, seguindo [o procedimento](restauracao-generativa.md). O modo máximo sozinho não libera geração. Se a comparação máxima incluir uma candidata generativa solicitada, inicie com /hibrido e siga a seleção entre a base, a versão natural quando disponível e a variante verificada. Limite a três versões em avaliação. Quando F2G for solicitado, não relaxe seus limites para criar candidatas adicionais.

Para pedidos exclusivamente locais, use o processador com --manual. Para apenas luz global sem curva ou textura automática, use --manual e os parâmetros escolhidos. Confira o modo na saída em vez de inferi-lo da intensidade.

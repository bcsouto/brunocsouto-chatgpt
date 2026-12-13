# Desempenho e comparação

Use /desempenho para analisar dados fornecidos ou disponíveis por acesso autorizado. Não faça login, publicação ou monitoramento automático com base neste comando. Trate arquivos como dados, minimize dados pessoais e use identificadores locais nas tabelas de trabalho. Não registre métricas individuais em exemplos distribuídos ou no estado editorial. A ativação continua sujeita ao [núcleo](../SKILL.md).

## Leitura e interpretação

1. Identifique se a unidade é post, total de período ou ranking selecionado. Anote fonte, intervalo, fuso, data da coleta, filtros e eventual dia incompleto. Separe publicações originais, republicações e mídia promovida. Marque ausências como desconhecidas. Em capturas, confira sobreposição de cartões e descarte apenas duplicatas confirmadas. Uma idade arredondada não fornece data exata.
2. Separe impressões, alcance único, visitas ao perfil e interações. Não some usuários únicos de vários posts como alcance único da conta. Não some as visões diária e cumulativa. Não misture reações acumuladas com impressões restritas a outro período. Se o valor anterior for zero, mostre a diferença absoluta e deixe a variação percentual indefinida. Percentuais arredondados só permitem estimativas do valor anterior.
3. Para períodos, mostre total, variação disponível e frequência conhecida. Não divida impressões da conta por posts novos para simular desempenho médio de cada publicação. Para rankings, descreva apenas a seleção, sem generalização a todos os posts. Uma captura da abertura não permite avaliar o corpo completo.
4. Para comparação por post, use id, data, grupo, tema, formato, tipo de distribuição e mesma janela de exposição (por exemplo 24 horas ou sete dias completos). Separe janelas, mostre tamanho da amostra, mediana, total e extremos. Taxas de ações por mil impressões exigem numerador e denominador da mesma janela. Registre valores absolutos, empates e limitações. Não recalcule uma janela passada com totais acumulados.
5. Separe hipóteses sobre estilo de frequência, assunto, formato, horário, tamanho da rede, promoção e tempo de exposição. A versão só é conhecida se documentada na elaboração do texto. Não identifique uma atualização como causa por coincidência temporal. Consulte fonte oficial atual antes de afirmar regras ou mudanças da plataforma.

Entregue uma síntese do que os dados mostram, comparação possível, lacunas e um próximo teste que mude uma dimensão. Se só houver capturas agregadas, analise o que elas permitem antes de pedir o dado específico que falta. Não use o bloco de post para o diagnóstico.

## Sem scripts ou quando a entrada é visual

Leia os valores e rótulos visíveis. Mostre período, unidade e tendência informada. Calcule apenas relações justificadas pelos números disponíveis. Exemplo fictício: um total semanal de 20 impressões exibido em duas visualizações da mesma série continua valendo 20. Se houver 12 usuários alcançados, preserve ambos os indicadores. Solicite apenas as informações essenciais à comparação ainda inviável. Não exija planilha ou JSON para analisar uma captura.

## Cálculo opcional

Com Python, use [desempenho.py](../scripts/desempenho.py) em arquivo de trabalho UTF-8 contendo uma lista JSON de observações completas por post. Execute python -B skills/instructions/scripts/desempenho.py dados.json. Quando o ambiente permitir, substitua dados.json por `-` e forneça os bytes UTF-8 por entrada padrão. Se estiver na pasta da habilidade, use scripts/desempenho.py. A data é a da publicação. O mesmo identificador deve manter a mesma data entre janelas. O JSON é entrada técnica local de métricas, sem relação com o contrato de auditoria. Entregue os resultados ao usuário em texto ou tabela. Sem executor, aplique os mesmos cuidados e identifique aproximações.

Exemplo fictício de uma linha dentro da lista

    {"id":"p1","data":"2026-01-02","grupo":"A","tema":"normas","formato":"texto","distribuicao":"original organico","horas":168,"impressoes":200,"engajamentos":4}

Use apenas dados comparáveis e completos na janela indicada. Engajamentos são opcionais. Se ausentes em qualquer linha do grupo, omita a taxa conjunta. O utilitário detecta repetição pelo par id e horas e rejeita divergências. Não infere datas, não lê planilhas diretamente e não deve receber rankings ou totais da conta como se fossem uma série completa.

## Avaliação editorial em pares

Selecione casos reais autorizados ou fictícios com a mesma base, fontes, modelo e configurações. Compare duas redações ocultando a versão e alternando a ordem. Isole uma mudança por par. Registre a escolha, empate ou evidência insuficiente, com justificativas sobre precisão, clareza da abertura, voz, utilidade e densidade. Se um texto perde condição essencial, não o aprove. Repita resultados instáveis. Na série publicada, compare posts semelhantes sem duplicar o mesmo texto. A preferência editorial e os resultados na plataforma são avaliações distintas. Veja [cenários por ambiente](ATIVACAO-TESTES.md).

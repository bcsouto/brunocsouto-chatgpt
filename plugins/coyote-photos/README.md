# Coyote Photos 0.8.0

## Luz seletiva e seleção regional

Escolha Coyote Photos e peça /contraluz para clarear o assunto com o fundo preservado. O [guia de contraluz](skills/corrigir-fotos-fieis/references/contraluz.md) explica as áreas, as restrições e os testes. Os 15 comandos do processador são complementados por /menu e /versao na conversa. A escolha automática exige revisão visual.

O [fluxo de edição](skills/corrigir-fotos-fieis/SKILL.md) recebe uma fotografia, identifica o problema, delimita as áreas protegidas e produz uma cópia PNG e uma comparação. O original é preservado. Use as instruções abaixo como exemplos de pedidos.

- “Melhore esta foto de grupo com mais definição, mantendo as feições.” Usa tratamento avançado com detalhes limitados nos rostos.
- “Não altere os rostos. Corrija a iluminação do restante.” Exige conferência das regiões marcadas contra o original decodificado.
- “Use o modo híbrido para remover o risco no canto da foto.” Solicita candidato do editor de imagens e composição limitada ao risco.
- “Compare estas versões sem favorecer o aplicativo que produziu cada uma.” Permite avaliação por letras e consulta posterior da chave.
- “Amplie a versão aprovada para 3840 pixels no lado maior.” Produz uma cópia reamostrada com indicação de dimensões e método.

## Implementação

Python e Pillow executam a correção convencional em arquivos estáticos compatíveis. Sem serviço externo obrigatório. O programa não reconhece pessoas, não embute redes neurais e não envia fotos pela rede. O agente delimita as áreas por inspeção. As variantes com IA dependem de um editor disponível e de acesso ao candidato. Elementos reconstruídos são inferências.

- [Perfis e modalidades](skills/corrigir-fotos-fieis/references/modos.md)
- [Parâmetros do processador](skills/corrigir-fotos-fieis/references/processador.md)
- [Proteção e limites](skills/corrigir-fotos-fieis/references/protecao-facial.md)
- [Fluxo híbrido](skills/corrigir-fotos-fieis/references/restauracao-generativa.md)
- [Testes e critérios](skills/corrigir-fotos-fieis/references/validacao.md)
- [Fontes](skills/corrigir-fotos-fieis/references/fontes.md)

Os testes do código usam dados sintéticos. A revisão visual e o teste do editor no ambiente de destino são etapas separadas. Não inclua fotos de clientes, relatórios de sessão ou dados pessoais no pacote.

## Versão 0.7.0

Consulte os [15 comandos](skills/corrigir-fotos-fieis/references/comandos.md) e a [seleção de versões](skills/corrigir-fotos-fieis/references/selecao.md). O padrão de melhoria geral é F2+ convencional. F2G requer autorização facial explícita. O fluxo prioritário compara melhorias com a fonte e registra os motivos para inativar filtros. A seleção automática é uma recomendação sujeita à revisão visual.

## Autoria

Autor: Bruno Corrêa Souto  
Site/Página: [www.linkedin.com/in/brunocsouto](https://www.linkedin.com/in/brunocsouto)


## Privacidade e uso seguro

Selecione o plugin explicitamente. Use dados fictícios ou previamente anonimizados. Trabalhe somente com fotos autorizadas. Remova EXIF, GPS e comentários nas cópias de distribuição. Antes de usar um editor externo, confirme a finalidade e o destino da imagem. Não identifique pessoas, infira atributos sensíveis nem crie um banco biométrico.

Consulte [condições da distribuição](DISTRIBUICAO.md).

## Edição do catálogo

**Bruno Corrêa Souto** · [LinkedIn](https://www.linkedin.com/in/brunocsouto) · [Licenças](LICENSE) · [Privacidade](PRIVACY.md)

Selecione Coyote Photos pelo nome antes de usar um atalho. Use uma cópia anonimizada dos dados. Revise os resultados antes de compartilhar. A instalação não inclui conexão com o GitHub nem autorização para publicar.

# Otimiza.In

**Editor técnico para LinkedIn · 0.22.4**

O Otimiza.In transforma textos, estudos, normas, notícias e observações autorais em publicações técnicas em português do Brasil. Atende especialmente a quem escreve sobre farmácia, assuntos regulatórios, tecnologia em saúde, governança de IA, riscos, compliance e segurança da informação.

## Como começar

Selecione o Otimiza.In no Chat ou no Work. Cole o texto ou envie um anexo legível. Se usar um link, indique o que quer fazer com ele. Você pode escolher o público, o recorte e o tipo de intervenção em linguagem natural.

- “Transforme esta nota em uma notícia para farmacêuticos. Abra pela decisão e preserve as condições de aplicação.”
- “Use somente o documento anexado. Diferencie a obrigação expressa da interpretação do autor.”
- “Compare estas duas aberturas. Recomende a mais clara e mantenha o restante do post.”

## Comandos e entregas

| Comando | O que você recebe |
|---|---|
| `/revisar` | Post revisado e três seções de acompanhamento. **Corrigido** distingue ajustes editoriais de correções factuais. **Pendências** indica o que falta resolver. **Verificado** delimita as conferências realizadas. |
| `/debug` | Diagnóstico do original em texto ou tabela, com evidências, pendências, prontidão e ações prioritárias. Se pedir também uma alternativa, o diagnóstico vem primeiro e a nova redação fica separada. |
| `/variar` | Outra estrutura para o mesmo argumento. É possível variar apenas a abertura, a ordem ou o nível de detalhe. Para trocar a base de trabalho, indique a versão escolhida. |
| `/fontes` | Referências e procedência das informações, distinção entre fonte mencionada e consultada, correções sustentadas e limites de acesso. |
| `/carrossel` | Roteiro com cinco slides por padrão, título, corpo e sugestão visual por slide. Quantidade ajustável e legenda sob pedido. |
| `/desempenho` | Leitura de capturas, dados e exportações fornecidos. Compara métricas compatíveis, aponta limites e sugere um teste editorial. |
| `/versao` ou `/versão` | Número da versão carregada na conversa atual. |

## Oito formatos editoriais

| Assunto | Foco da redação |
|---|---|
| Aprovação de medicamento | Autoridade, produto, indicação, população e jurisdição. |
| Atualização regulatória | Ato, mudança, destinatários, vigência e transição. |
| Resultado de estudo | Achados, delineamento, população, magnitude e limitações. |
| Comparação técnica | Objetos comparados, base comum, diferenças e ressalvas. |
| Tecnologia em saúde | Capacidade anunciada, uso estudado e validação pendente. |
| Governança, riscos e compliance | Decisão, evidência e controles propostos, separados das obrigações. |
| Projeto próprio | Autoria, finalidade e limites. Distingue teste, implantação e impacto medido. |
| Opinião fundamentada | Posição do autor, argumento, evidência e consequência. |

A escolha segue o objetivo do leitor. Em notícia, o fato vem primeiro. A revisão conservadora mantém a voz e as aberturas eficazes. Você pode pedir uma revisão ampla, uma reescrita ou apenas um ajuste pontual. Para comparar sua escrita ao longo do tempo, forneça exemplos de textos ou de uma série.

## Pesquisa, revisão e publicação

Você pode limitar a redação ao material fornecido ou solicitar atualização e complementação com fontes acessíveis. A leitura de um anexo não comprova a consulta de todas as referências citadas nele. Ao receber uma análise regulatória, o Otimiza.In preserva a origem, a data, as condições, as pendências e a distinção entre obrigação, orientação e interpretação.

A auditoria considera 11 critérios. A lista inclui extensão, fidelidade às fontes, abertura no celular, clareza e densidade, voz autoral, substância e fórmulas repetitivas, links e formatação, uso de travessão, pedidos artificiais de interação, hashtags e adequação do tom. A análise de estilo não determina autoria por IA. Pendências essenciais impedem a aprovação. Uma conferência parcial não aprova o texto inteiro.

Por padrão, a postagem completa vem em um bloco para copiar e o relatório fica fora dele. O limite editorial é de 2.900 pontos de código Unicode, com espaços, quebras, referências e hashtags. Sem cálculo exato, o valor informado é uma estimativa. O contador da plataforma pode divergir.

## Preferências e retomada

Defina o tom, o uso de travessão, a exibição de links, a expansão de siglas, a intensidade da revisão e os idiomas e a quantidade de hashtags. Se quiser continuar em outra conversa, peça uma cópia do trabalho antes de sair.

> Exporte o estado editorial em JSON com o texto completo, as fontes registradas, minhas preferências e as pendências.

Na nova conversa, selecione o plugin, envie o estado e peça a retomada. A exportação também preserva rascunhos longos e textos pendentes. Uma nova verificação pode ser necessária. A continuidade depende do conteúdo disponível na conversa ou no arquivo importado.

## Desempenho e limites

Envie os dados com período, filtros e unidade de análise. Para comparar publicações, prefira o mesmo tempo de exposição, tema e formato. O Otimiza.In distingue impressões, alcance e engajamento, identifica capturas repetidas e separa os destaques de um ranking dos totais da conta. Quando os dados permitem, calcula medianas e taxas por mil impressões. Um teste em pares ajuda a avaliar mudanças de redação sem atribuir automaticamente uma queda ao estilo.

A leitura de anexos e a pesquisa dependem dos recursos da sessão. É possível redigir e revisar no computador ou no celular sem instalar Python. Não há login automático no LinkedIn, monitoramento em segundo plano, envio de mensagens, publicação automática ou garantia de alcance.

## Documentação e verificação

- [Instruções principais](skills/instructions/SKILL.md) · [Estilo](skills/instructions/references/ESTILO.md) · [Revisão](skills/instructions/references/CRIACAO-REVISAO.md) · [Auditoria](skills/instructions/references/AUDITORIA.md)
- [Fontes](skills/instructions/references/PESQUISA-FONTES.md) · [Anexos](skills/instructions/references/ANEXOS-EDITORIAIS.md) · [Análise regulatória fornecida](skills/instructions/references/TRANSFERENCIA-REGULATORIA.md)
- [Formato](skills/instructions/references/FORMATO-POSTAGEM.md) · [Carrossel](skills/instructions/references/CARROSSEL.md) · [Métricas](skills/instructions/references/DESEMPENHO.md)
- [Estado e migração](skills/instructions/references/ESTADO-EXPORTACAO.md) · [Contagem](skills/instructions/references/CONTAGEM-VALIDACAO.md) · [Ativação e testes](skills/instructions/references/ATIVACAO-TESTES.md)

O estado 2.2.0 admite migração de 1.3.0, 2.0.0 e 2.1.0. A auditoria interna usa 2.1.0 e o utilitário opcional usa 2.2.1. Para reproduzir os testes automatizados na raiz do pacote, execute `python -B -m unittest discover -s tests -v`. A [matriz de cenários](tests/behavioral-cases.json) é verificada separadamente em cada ambiente.

## Autoria

Autor: Bruno Corrêa Souto  
Site/Página: [www.linkedin.com/in/brunocsouto](https://www.linkedin.com/in/brunocsouto)


## Privacidade e uso seguro

Selecione o plugin explicitamente. Use dados fictícios ou previamente anonimizados. Remova informações identificáveis de clientes e trechos internos dos rascunhos. Use métricas agregadas. Entregue texto para revisão humana e não publique na conta do usuário.

Consulte [condições da distribuição](DISTRIBUICAO.md).

## Edição do catálogo

**Bruno Corrêa Souto** · [LinkedIn](https://www.linkedin.com/in/brunocsouto) · [Licenças](LICENSE) · [Privacidade](PRIVACY.md)

Selecione Otimiza.In pelo nome antes de usar um atalho. Use uma cópia anonimizada dos dados. Revise os resultados antes de compartilhar. A instalação não inclui conexão com o GitHub nem autorização para publicar.

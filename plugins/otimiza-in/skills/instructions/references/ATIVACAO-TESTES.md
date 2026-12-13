# Ativação e verificação por ambiente

## Política efetiva

O Otimiza.In entra no fluxo editorial apenas quando selecionado, solicitado nominalmente ou já ativo no trabalho corrente. Abrir seus arquivos para auditoria técnica não aciona criação de postagem. Assunto relacionado a pharma, IA, GRC ou segurança e comandos genéricos isolados não autorizam substituir a tarefa por esse fluxo.

`allow_implicit_invocation: true` continua habilitado para descoberta. É uma exceção de compatibilidade, não ampliação de escopo: o histórico 0.19.2 relata indisponibilidade no Work quando a descoberta foi restringida. O registro original desse diagnóstico não acompanha a versão herdada, portanto não é um teste reproduzido nesta versão.

A documentação do Codex prevê `false` para impedir invocação implícita, preservando a invocação explícita da skill. Seleção de plugin e invocação direta de skill devem ser testadas separadamente. Não trocar esse valor sem verificar ambos os caminhos no Work e no Codex. A descrição e a guarda inicial do núcleo limitam o uso com o valor atual.

## Verificação em cada dispositivo

Em uma conversa nova no Work, selecione o Otimiza.In e envie /versao. Compare o resultado com a versão do manifesto. Repita separadamente na web, no aplicativo para PC e no celular quando disponíveis, registrando ambiente e evidência reais. Verifique também um texto colado, uma captura e uma retomada. Uma execução no PC não comprova execução no celular. Se uma instalação anterior for exibida, confira a conta e o espaço de trabalho e teste em conversa nova. Não altere permissões nem publique cópias para contornar diferenças entre ambientes.

## Casos comportamentais

Execute os casos de [behavioral-cases.json](../../../tests/behavioral-cases.json) em Chat, Work e Codex. Use uma conversa limpa por cenário e ambiente. A matriz fornece texto fictício ou fonte real indicada, modo de invocação e precondições. Para a retomada, use duas conversas e transfira somente o estado exportado. Comece no Work pelos casos essential, partial_opening, compound_debug e source_roundtrip. Registre a versão efetivamente instalada e um excerto da saída em resultados[ambiente], com PASSOU, FALHOU ou NAO_EXECUTADO. Uma precondição ausente ou superfície sem invocação direta fica como NAO_EXECUTADO, com o motivo. O campo invocacao indica a ação do testador na interface, separada do prompt. A seleção explícita, o pedido nominal, a invocação direta disponível e a negativa por tema/comando são casos distintos. Preserve somente dados de teste necessários.

Critérios principais:
- Seleção explícita e pedido nominal iniciam o fluxo; mera coincidência temática não.
- /debug isolado apenas diagnostica; o pedido composto separa diagnóstico e alternativa; /revisar corrige e relata; fragmentos mantêm escopo proporcional.
- Pendência essencial impede aprovação, mesmo com apenas um critério em atenção.
- Um rascunho é exportável sem apagar texto; pedido explícito de texto longo ajusta o limite.
- Sem executor, não declarar EXACT; com executor, recontar o texto final.
- A versão indicada pelo operador passa a ser a base, sem restauração silenciosa.
- Artigo fornecido: preservar qualificadores e lacunas, distinguir proposta de obrigação e gerar exatamente as hashtags pedidas.

## Comparação editorial

Na versão 0.22.0, inclua noticia, abertura_preservada, voz, conservadora, densidade, formato_comparacao, serie, pesquisa_seletiva, preferencias, ranking, janelas e pares. Para preferencias, importe o estado exportado em conversa limpa, peça a redação e confira a distribuição de idiomas. Para pares, alterne a ordem. Registre separadamente o comportamento observado e os cálculos locais seguindo [desempenho](DESEMPENHO.md).

## Testes determinísticos

Na raiz do pacote:

```text
python -B -m unittest discover -s tests -v
```

A suíte usa somente a biblioteca padrão, testa o helper real e os contratos incluídos, com casos positivos e negativos. Inclui migração, contagem Unicode, limiares, pendências, escopo parcial, preservação de texto, manifesto e referências. Não acessa a rede, publica conteúdo ou simula um teste comportamental de modelo.

Os schemas dinâmicos dependem do helper para comparar o comprimento com um limite numérico escolhido pelo usuário; JSON Schema padrão não compara dois campos arbitrários. A validação de um JSON também não verifica a veracidade do texto nem a completude das pendências declaradas.

O registro de execução da atualização é entregue separadamente. Não confunda cobertura de contratos com certificação de todos os ambientes.

## Documentação oficial consultada

- [Estrutura e precedência dos manifestos](https://developers.openai.com/plugins/build/plugins)
- [Construção e teste de skills](https://developers.openai.com/plugins/build/skills)
- [Invocação explícita e implícita](https://learn.chatgpt.com/docs/build-skills)
- [Metadados para plugins somente com skills](https://developers.openai.com/plugins/deploy/submission)

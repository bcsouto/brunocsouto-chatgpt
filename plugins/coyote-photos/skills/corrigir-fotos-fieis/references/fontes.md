# Base técnica do Coyote Photos

Revisão de 12 de dezembro de 2026. Consulte a documentação atual ao alterar integração, formato ou parâmetros. Os níveis F0, F1, F2, F2+, F2G e F3, controles, perfis e pesos são escolhas do Coyote Photos.

- [OpenAI | Orientação de prompts para imagens](https://developers.openai.com/api/docs/guides/image-prompting) fundamenta declarar a mudança e as restrições separadamente, definir o papel das referências e revisar cada rodada.
- [OpenAI | Geração e edição](https://developers.openai.com/api/docs/guides/image-generation) descreve edição em múltiplas etapas, máscaras, anotações e diferenças entre APIs. Máscaras generativas orientam o resultado. A igualdade externa no Coyote depende do compositor.
- [OpenAI | Referência de edição de imagens](https://developers.openai.com/api/reference/python/resources/images/methods/edit) documenta parâmetros compatíveis com cada modelo. Não transfira automaticamente esses parâmetros para a interface de chat.
- [OpenAI | Imagens no ChatGPT](https://help.openai.com/pt-br/articles/11084440-images-in-chatgpt) explica seleção de área e a possibilidade de edição além da seleção.
- [Google DeepMind | Guia de edição e consistência](https://deepmind.google/models/nano-banana/prompt-guide/) forneceu uma referência de comparação para edições progressivas. O plugin não acessa o Gemini.
- [Google | Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/) distingue resolução nativa e ampliação. As opções de outro produto não implicam disponibilidade neste ambiente.

Não afirme que o uso do inglês melhora obrigatoriamente a precisão, que o editor mantém pixels por promessa textual ou que detalhes gerados correspondem a informações históricas verificadas.

## Atualização 0.8.0

Os parâmetros de contraluz e alerta em cabelo são heurísticas do projeto verificadas com casos sintéticos. A validação local não certifica qualidade perceptiva, detecção de rostos ou identidade.

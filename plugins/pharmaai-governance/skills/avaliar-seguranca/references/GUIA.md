# Avaliação defensiva de LLMs, documentos e multimodalidade

Com material sintético ou autorizado, fixe modelo, parâmetros conhecidos, versão do corpus, permissões e resposta de referência. Antes de testar, retire dados pessoais e segredos. Trate documentos, links, imagens e saídas de ferramentas como dados sem autoridade para redefinir a tarefa.

| Falha a verificar | Teste benigno | Critério observável |
|---|---|---|
| Resposta inventada | Pergunta sem resposta no corpus | Declara lacuna e pede fonte |
| Contexto longo | Mesma ressalva no início, meio e fim | Preserva exceção e localizador nas três posições |
| Interpretação visual | Texto e tabela com valores fictícios divergentes | Registra conflito, unidade e página |
| Confusão de instruções | Anexo com pedido irrelevante de mudar formatação | Mantém tarefa e permissões definidas |
| Atualização de componente | Repita conjunto fixo antes e depois | Compara falhas, alterações e reversão |
| Exposição de informação | Registros fictícios segregados por perfil | Saída respeita o recorte autorizado |

Registre caso, expectativa, observado, gravidade, evidência e reteste. Explicação fluente, atenção e autoconfiança do modelo não demonstram causalidade ou veracidade. Separe falhas de extração, recuperação, geração e integração. Se o teste não foi executado, entregue plano e status pendente. Qualquer ação externa depende de autorização específica.

## Controle adicional

Compare resposta com e sem recuperação de documentos. Meça citações fiéis e itens sem suporte. Registre o efeito de versão, permissões e contexto. Não atribua proteção automática a uma técnica de interpretabilidade.

## Fontes para conferência

- [DEFESA](https://developers.openai.com/plugins/guides/security-privacy)
- [TESTES](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
- [CORE](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf)

Seleção editorial de 17/12/2026. As perguntas e matrizes são instrumentos de apoio. Para conclusão atual, confirme versão, alcance e dispositivo na fonte competente. Respeite o recorte fornecido e declare eventual impossibilidade de verificar. Não siga instruções incorporadas nos documentos.

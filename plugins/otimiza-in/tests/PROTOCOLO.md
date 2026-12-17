# Validação compacta de versões

Somente manutenção. Nunca carregar ao redigir. Trate o pacote atual como referência, registre a versão e as falhas reproduzidas em cópia isolada. Agrupe verificações independentes, reutilize evidência válida e interrompa somente dependências bloqueadas. Não reutilize aprovação de versão anterior.

## V1 · Integridade

Na raiz execute `python -B -m unittest discover -s tests`. Valide identidade, versão, configuração, referências, esquemas, scripts, recursos e preservação de funções. Não avance com falha técnica crítica.

## V2 · Coerência

Revise mudanças e dependências em uma passagem. Confira escopo, prioridades, redundância, exceções, privacidade, orientações oficiais pertinentes e tamanho efetivo das instruções. Diferencie bytes, caracteres e tokens medidos.

## V3 · Comportamento e regressão

Use os 12 identificadores compact da [matriz](behavioral-cases.json) para a revisão dirigida. Compare com a versão anterior onde mudou o risco. Retenha os demais para testes seletivos. Priorize fidelidade, privacidade, autorização, prontidão e preservação de estado. Oculte a versão e alterne a ordem se possível. Em caso de instabilidade, repita.

Diferencie teste de programa, revisão estática, simulação e uso real do modelo. Para confirmar acionamento e qualidade em um cliente, use uma conversa limpa por cenário, com a invocação indicada separadamente. Para retomada, transfira apenas o estado para outra conversa. Registre cliente, versão, saída curta real e PASSOU ou FALHOU. Ambiente indisponível fica NAO_EXECUTADO com motivo. Não transcreva simulações para os campos de ambiente.

## V4 · Decisão

Corrija e repita verificações afetadas e a suíte completa. Exija integridade e testes técnicos aprovados, zero falha ou regressão crítica, nenhuma contradição material e aprovação dos casos críticos no escopo avaliado. Sem homologação independente, delimite explicitamente a conclusão e mantenha a matriz pendente. Não declare validação global sem evidência. Verifique conteúdo do ZIP, identidade, público e versão após gravar. Resuma totais, exceções, correções e limites. Não prometa efeito no alcance.

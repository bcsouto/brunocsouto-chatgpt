# Validação reproduzível

No diretório da habilidade, execute com o mesmo Python e Pillow que processarão as fotos. Os testes usam dados sintéticos temporários e não requerem fotos pessoais.

~~~sh
python scripts/test_detalhes.py
python -m unittest discover -s tests -p "test_*.py"
~~~

## Cobertura

- [Detalhes](../scripts/test_detalhes.py) verifica ruído de cor e luminosidade, halos, regiões, conflitos, imagens pequenas e emendas entre blocos.
- [Proteção](../tests/test_protecao.py) verifica contagem, duplicatas, F0 a F3, proteção sobre máscaras, colorização e recusa de base adulterada.
- [Processamento](../tests/test_processamento.py) verifica branco, realces, descontinuidades, contornos, correção local e conflitos.
- [Qualidade](../tests/test_qualidade.py) verifica ausência de ganho, perda de textura, pesos, veto e painel anônimo.
- [Exportação](../tests/test_exportacao.py) verifica integridade, sobrescrita, alpha, EXIF, monocromia, proporção e limites.

## Verificação integrada

Em sessão com edição e arquivos disponíveis, testar um grupo noturno com F0, F1 e F2 na fonte comum. Conferir cada retângulo após reabrir o PNG. Testar uma cena diurna equilibrada, um documento sem pessoas, um retrato de baixa resolução e uma foto monocromática. Ao testar edição generativa, usar uma solicitação autorizada com defeito isolado, comparar o exterior com a base e registrar separadamente o desempenho do editor e o do compositor. Casos sintéticos testam apenas a composição.

Para cada plataforma anotar versão, recursos, formato da entrada, opções, arquivos gerados, alertas, resultado visual e limitações. Validar também ativação em uma nova conversa, leitura do pacote, exportação, visualização e acesso aos arquivos. Registrar como pendente o que não tiver sido executado.

## Regressão 0.7.0

[Casos adicionais](../tests/test_07.py) exercitam combinações numéricas que antes desligavam o perfil, prioridade F0, controles locais, F2+, bloqueio de F2G sem autorização, limite da máscara, deriva estrutural, métricas, veto, ampliação e os 14 atalhos pelo interpretador. O candidato do teste F2G é sintético. A validação de uma ferramenta generativa concreta permanece separada.

Repita um caso de grupo com /maximo e F2+, registrando se o perfil de textura ficou ativo, a justificativa, o número de metas fracas e os controles efetivos. Rode /fiel separadamente e verifique os pixels protegidos na saída. Nunca publique imagem ou coordenadas pessoais nos testes.

## Regressão 0.8.0

Execute também [os casos de contraluz](../tests/test_08.py) com imagens sintéticas. Verifique F0, sobreposições, ausência de alvo, recusa de alteração externa, região de cabelo e luz seletiva. A aprovação técnica não substitui avaliação fotográfica humana.

## Regressão 0.8.2

Execute também `tests/test_arquivos.py` pela descoberta de testes. Confira os decodificadores permitidos, a recusa de formatos fora do escopo, a profundidade do PNG, a rejeição de atalhos e o limite de relatórios. Use imagens sintéticas. O teste estático dos imports diretos não é análise de componentes internos do Pillow.

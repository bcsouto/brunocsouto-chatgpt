# Critérios de aceitação

## Barreiras obrigatórias

1. Reabra o PNG e compare com a imagem em memória. Confira origem inalterada por SHA-256, proporção, dimensão, orientação aplicada uma vez, perfil válido e ausência de EXIF/GPS. Não reutilize um destino existente.
2. Verifique contagem, posição e abrangência das regiões. Em F0 confira protected_export_verified. Em F1 confira tone_only_pre_resize_verified. F2 restringe o filtro de textura, sem certificar identidade. Em F2+ confira limites dinâmicos e em F2G compare também com a base convencional. F3 requer inspeção de cada reconstrução. Compare sempre com a fonte e examine transições externas. Se falhar, não entregue a tentativa.
3. O aumento de pixels no preto ou branco absoluto por canal não pode exceder 0,5, 1 ou 2 pontos percentuais nos modos conservador, equilibrado ou intenso, respectivamente. A comparação da variante de IA é contra a base. Examine também recorte localizado de brilho, que pode não afetar o percentual global.
4. Rejeite mudanças não solicitadas de anatomia, quantidade de pessoas, expressão, mãos, acessórios, pose, objetos, letras, geometria e corte. Nenhum indicador de nitidez compensa essas mudanças.

## Interpretação de quality

[validacao.py](../scripts/validacao.py) mede a escala nativa anterior ao redimensionamento. A dispersão da luminância é um indício de contraste global. A diferença média para uma suavização leve mistura contornos e ruído. Resíduos em áreas planas também podem conter textura. Os limiares são heurísticas internas.

| Sinal | Revisão exigida |
| --- | --- |
| small_or_local_check_target | Compare o alvo. Se o ganho foi insuficiente, corrija somente a causa. |
| check_flattened_tones | Veja se os pretos ficaram cinzentos ou a cena perdeu profundidade. Reduza sombras ou ajuste contraste local. |
| check_noise_or_halos | Examine bordas, tecidos e cabelo. Diminua nitidez residual ou contraste. |
| check_lost_texture | Inspecione pele e tramas em escala nativa. Reduza suavização. |
| check_shadow_noise | Compare regiões escuras planas. Reavalie ganho e redução de ruído. |

A ausência de avisos não equivale a uma aprovação. O campo visual_approval fica falso por projeto. Registre a revisão visual na resposta ou em nota separada. Se a cópia não melhorar o alvo sem regressões, compare com a fonte e refaça o ajuste da causa. Não aumente a intensidade automaticamente só para obter uma diferença numérica. Se a fonte já estiver adequada ou o detalhe estiver perdido, diga isso.

## Revisão regional

[avaliacao_regional.py](../scripts/avaliacao_regional.py) examina exposição, detalhe, ruído, mudança de cor, clipping, estrutura e diferenças absolutas. weak_detail ou weak_lift indica ganho insuficiente para a hipótese local. check_structure, possible_halo, local_clipping, check_color, noise_increase e texture_loss exigem atenção mesmo se a média global melhorar. Reveja regiões críticas com a fonte ao lado. A ausência de alerta não prova que os rostos mantêm identidade. Use [seleção](selecao.md) para ordenar as opções e justificar qualquer veto.

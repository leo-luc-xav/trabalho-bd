# Levantamento do dataset — Parte 2

Arquivo analisado: `data/dataset.csv`, UTF-8 com BOM, uma linha por
ocorrência de faixa em playlist. Conferência realizada em 1 de novembro
de 2026.

| Item | Resultado |
|---|---:|
| Linhas de dados | 67.503 |
| Playlists distintas | 1.000 |
| Faixas distintas | 34.443 |
| Artistas distintos | 9.754 |
| Álbuns distintos | 19.261 |
| Campos vazios | 0 |
| Playlists colaborativas | 26 |
| Playlists não colaborativas | 974 |
| Pares playlist/faixa com repetições | 751 |
| Ocorrências além da primeira nesses pares | 782 |
| Faixas com duração zero | 2, em 3 ocorrências |
| Timestamps com horário diferente de meia-noite UTC | 0 |

O CSV tem 18 campos. Os identificadores são preservados como URIs
completas e diferenciam
maiúsculas de minúsculas. Nomes não são aparados ou alterados.
`playlist_collaborative` passa de `true`/`false` para `1`/`0`, e
`playlist_modificada_em` passa de timestamp Unix para a data em UTC.
Como todos os timestamps são múltiplos de 86.400, essa conversão não
descarta horário. O script rejeita timestamps que não satisfaçam essa
condição.

Artistas, álbuns, playlists e faixas são reunidos por identificador; cada
ocorrência válida permanece em Contains. A preparação rejeita conflitos
de atributos para o mesmo ID, campos obrigatórios vazios, números
inválidos e posições duplicadas numa playlist. Os quatro agregados
omitidos do modelo são recalculados pelo banco e foram comparados com
os valores originais nas 1.000 playlists.

SHA-256 do CSV:
`f41f7308630baea710bef39038190e672b1760f0995888762b9709895596de24`.

Registros: [00-modelos-dataset.txt](evidencias/00-modelos-dataset.txt),
[validacao-banco.txt](evidencias/validacao-banco.txt) e
[integridade-resumo.txt](evidencias/integridade-resumo.txt).

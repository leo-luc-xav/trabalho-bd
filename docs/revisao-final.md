# Conferência técnica — revisão de Contains

Resultados registrados em 1 de novembro de 2026. O modelo lógico
atualizado mantém os três campos de Contains na PK e usa `BOOLEAN`
em `Playlist.collaborative`.

| Item | Resultado |
|---|---|
| PNG lógico | Exportação do modelo revisado, com cópias idênticas na raiz e no relatório |
| BRModelo | 18 campos, cinco tabelas, quatro FKs, PK tripla e UNIQUE composto |
| Conversão lógico–físico | Nomes fk_* convertidos para os nomes dos scripts e BOOLEAN com CHECK no MySQL |
| SQL e modelo físico | Metadados idênticos: 18 colunas, sete componentes de PK, dois componentes de UNIQUE e quatro FKs |
| Testes | 26 de criação, 28 de preparação, 15 de carga e nove de validação: 78 aprovados |
| Validação SQL | 37 resultados OK |
| Comparação com CSV | Seis comparações sem divergências |
| Repetição de faixa | Aceita em outra posição da mesma playlist |
| Mesma posição | Outra faixa rejeitada pelo UNIQUE |
| Capturas | Dez consultas reais, com todas as colunas; cada captura tem legenda no relatório |
| Relatório | Texto reduzido às seções e informações solicitadas; sem inventário de arquivos ou caminhos internos |

Os [registros da execução de 1 de novembro](evidencias/) antecedem a
atualização dos arquivos lógicos. [As execuções de 29 de outubro](evidencias/historico/)
documentam a versão anterior da chave de Contains. A declaração de IA foi preservada.
Esta é uma conferência técnica; não representa revisão pelos cinco membros.

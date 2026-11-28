# Notas T01–T03 — versão revisada

O texto consolidado está em [latex/main.tex](latex/main.tex).
As relações, PKs, FKs e a conversão de nomes estão em
[modelo-logico.md](../modelos/modelo-logico.md).

A PK lógica de Contains reúne fk_Track_id, fk_Playlist_id e position.
O par (fk_Playlist_id, position) tem restrição UNIQUE. A mesma faixa pode
reaparecer em outra posição da playlist; duas faixas não podem ocupar
a mesma posição. O PNG atualizado mostra `Playlist.collaborative` como `BOOLEAN` e o
ícone de unicidade em Contains.

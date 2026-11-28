-- ------------------------------------------------------------
-- Banco de Dados I / Grupo 9 — Parte 2
-- Criação do banco a partir do modelo físico
-- (modelo-fisico.txt).
--
-- SGBD: MySQL 8.0
-- Reexecutável: apaga e recria o banco a cada execução.
--
-- Uso: mysql -u <usuario> -p < scripts/01_criar_banco.sql
-- ------------------------------------------------------------

DROP DATABASE IF EXISTS spotify_mpd;

CREATE DATABASE spotify_mpd
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE spotify_mpd;

-- Os identificadores do Spotify são URIs base62 e diferenciam maiúsculas
-- de minúsculas. Com a collation padrão (ai_ci), dois IDs que diferem só
-- na caixa colidiriam na chave primária; por isso as colunas de ID usam
-- ascii_bin.

CREATE TABLE Artist (
    id   VARCHAR(64)  CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    name VARCHAR(255) NOT NULL,
    CONSTRAINT PK_Artist PRIMARY KEY (id)
) ENGINE = InnoDB;

CREATE TABLE Album (
    id   VARCHAR(64)  CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    name VARCHAR(255) NOT NULL,
    CONSTRAINT PK_Album PRIMARY KEY (id)
) ENGINE = InnoDB;

CREATE TABLE Playlist (
    id            INT UNSIGNED NOT NULL,
    name          VARCHAR(255) NOT NULL,
    num_followers INT UNSIGNED NOT NULL,
    -- BOOLEAN é TINYINT(1) no MySQL e aceitaria 2..127; o CHECK limita a 0/1.
    collaborative BOOLEAN      NOT NULL,
    num_edits     INT UNSIGNED NOT NULL,
    -- A fonte traz um timestamp Unix sempre à meia-noite UTC; guardado como
    -- a data correspondente em UTC.
    modified_at   DATE         NOT NULL,
    CONSTRAINT PK_Playlist PRIMARY KEY (id),
    CONSTRAINT CK_Playlist_collaborative CHECK (collaborative IN (0, 1))
) ENGINE = InnoDB;

CREATE TABLE Track (
    id        VARCHAR(64)  CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    name      VARCHAR(255) NOT NULL,
    -- O recorte tem faixas com duração 0; > 0 rejeitaria ocorrências válidas.
    duration  INT UNSIGNED NOT NULL,
    artist_id VARCHAR(64)  CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    album_id  VARCHAR(64)  CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    CONSTRAINT PK_Track PRIMARY KEY (id),
    CONSTRAINT FK_Track_Artist FOREIGN KEY (artist_id)
        REFERENCES Artist (id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT FK_Track_Album FOREIGN KEY (album_id)
        REFERENCES Album (id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE = InnoDB;

-- A PK segue os três identificadores do modelo lógico. O UNIQUE do par
-- (playlist_id, position) impede duas faixas na mesma posição e permite
-- repetir uma faixa em posições diferentes da mesma playlist.
CREATE TABLE Contains (
    playlist_id INT UNSIGNED NOT NULL,
    position    INT UNSIGNED NOT NULL,
    track_id    VARCHAR(64)  CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    CONSTRAINT PK_Contains PRIMARY KEY (track_id, playlist_id, position),
    CONSTRAINT UQ_Contains_Playlist_Position UNIQUE (playlist_id, position),
    CONSTRAINT FK_Contains_Playlist FOREIGN KEY (playlist_id)
        REFERENCES Playlist (id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT FK_Contains_Track FOREIGN KEY (track_id)
        REFERENCES Track (id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE = InnoDB;

-- Mahalliy katalog (SQLite). Dastur o'zi yaratadi: %LOCALAPPDATA%\VideoYuklagich\katalog.db

CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL                       -- JSON
);

CREATE TABLE IF NOT EXISTS channels (
    id          INTEGER PRIMARY KEY,          -- Telegram kanal raqami
    title       TEXT NOT NULL,
    access_hash INTEGER NOT NULL,
    username    TEXT,                         -- NULL bo'lsa yopiq kanal
    protected   INTEGER NOT NULL DEFAULT 0,   -- egasi saqlashni taqiqlagan
    is_group    INTEGER NOT NULL DEFAULT 0,
    position    INTEGER NOT NULL DEFAULT 0,   -- Telegram'dagi tartib
    member      INTEGER NOT NULL DEFAULT 1,   -- 0: endi a'zo emas
    last_id     INTEGER NOT NULL DEFAULT 0,   -- shu postgacha o'qilgan
    synced_at   REAL                          -- oxirgi to'liq o'qilgan vaqt
);

CREATE TABLE IF NOT EXISTS videos (
    channel_id INTEGER NOT NULL REFERENCES channels(id) ON DELETE CASCADE,
    message_id INTEGER NOT NULL,              -- kanaldagi post raqami
    title      TEXT NOT NULL,
    caption    TEXT NOT NULL DEFAULT '',
    file_name  TEXT,
    search     TEXT NOT NULL,                 -- soddalashtirilgan matn (matn.kalit)
    ext        TEXT NOT NULL,
    mime       TEXT NOT NULL,
    duration   INTEGER NOT NULL DEFAULT 0,    -- soniya
    size       INTEGER NOT NULL DEFAULT 0,    -- bayt
    width      INTEGER NOT NULL DEFAULT 0,
    height     INTEGER NOT NULL DEFAULT 0,
    posted_at  INTEGER NOT NULL,              -- Unix vaqti
    protected  INTEGER NOT NULL DEFAULT 0,    -- shu postning o'zi himoyalangan
    doc_id     INTEGER NOT NULL,              -- fayl raqami (video almashtirilsa o'zgaradi)
    preview    BLOB,                          -- juda kichik xira rasm
    deleted    INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (channel_id, message_id)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS videos_time ON videos (posted_at);

CREATE TABLE IF NOT EXISTS downloads (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,  -- navbat tartibi
    channel_id  INTEGER NOT NULL,
    message_id  INTEGER NOT NULL,
    state       TEXT NOT NULL DEFAULT 'navbat'
                CHECK (state IN ('navbat', 'yuklanmoqda', 'toxtatildi', 'tayyor', 'xato')),
    done        INTEGER NOT NULL DEFAULT 0,         -- yuklangan baytlar
    path        TEXT,                               -- tayyor fayl
    error       TEXT,
    finished_at REAL,
    UNIQUE (channel_id, message_id),
    FOREIGN KEY (channel_id, message_id) REFERENCES videos (channel_id, message_id) ON DELETE CASCADE
);

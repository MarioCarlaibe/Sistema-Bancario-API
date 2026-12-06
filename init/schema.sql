CREATE TABLE IF NOT EXISTS pessoa_fisica (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    renda_mensal REAL,
    idade INTEGER,
    nome_completo TEXT,
    celular TEXT,
    email TEXT,
    categoria TEXT,
    saldo REAL
);

CREATE TABLE IF NOT EXISTS pessoa_juridica (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    faturamento_mensal REAL NOT NULL,
    razao_social TEXT NOT NULL,
    cnpj TEXT NOT NULL,
    celular TEXT NOT NULL,
    email TEXT NOT NULL,
    categoria TEXT NOT NULL,
    saldo REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS saques (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa_fisica_id INTEGER REFERENCES pessoa_fisica(id),
    pessoa_juridica_id INTEGER REFERENCES pessoa_juridica(id),
    valor INTEGER NOT NULL CHECK (valor > 0),
    data_hora DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK ((pessoa_fisica_id IS NULL) <> (pessoa_juridica_id IS NULL))
);

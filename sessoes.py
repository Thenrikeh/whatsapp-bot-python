"""Guarda o estado da conversa de cada número em SQLite (sobrevive a reinícios)."""
import json
import sqlite3
import threading

import config


class Sessoes:
    def __init__(self, caminho: str = None):
        self.caminho = caminho or config.DB_PATH
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.caminho, check_same_thread=False)
        self._conn.execute(
            """CREATE TABLE IF NOT EXISTS sessoes (
                   telefone TEXT PRIMARY KEY,
                   estado   TEXT NOT NULL,
                   dados    TEXT NOT NULL DEFAULT '{}'
               )"""
        )
        self._conn.execute(
            """CREATE TABLE IF NOT EXISTS mensagens_processadas (
                   message_id TEXT PRIMARY KEY
               )"""
        )
        self._conn.commit()

    def obter(self, telefone: str) -> tuple[str, dict]:
        with self._lock:
            row = self._conn.execute(
                "SELECT estado, dados FROM sessoes WHERE telefone = ?", (telefone,)
            ).fetchone()
        if not row:
            return "NOVO", {}
        return row[0], json.loads(row[1])

    def salvar(self, telefone: str, estado: str, dados: dict) -> None:
        with self._lock:
            self._conn.execute(
                """INSERT INTO sessoes (telefone, estado, dados) VALUES (?, ?, ?)
                   ON CONFLICT(telefone) DO UPDATE SET estado = excluded.estado,
                                                       dados  = excluded.dados""",
                (telefone, estado, json.dumps(dados, ensure_ascii=False)),
            )
            self._conn.commit()

    def ja_processada(self, message_id: str) -> bool:
        """A Meta às vezes reenvia o mesmo webhook; isso evita responder duas vezes."""
        with self._lock:
            try:
                self._conn.execute(
                    "INSERT INTO mensagens_processadas (message_id) VALUES (?)", (message_id,)
                )
                self._conn.commit()
                return False
            except sqlite3.IntegrityError:
                return True

"""Limite de tentativas por IP (janela deslizante, em memória).

Atalho consciente: o estado vive no processo. Serve enquanto o painel roda em 1 instância
(Render, plano atual) e zera a cada deploy/reinício. Com 2+ instâncias, trocar por contador no Postgres.
Só biblioteca padrão; a API converte `LimiteExcedido` em HTTP 429.
"""
from __future__ import annotations

import threading
import time
from collections import deque


class LimiteExcedido(Exception):
    def __init__(self, espera: int):
        super().__init__(f"limite excedido; tente em {espera}s")
        self.espera = espera


# regra -> (máximo de pedidos, janela em segundos), contado por IP
REGRAS: dict[str, tuple[int, int]] = {
    "login": (10, 300),             # senha: além do bloqueio por conta (4 erros)
    "email": (20, 300),             # "esse e-mail tem conta?": freia quem tenta listar e-mails
    "codigo_login": (10, 300),      # 2ª etapa do login
    "pedir_codigo": (5, 900),       # cadastro, esqueci a senha e troca de e-mail: cada um manda e-mail
    "confirmar_codigo": (10, 900),  # confirmar cadastro / redefinir senha
}


class Limitador:
    def __init__(self, relogio=time.monotonic, teto_chaves: int = 20000):
        self._relogio, self._teto = relogio, teto_chaves
        self._pedidos: dict[str, deque] = {}
        self._trava = threading.Lock()

    def checar(self, chave: str, maximo: int, janela: int) -> None:
        agora = self._relogio()
        with self._trava:
            fila = self._pedidos.setdefault(chave, deque())
            while fila and fila[0] <= agora - janela:
                fila.popleft()
            if len(fila) >= maximo:
                raise LimiteExcedido(max(1, int(fila[0] + janela - agora) + 1))
            fila.append(agora)
            if len(self._pedidos) > self._teto:  # varredura rara: some quem já esfriou
                for k in [k for k, f in self._pedidos.items() if not f or f[-1] <= agora - 900]:
                    del self._pedidos[k]

    def regra(self, nome: str, ip: str) -> None:
        maximo, janela = REGRAS[nome]
        self.checar(f"{nome}:{ip}", maximo, janela)


LIMITADOR = Limitador()

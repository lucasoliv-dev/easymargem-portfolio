"""Regra de senha do SaaS: 8+ caracteres, 1 letra maiúscula, 1 número e 1 caractere especial.

Só biblioteca padrão: a mesma regra é usada pelo cadastro, pela redefinição e pelo script de bootstrap.
A tela (login.html) repete a regra no `pattern` do campo, mas quem decide é este módulo.
"""
from __future__ import annotations

MINIMO = 8
MENSAGEM = ("A senha precisa ter ao menos 8 caracteres, 1 letra maiúscula, "
            "1 número e 1 caractere especial (ex.: ! @ # $ % & *).")


def problemas_senha(senha: str) -> list[str]:
    """Lista o que falta na senha (vazia = senha aceita)."""
    faltas = []
    if len(senha) < MINIMO:
        faltas.append("mínimo de 8 caracteres")
    if not any(c.isupper() for c in senha):
        faltas.append("1 letra maiúscula")
    if not any("0" <= c <= "9" for c in senha):
        faltas.append("1 número")
    if not any(not c.isalnum() and not c.isspace() for c in senha):
        faltas.append("1 caractere especial")
    return faltas


def validar_senha(senha: str) -> None:
    if problemas_senha(senha):
        raise ValueError(MENSAGEM)

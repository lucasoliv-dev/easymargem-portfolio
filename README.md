# EasyMargem

SaaS multi-conta para vendedores do Mercado Livre: confere a margem de cada anúncio e,
quando o vendedor autoriza, ativa automaticamente a melhor promoção que não dá prejuízo.

> **Sobre este repositório.** O EasyMargem é um produto em operação, e o código completo é
> privado. Aqui estão a descrição do projeto, as decisões de arquitetura e de segurança, e
> alguns módulos independentes (com testes) que mostram a forma como eu escrevo código.

## O problema

Quem vende no Mercado Livre precisa escolher, anúncio por anúncio, qual campanha aceitar
sem cair abaixo da margem. Com centenas ou milhares de anúncios, isso é inviável de fazer
na mão, e uma promoção errada vira prejuízo.

## O que o sistema faz

- **Calcula a margem real** de cada anúncio, com custo do vendedor, comissão e frete
  cotados na API do Mercado Livre, no preço que está sendo avaliado.
- **Decide a campanha** de maior margem entre as que cabem na faixa de preço (mínimo e
  máximo) do anúncio. Nunca dá prejuízo e nunca sobe o preço cheio sozinho.
- **Três modos por conta:** *Monitor* (só mostra), *Simular* (registra o que enviaria) e
  *Aplicar* (envia ao Mercado Livre). Cliente novo começa nos dois primeiros.
- **Envio seguro:** reconfere na hora, é idempotente por dia, tenta de novo o que falhou e
  relê o Mercado Livre para confirmar. Tudo fica no histórico.
- **Painel web** com relatório, raio-x de cada anúncio, regras por conta, agenda de
  conferência e importação de custos por planilha.

## Arquitetura

```
 Painel web ──► API (FastAPI) ──► PostgreSQL (multi-tenant)
                    │
                    ├─► Motor de decisão (margem, faixa, campanha)
                    ├─► Cliente da API do Mercado Livre (OAuth, tokens cifrados)
                    └─► Agendador (GitHub Actions) ──► conferência por conta
```

**Stack:** Python, FastAPI, PostgreSQL, Docker, GitHub Actions, HTML/CSS/JavaScript.

## Decisões de segurança

- Senhas com Argon2 e política mínima validada no servidor.
- Tokens do Mercado Livre cifrados no banco (Fernet); segredos só em variáveis de ambiente.
- Limite de tentativas por IP e bloqueio por conta no login, com segundo passo em
  dispositivo não reconhecido.
- Isolamento por tenant em todas as rotas de dados.
- Modo suporte com senha, motivo registrado, aviso por e-mail ao cliente e sessão curta.
- Esquema da API desligado em produção.
- Em todo PR: testes, auditoria de bibliotecas e busca de segredos no código.

## Qualidade

- Mais de 300 testes automatizados (Python e JavaScript) rodando a cada PR.
- Toda mudança vai por Pull Request; cada merge na `master` faz deploy automático.
- Testes usam dados sintéticos e clientes simulados, sem loja, rede nem credenciais.

## Amostras de código

Módulos autocontidos, só com a biblioteca padrão do Python:

| Arquivo | O que mostra |
| --- | --- |
| [`src/easymargem/politica_senha.py`](src/easymargem/politica_senha.py) | Política de senha reutilizada por cadastro, redefinição e bootstrap |
| [`src/easymargem/limite.py`](src/easymargem/limite.py) | Limitador de tentativas por IP com janela deslizante, thread-safe |
| [`tests/test_amostras.py`](tests/test_amostras.py) | Testes dos dois módulos, com relógio injetado |

Para rodar os testes:

```sh
python3 -m unittest discover -s tests -v
```

## Sobre mim

Fisioterapeuta de formação, em transição para tecnologia, cursando Análise e
Desenvolvimento de Sistemas. Construí o EasyMargem a partir da minha própria operação como
vendedor no Mercado Livre.

---

Código de exemplo apresentado para fins de portfólio. Todos os direitos reservados.

import sys, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from easymargem.politica_senha import problemas_senha, validar_senha
from easymargem.limite import Limitador, LimiteExcedido


class TestSenha(unittest.TestCase):
    def test_aceita_senha_forte(self):
        self.assertEqual(problemas_senha("Abcdef1!"), [])
        validar_senha("Abcdef1!")

    def test_aponta_o_que_falta(self):
        self.assertEqual(
            problemas_senha("abc"),
            ["mínimo de 8 caracteres", "1 letra maiúscula", "1 número", "1 caractere especial"],
        )

    def test_espaco_nao_conta_como_especial(self):
        self.assertIn("1 caractere especial", problemas_senha("Abcdef1 "))

    def test_validar_levanta_erro(self):
        with self.assertRaises(ValueError):
            validar_senha("fraca")


class TestLimite(unittest.TestCase):
    def test_bloqueia_apos_o_maximo_e_libera_na_janela(self):
        t = [0.0]
        lim = Limitador(relogio=lambda: t[0])
        for _ in range(3):
            lim.checar("ip:1", maximo=3, janela=60)
        with self.assertRaises(LimiteExcedido) as ctx:
            lim.checar("ip:1", maximo=3, janela=60)
        self.assertGreaterEqual(ctx.exception.espera, 1)
        t[0] = 61.0
        lim.checar("ip:1", maximo=3, janela=60)  # janela passou: libera

    def test_chaves_sao_independentes(self):
        lim = Limitador(relogio=lambda: 0.0)
        lim.checar("ip:1", maximo=1, janela=60)
        lim.checar("ip:2", maximo=1, janela=60)


if __name__ == "__main__":
    unittest.main()

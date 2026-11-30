import unittest
import sys
import os

# Garantir importação do módulo keybinds_parser
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import keybinds_parser

class TestSymbolBinds(unittest.TestCase):
    def test_split_combo(self):
        self.assertEqual(keybinds_parser.split_combo("Super + +"), ["Super", "+"])
        self.assertEqual(keybinds_parser.split_combo("Super + Shift + +"), ["Super", "Shift", "+"])
        self.assertEqual(keybinds_parser.split_combo("Super + -"), ["Super", "-"])
        self.assertEqual(keybinds_parser.split_combo("Super + Plus"), ["Super", "Plus"])
        self.assertEqual(keybinds_parser.split_combo("+"), ["+"])
        self.assertEqual(keybinds_parser.split_combo("Super++"), ["Super", "+"])
        self.assertEqual(keybinds_parser.split_combo("Ctrl + Alt + Delete"), ["Ctrl", "Alt", "Delete"])

    def test_readable_key_to_lua_symbols(self):
        # O '+' nunca mais deve gerar 'mainMod .. " +  + "' que quebrava o Hyprland
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + +"), 'mainMod .. " + plus"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + Plus"), 'mainMod .. " + plus"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + -"), 'mainMod .. " + minus"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + Minus"), 'mainMod .. " + minus"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + ="), 'mainMod .. " + equal"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + /"), 'mainMod .. " + slash"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + *"), 'mainMod .. " + asterisk"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + ."), 'mainMod .. " + period"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + ,"), 'mainMod .. " + comma"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + ["), 'mainMod .. " + bracketleft"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + ]"), 'mainMod .. " + bracketright"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + \\"), 'mainMod .. " + backslash"')
        self.assertEqual(keybinds_parser.readable_key_to_lua("Super + `"), 'mainMod .. " + grave"')

    def test_normalize_combo_equivalence(self):
        # Ambos 'Super + +' e 'Super + Plus' devem produzir a mesma assinatura canônica
        self.assertEqual(
            keybinds_parser.normalize_combo("Super + +"),
            keybinds_parser.normalize_combo("Super + Plus")
        )
        self.assertEqual(keybinds_parser.normalize_combo("Super + +"), "super+plus")
        self.assertEqual(keybinds_parser.normalize_combo("Super + -"), "super+minus")
        self.assertEqual(keybinds_parser.normalize_combo("Super + Minus"), "super+minus")
        self.assertEqual(keybinds_parser.normalize_combo("Super + /"), "super+slash")
        self.assertEqual(keybinds_parser.normalize_combo("Super + ="), "super+equal")
        self.assertEqual(keybinds_parser.normalize_combo("Super + ."), "super+period")

    def test_clean_key_name_symbols(self):
        # Conversão de chaves XKB para visualização legível amigável ao usuário
        self.assertEqual(keybinds_parser.clean_key_name('mainMod .. " + Plus"'), "Super + +")
        self.assertEqual(keybinds_parser.clean_key_name('mainMod .. " + Minus"'), "Super + -")
        self.assertEqual(keybinds_parser.clean_key_name('mainMod .. " + plus"'), "Super + +")
        self.assertEqual(keybinds_parser.clean_key_name('mainMod .. " + minus"'), "Super + -")
        self.assertEqual(keybinds_parser.clean_key_name('mainMod .. " + slash"'), "Super + /")
        self.assertEqual(keybinds_parser.clean_key_name('mainMod .. " + period"'), "Super + .")

    def test_find_shortcut_conflict_with_plus(self):
        # Simula a lista de binds com o atalho nativo de zoom do binds.lua
        mock_binds = [
            {"key": "Super + +", "desc": "Aumentar Zoom", "category": "ZOOM", "source_type": "hyprland"},
            {"key": "Super + -", "desc": "Diminuir Zoom", "category": "ZOOM", "source_type": "hyprland"},
        ]
        # Tentativa de criar bind com 'Super + +' deve detectar conflito
        conflicts_plus = keybinds_parser.find_shortcut_conflict("Super + +", binds_cache=mock_binds)
        self.assertEqual(len(conflicts_plus), 1)
        self.assertEqual(conflicts_plus[0]["desc"], "Aumentar Zoom")

        # Tentativa com 'Super + Plus' também deve detectar o mesmo conflito
        conflicts_plus_word = keybinds_parser.find_shortcut_conflict("Super + Plus", binds_cache=mock_binds)
        self.assertEqual(len(conflicts_plus_word), 1)
        self.assertEqual(conflicts_plus_word[0]["desc"], "Aumentar Zoom")

        # Combinação não conflitante
        conflicts_free = keybinds_parser.find_shortcut_conflict("Super + Alt + 9", binds_cache=mock_binds)
        self.assertEqual(len(conflicts_free), 0)

if __name__ == "__main__":
    unittest.main()

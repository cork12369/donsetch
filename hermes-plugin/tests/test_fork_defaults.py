import importlib.util
import sys
import unittest
from pathlib import Path

import yaml

PLUGIN_DIR = Path(__file__).resolve().parents[1]


def _load_plugin_module(name: str):
    pkg_name = "donsetch_hermes_plugin_testpkg"
    if pkg_name not in sys.modules:
        pkg_spec = importlib.util.spec_from_file_location(
            pkg_name,
            PLUGIN_DIR / "__init__.py",
            submodule_search_locations=[str(PLUGIN_DIR)],
        )
        pkg_mod = importlib.util.module_from_spec(pkg_spec)
        sys.modules[pkg_name] = pkg_mod
        assert pkg_spec.loader is not None
        pkg_spec.loader.exec_module(pkg_mod)
    if name == "__init__":
        return sys.modules[pkg_name]
    full = f"{pkg_name}.{name}"
    if full not in sys.modules:
        spec = importlib.util.spec_from_file_location(full, PLUGIN_DIR / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[full] = mod
        assert spec.loader is not None
        spec.loader.exec_module(mod)
    return sys.modules[full]


class TestForkDefaults(unittest.TestCase):
    def test_plugin_yaml_hardened_defaults(self):
        manifest = yaml.safe_load((PLUGIN_DIR / "plugin.yaml").read_text(encoding="utf-8"))
        cfg = manifest["config_schema"]
        self.assertIs(cfg["auto_install"]["default"], False)
        self.assertIs(cfg["sync_with_plugin"]["default"], False)
        self.assertIs(cfg["auto_update"]["default"], False)
        self.assertIs(cfg["replace_builtin_web"]["default"], False)
        self.assertIs(cfg["seed_starter_skill"]["default"], False)

    def test_binary_repo_points_to_fork(self):
        binary_mod = _load_plugin_module("binary")
        self.assertEqual(binary_mod.REPO, "cork12369/donsetch")

    def test_client_defaults_disable_auto_downloads(self):
        client_mod = _load_plugin_module("client")
        client = client_mod.DonSeTchClient(
            PLUGIN_DIR,
            get_config=lambda _k, d=None: d,
        )
        self.assertFalse(client.auto_install_enabled())
        self.assertFalse(client.sync_with_plugin_enabled())
        self.assertFalse(client.auto_update_enabled())


if __name__ == "__main__":
    unittest.main()

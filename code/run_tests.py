"""Minimal test runner (no pytest dependency): imports each test module
and calls every test_* function, reporting failures."""
import importlib.util, pathlib, sys, traceback
sys.path.insert(0, str(pathlib.Path(__file__).parent))
passed = failed = 0
for path in sorted(pathlib.Path(__file__).parent.glob("tests/test_*.py")):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    for name in dir(mod):
        if name.startswith("test_"):
            try:
                getattr(mod, name)(); passed += 1; print(f"PASS {path.name}::{name}")
            except Exception:
                failed += 1; print(f"FAIL {path.name}::{name}"); traceback.print_exc()
print(f"{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)

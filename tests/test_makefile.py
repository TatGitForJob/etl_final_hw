from pathlib import Path


def test_dashboard_target_uses_python_module_launcher():
    makefile = Path("Makefile").read_text(encoding="utf-8")

    assert "$(PYTHON) -m streamlit run dashboard/app.py -- --data-dir $(DATA_DIR)" in makefile

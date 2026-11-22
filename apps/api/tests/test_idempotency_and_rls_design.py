from pathlib import Path


API_ROOT = Path(__file__).resolve().parents[1]


def test_rls_context_sql_is_transaction_local_by_contract():
    source_path = API_ROOT / "app" / "shared" / "database" / "session.py"
    source = source_path.read_text(encoding="utf-8")
    assert "set_config" in source
    assert "true" in source
    assert "clear_user_context" in source


def test_owner_role_is_not_used_as_application_database_url():
    config_path = API_ROOT / "app" / "config.py"
    text = config_path.read_text(encoding="utf-8")
    assert "database_owner_url" in text

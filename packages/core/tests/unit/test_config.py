from farol.config import Settings


def test_database_url_built_from_parts_encodes_password():
    s = Settings(db_host="h.pooler.supabase.com", db_user="postgres.ref", db_password="p@ss/word")
    assert (
        s.database_url
        == "postgresql://postgres.ref:p%40ss%2Fword@h.pooler.supabase.com:6543/postgres"
    )


def test_database_url_kept_without_parts():
    assert Settings(database_url="postgresql://a:b@c:1/d").database_url == "postgresql://a:b@c:1/d"

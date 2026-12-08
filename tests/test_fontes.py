from farol.fontes.greenhouse import parse_greenhouse
from farol.fontes.remotive import parse_remotive


def test_parse_remotive():
    payload = {
        "jobs": [
            {
                "id": 123,
                "title": "AI Engineer",
                "company_name": "Acme",
                "candidate_required_location": "Worldwide",
                "url": "https://remotive.com/jobs/123",
                "description": "<p>LLMs</p>",
                "publication_date": "2026-12-01T10:00:00",
            }
        ]
    }
    [vaga] = parse_remotive(payload)
    assert vaga.fonte == "remotive"
    assert vaga.id_externo == "123"
    assert vaga.empresa == "Acme"


def test_parse_greenhouse_prefixa_board_no_id():
    payload = {
        "jobs": [
            {
                "id": 9,
                "title": "ML Engineer",
                "location": {"name": "Remote"},
                "absolute_url": "https://boards.greenhouse.io/acme/jobs/9",
                "content": "texto",
                "updated_at": "2026-12-01T10:00:00-05:00",
            }
        ]
    }
    [vaga] = parse_greenhouse("acme", payload)
    assert vaga.id_externo == "acme:9"
    assert vaga.local == "Remote"

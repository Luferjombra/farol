from farol.ingestion.text import html_to_text


def test_html_to_text_keeps_structure():
    assert html_to_text("<h2>Role</h2><p>Build&nbsp;agents</p><ul><li>A</li><li>B</li></ul>") == (
        "Role\nBuild agents\n- A\n- B"
    )


def test_html_to_text_plain_text_passthrough():
    assert html_to_text("just text") == "just text"

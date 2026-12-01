import pytest

from application_agent.job_analysis import PageTextParser, read_job_description_from_url


# Tests for PageTextParser
def test_page_text_parser_skips_scripts_and_styles():
    parser = PageTextParser()
    parser.feed("<h1>Job</h1><script>hidden</script><style>hidden</style><p>Python</p>")
    assert parser.parts == ["Job", "Python"]


# Tests for read_job_description_from_url
def test_read_job_description_from_url_rejects_non_http():
    with pytest.raises(ValueError):
        read_job_description_from_url("file:///local.txt")

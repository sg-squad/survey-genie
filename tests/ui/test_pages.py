import re

from playwright.sync_api import expect

HTTP_OK = 200
HTTP_NOT_FOUND = 404


def test_index_page_renders(page):
    response = page.goto("/")
    heading = page.get_by_role("heading", name="TLFS Survey Assist")
    start_button = page.get_by_role("button", name=re.compile(r"Start survey"))

    assert response is not None
    assert response.status == HTTP_OK
    expect(page).to_have_title(
        re.compile(r"TLFS AI Prototype - Office for National Statistics")
    )
    expect(heading).to_be_visible()
    expect(start_button).to_be_visible()


def test_unknown_route_renders_custom_404(page):
    response = page.goto("/does-not-exist")
    expected_title = re.compile(
        r"Page Not Found - TLFS Survey Assist Prototype"
        r" - Office for National Statistics"
    )

    assert response is not None
    assert response.status == HTTP_NOT_FOUND
    expect(page).to_have_title(expected_title)
    expect(page.get_by_role("heading", name="Page Not Found")).to_be_visible()
    expect(
        page.get_by_text("The page you are looking for cannot be found.")
    ).to_be_visible()

"""The running portal serves the Web client through the reverse proxy."""

from playwright.sync_api import Page, expect


def test_home_opens(page: Page, base_url: str) -> None:
    page.goto(f"{base_url}/")

    expect(page).to_have_title("re-set portal")
    expect(page.get_by_role("heading", name="re-set portal")).to_be_visible()

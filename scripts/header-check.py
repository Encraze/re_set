"""Compare the portal's header in a live browser with the prototype it has to look like.

Run it against a Web client that is already served, for example by `npm --prefix web run dev`:

    uv run python scripts/header-check.py http://localhost:5173/

The reference is the prototype page in the AI context repo beside this one. The script measures the
same elements on both pages at two widths: computed styles, positions and sizes, the focus ring a
keyboard user sees, sideways scrolling, and the pixels of the header. It prints every difference
and exits 1 when there is one.
"""

import base64
import sys
from pathlib import Path
from typing import Any

from playwright.sync_api import Browser, Page, sync_playwright

PROTOTYPE = (
    Path(__file__).resolve().parents[2]
    / "re_set_kb/ui/0001-members-sign-up-sign-in-and-set-the-name-other-members-see/account.html"
)
VIEWPORTS = {"desktop": (1280, 800), "phone": (390, 844)}
SHOTS = Path(__file__).resolve().parents[1] / "test-results" / "header"

# The portal's name differs from the prototype's, and the member's name and Sign out belong to a
# later task, so the reference is measured with the portal's name and without them.
PREPARE_REFERENCE = """() => {
  document.querySelectorAll('.me, .proto').forEach((el) => el.remove());
  document.querySelector('.wordmark').textContent = 're-set portal';
}"""

MEASURE = """() => {
  const styles = {
    body: ['backgroundColor', 'color', 'fontFamily', 'fontSize', 'lineHeight', 'marginTop',
           'marginLeft'],
    header: ['backgroundColor', 'borderBottomWidth', 'borderBottomStyle', 'borderBottomColor'],
    'header > div': ['maxWidth', 'paddingTop', 'paddingLeft'],
    'header .wordmark': ['fontFamily', 'fontSize', 'fontWeight', 'lineHeight', 'letterSpacing',
      'color', 'textDecorationLine', 'borderTopWidth', 'borderTopColor', 'paddingTop'],
    main: ['maxWidth', 'paddingTop', 'paddingLeft'],
  };
  const found = {};
  for (const [selector, names] of Object.entries(styles)) {
    const element = document.querySelector(selector);
    if (!element) { found[selector] = 'missing'; continue; }
    const computed = getComputedStyle(element);
    for (const name of names) found[`${selector} ${name}`] = computed[name];
    if (selector === 'body') continue;
    const box = element.getBoundingClientRect();
    const sides = selector === 'main' ? ['x', 'y', 'width'] : ['x', 'y', 'width', 'height'];
    for (const side of sides) found[`${selector} ${side}`] = Math.round(box[side] * 100) / 100;
  }
  found['sideways scroll'] =
    document.documentElement.scrollWidth - document.documentElement.clientWidth;
  return found;
}"""

FOCUS_RING = """() => {
  const style = getComputedStyle(document.activeElement);
  return [document.activeElement.matches('.wordmark'), style.outlineWidth, style.outlineStyle,
    style.outlineColor, style.outlineOffset].join(' ');
}"""

COUNT_DIFFERENT_PIXELS = """async ([first, second]) => {
  const read = async (data) => {
    const image = new Image();
    image.src = 'data:image/png;base64,' + data;
    await image.decode();
    const canvas = new OffscreenCanvas(image.width, image.height);
    const context = canvas.getContext('2d');
    context.drawImage(image, 0, 0);
    return context.getImageData(0, 0, image.width, image.height).data;
  };
  const [a, b] = [await read(first), await read(second)];
  let different = 0;
  for (let i = 0; i < a.length; i += 4) {
    if (a[i] !== b[i] || a[i + 1] !== b[i + 1] || a[i + 2] !== b[i + 2]) different += 1;
  }
  return different;
}"""


def _measure(page: Page) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate(MEASURE)
    return found


def _compare(browser: Browser, url: str, name: str, size: tuple[int, int]) -> list[str]:
    context = browser.new_context(viewport={"width": size[0], "height": size[1]})
    reference, portal = context.new_page(), context.new_page()
    reference.goto(PROTOTYPE.as_uri())
    reference.evaluate(PREPARE_REFERENCE)
    portal.goto(url)
    portal.wait_for_selector("header")

    expected, actual = _measure(reference), _measure(portal)
    height = expected["header height"]
    clip = {"x": 0, "y": 0, "width": size[0], "height": height}
    shots = []
    for label, page in (("reference", reference), ("portal", portal)):
        shot = page.screenshot(clip=clip, path=SHOTS / f"{name}-{label}.png")  # type: ignore[arg-type]
        shots.append(base64.b64encode(shot).decode())
        page.bring_to_front()
        page.keyboard.press("Tab")
    expected["focus ring"] = reference.evaluate(FOCUS_RING)
    actual["focus ring"] = portal.evaluate(FOCUS_RING)
    expected["different pixels"] = 0
    actual["different pixels"] = reference.evaluate(COUNT_DIFFERENT_PIXELS, shots)
    context.close()

    different = [key for key in expected if actual.get(key, "missing") != expected[key]]
    print(f"{name} {size[0]}x{size[1]}: {len(expected)} checks, {len(different)} different")
    return [f"  {key}: {actual.get(key, 'missing')}, expected {expected[key]}" for key in different]


def main() -> int:
    """Print the differences at every width, and return 1 when there is one."""
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5173/"
    SHOTS.mkdir(parents=True, exist_ok=True)
    failed = False
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for name, size in VIEWPORTS.items():
            differences = _compare(browser, url, name, size)
            failed = failed or bool(differences)
            print("\n".join(differences), end="\n" if differences else "")
        browser.close()
    print("FAIL" if failed else "PASS")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())

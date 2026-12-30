"""Self-contained review page."""

from base64 import b64encode
from html import escape


def comparison(
    name: str,
    original: bytes,
    generated: bytes,
    *,
    title: str = "PrizeGacha",
    size: tuple[int, int] = (256, 128),
    meta_line: str = "",
    warning: str | None = None,
    wide: bool = False,
) -> str:
    jp, en = (b64encode(data).decode("ascii") for data in (original, generated))
    width, height = size
    aspect = "aspect-ratio:2/1;" if wide else ""
    warn_html = f"<p class='warning'>{escape(warning)}</p>" if warning else ""
    meta_html = f"<p>{escape(meta_line)}</p>" if meta_line else ""
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{escape(title)} | Precia</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#151522;color:#f7f5ff;font:16px system-ui}}
main{{max-width:1140px;margin:7vh auto;padding:22px}}h1{{margin:0;font-size:32px}}
header,footer{{color:#bbb9d6}}section{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
figure{{margin:24px 0}}
img{{width:100%;{aspect}display:block;background:repeating-conic-gradient(#262536 0% 25%,#343249 0% 50%) 50%/16px 16px}}
figcaption{{padding:10px 0;font-weight:600}}strong{{color:#a4e9cf}}.warning{{color:#ffcd87}}
code{{overflow-wrap:anywhere}}input:checked~section img{{max-width:{width}px;aspect-ratio:auto}}
</style>
<main><header>PRECIA / BANNER REVIEW</header><h1>{escape(title)}</h1>
<p><code>{escape(name)}</code></p>
<input type="checkbox" id="size"><label for="size"> Native size ({width} × {height})</label>
<section>
<figure><figcaption>Original JP</figcaption><img src="data:image/png;base64,{jp}" alt="Original Japanese banner"></figure>
<figure><figcaption><strong>Generated EN</strong></figcaption><img src="data:image/png;base64,{en}" alt="Generated English banner"></figure>
</section>
{meta_html}{warn_html}<footer>Check the frame, artwork and lettering. Approve only in the Precia terminal.</footer>
</main></html>"""

"""Regenerate the terms and support pages in English, Korean and Japanese.

Run from the repo root:

    pip install markdown
    python3 scripts/build_i18n_pages.py

The terms text comes from docs/legal/terms_of_service.md, .ko.md and .ja.md
in the main onus repo (private), checked out as the sibling directory ../onus.
The support text is in this file.
"""
import html
import markdown
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_REPO = os.path.join(ROOT, "..", "onus", "docs", "legal")
SITE = "https://joinonus.app"
PREFIX = {"en": "", "ko": "/ko", "ja": "/ja"}
LANG_NAMES = [("en", "English"), ("ko", "한국어"), ("ja", "日本語")]

PAGE_TEMPLATE = """<!doctype html>
<html lang="{lang}" data-page="{page}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — On/Us</title>
<link rel="stylesheet" href="/style.css">
{alternates}
<script src="/lang.js" defer></script>
</head>
<body>
<header>
<a class="brand" href="/">On/Us</a>
<select class="lang-select" id="lang-select" aria-label="Language" hidden>
{options}
</select>
<noscript><nav class="lang-links">{noscript_links}</nav></noscript>
</header>
<main>
{body}
</main>
<footer>
<a href="/privacy">{privacy}</a> · <a href="{prefix}/terms">{terms}</a> · <a href="{prefix}/support">{support}</a>
</footer>
</body>
</html>
"""

LANGS = {
    "en": {
        "terms_title": "Terms of Service",
        "support_title": "Support",
        "footer": ("Privacy Policy", "Terms of Service", "Support"),
        "terms_src": "terms_of_service.md",
    },
    "ko": {
        "terms_title": "이용약관",
        "support_title": "지원",
        "footer": ("개인정보처리방침 (English)", "이용약관", "고객 지원"),
        "terms_src": "terms_of_service.ko.md",
    },
    "ja": {
        "terms_title": "利用規約",
        "support_title": "サポート",
        "footer": ("プライバシーポリシー (English)", "利用規約", "サポート"),
        "terms_src": "terms_of_service.ja.md",
    },
}

SUPPORT_BODY = {
    "en": """<h1>Support</h1>
<p>Need help with On/Us, or can't open the app? Email us.</p>
<ul>
<li>Help with the app and your account: {support}</li>
<li>Privacy questions: {privacy}</li>
<li>Legal and terms questions: {legal}</li>
</ul>""",
    "ko": """<h1>고객 지원</h1>
<p>On/Us 이용에 도움이 필요하신가요, 아니면 앱이 열리지 않나요? 이메일로 문의해 주세요.</p>
<ul>
<li>앱과 계정 문의: {support}</li>
<li>개인정보 문의: {privacy}</li>
<li>법률 및 약관 문의: {legal}</li>
</ul>""",
    "ja": """<h1>サポート</h1>
<p>On/Usの使い方でお困りの場合や、アプリが開けない場合は、メールでお問い合わせください。</p>
<ul>
<li>アプリとアカウントに関するお問い合わせ: {support}</li>
<li>プライバシーに関するお問い合わせ: {privacy}</li>
<li>法律および利用規約に関するお問い合わせ: {legal}</li>
</ul>""",
}


def mail(address):
    return f'<a href="mailto:{address}">{address}</a>'


def url(lang, page):
    return f"{PREFIX[lang]}/{page}"


def terms_body(lang):
    with open(os.path.join(SOURCE_REPO, LANGS[lang]["terms_src"]), encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"^# .+\n", "", text, count=1)
    # python-markdown starts a list only after a blank line. Insert one where
    # the source opens a list right after a paragraph. Whitespace only.
    fixed = []
    for line in text.split("\n"):
        if line.startswith("- ") and fixed and fixed[-1].strip() != "" and not fixed[-1].startswith("- "):
            fixed.append("")
        fixed.append(line)
    body = markdown.markdown("\n".join(fixed), extensions=["tables"])
    return f"<h1>{LANGS[lang]['terms_title']}</h1>\n" + body


def render(lang, page, title, body):
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{SITE}{url(code, page)}/">' for code, _ in LANG_NAMES
    )
    alternates += f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{url("en", page)}/">'
    options = "\n".join(
        f'<option value="{code}"{" selected" if code == lang else ""}>{name}</option>' for code, name in LANG_NAMES
    )
    noscript_links = " · ".join(f'<a href="{url(code, page)}">{name}</a>' for code, name in LANG_NAMES)
    privacy, terms, support = LANGS[lang]["footer"]
    return PAGE_TEMPLATE.format(
        lang=lang, page=page, title=html.escape(title), alternates=alternates, options=options,
        noscript_links=noscript_links, body=body, prefix=PREFIX[lang],
        privacy=privacy, terms=terms, support=support,
    )


def write(lang, page, title, body):
    out_dir = os.path.join(ROOT, PREFIX[lang].lstrip("/"), page)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(render(lang, page, title, body))


if __name__ == "__main__":
    for lang, info in LANGS.items():
        write(lang, "terms", info["terms_title"], terms_body(lang))
        support = SUPPORT_BODY[lang].format(
            support=mail("support@joinonus.app"), privacy=mail("privacy@joinonus.app"), legal=mail("legal@joinonus.app")
        )
        write(lang, "support", info["support_title"], support)
    print("Regenerated terms and support pages in en, ko, ja")

"""Render one feedback call to action per article without collecting reader data."""
from html import escape
import re

FORM_URL = 'https://docs.google.com/forms/d/e/1FAIpQLSf8ybGcAi6hXm-hvkK73Dxk7JghaYOeuf8Mgur7c15dF9ppFw/viewform'
STYLE = '''<style id="article-feedback-style">
.post-body .article-feedback{margin:36px 0;padding:24px;background:#edf3e7;border:1px solid var(--line);border-radius:6px}
.post-body .article-feedback h2{font-size:21px;line-height:1.6;margin:0 0 14px}
.post-body .article-feedback p{margin:0 0 14px}.post-body .article-feedback p:last-child{margin-bottom:0}
.post-body .article-feedback .contact-link{display:inline-flex;align-items:center;justify-content:center;min-height:48px;max-width:100%;padding:12px 20px;background:var(--ink);color:white;text-decoration:none;border-radius:6px}
.post-body .article-feedback .feedback-note{font-size:14px;color:var(--muted)}
@media(max-width:680px){.post-body .article-feedback{padding:20px}.post-body .article-feedback .contact-link{width:100%}}
</style>'''


def render_feedback(content, number, title):
    """Reuse existing button locations; otherwise insert before related articles.

    No entry IDs are assumed: readers identify the article in the free-text field.
    Historical body text and plain-text form links remain intact.
    """
    if 'class="article-feedback"' in content:
        return content
    section = ('<section class="article-feedback" aria-label="この記事の感想">'
               '<h2>この記事はいかがでしたか？</h2>'
               '<p>感想や改善アイデアがあれば、ぜひ教えてください。ひとことでも励みになります。</p>'
               '<p><a class="contact-link" href="' + FORM_URL + '" target="_blank" rel="noopener noreferrer">この記事の感想を送る</a></p>'
               '<p class="feedback-note">ひとことでも嬉しいです。お名前・メールアドレスは任意です。</p>'
               '<p class="feedback-note">フォームの感想欄に「記事' + escape(str(int(number))) + 'の感想」と記事タイトル「' + escape(title) + '」をご記入ください。</p></section>')
    marker = '<!-- article-feedback -->'
    if marker in content:
        return content.replace(marker, section, 1)
    existing = re.search(r'<section class="article-contact-cta"[^>]*>.*?</section>', content, re.S)
    if existing:
        return content[:existing.start()] + section + content[existing.end():]
    related = content.find('<section class="related-articles"')
    if related != -1:
        return content[:related] + section + content[related:]
    return content + section

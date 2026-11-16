"""Check generated feedback placement, source preservation, and publication metadata."""
from pathlib import Path
import importlib.util
import re
from html import unescape
import shutil
import tempfile
import unittest
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('feedback_publisher', ROOT / '_scheduled/publish.py')
publisher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publisher)

class FeedbackTest(unittest.TestCase):
    def test_all_articles_have_one_feedback_and_keep_prose(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'blog'
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('.git', '_site', '__pycache__'))
            publisher.publish(root, datetime.fromisoformat('2026-11-16T14:00:00+09:00'))
            source = (root / '_scheduled/blog-source.html').read_text()
            posts = re.findall(r'<details class="post" id="([^"]+)"><summary>.*?</summary><div class="post-body">(.*?)</div></details>', source, re.S)
            self.assertEqual(len(posts), 28)
            for id, body in posts:
                page = (root / (id + '.html')).read_text()
                self.assertEqual(page.count('class="article-feedback"'), 1)
                self.assertIn('target="_blank" rel="noopener noreferrer">この記事の感想を送る', page)
                self.assertNotIn('entry.', page)
                if '<section class="related-articles"' in page:
                    self.assertLess(page.index('class="article-feedback"'), page.index('<section class="related-articles"'))
                # Preserve all existing article paragraphs except the explicitly reused CTA.
                body = re.sub(r'<section class="article-contact-cta"[^>]*>.*?</section>', '', body, flags=re.S)
                for paragraph in re.findall(r'<p>.*?</p>', body, re.S):
                    self.assertIn(unescape(re.sub(r'<[^>]+>', '', paragraph)), unescape(re.sub(r'<[^>]+>', '', page)))
            page = (root / 'article-keep-blogging.html').read_text()
            self.assertLess(page.index('class="article-feedback"'), page.index('<h2>おわりに</h2>'))
            self.assertIn('href="article-contact.html"', page)
            self.assertIn('href="article-keep-blogging.html"', (root / 'article-contact.html').read_text())
            self.assertIn('article-keep-blogging.html', (root / 'sitemap.xml').read_text())
            self.assertIn('article-keep-blogging.html', (root / 'index.html').read_text())

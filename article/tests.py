import unittest
from article.utils import (
    build_article_detail_cache_key,
    build_article_list_cache_key,
    build_article_search_cache_key,
)


class ArticleCacheKeyTests(unittest.TestCase):
    def test_article_list_cache_key_uses_page_and_page_size(self):
        self.assertEqual(build_article_list_cache_key(2, 10), "article_list_page_2_size_10")

    def test_article_detail_cache_key_is_stable(self):
        self.assertEqual(build_article_detail_cache_key(8), "article_detail_8")

    def test_article_search_cache_key_hashes_keyword(self):
        key = build_article_search_cache_key("Django")
        self.assertTrue(key.startswith("article_search_"))
        self.assertNotIn("Django", key)

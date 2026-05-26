import hashlib


def build_article_list_cache_key(page, page_size):
    return f"article_list_page_{page}_size_{page_size}"


def build_article_detail_cache_key(article_id):
    return f"article_detail_{article_id}"


def build_article_search_cache_key(keyword):
    keyword_hash = hashlib.md5(keyword.encode()).hexdigest()
    return f"article_search_{keyword_hash}"

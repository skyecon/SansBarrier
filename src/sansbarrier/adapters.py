"""Adapters accept entire documents with inline styles, leaving the input intact."""

from . import extract_text


def from_soup(soup):
    """Accept a Beautiful Soup document or Tag."""
    return extract_text(str(soup))


def from_lxml(element):
    """Accept an lxml HTML document or element."""
    from lxml.html import tostring

    return extract_text(tostring(element, encoding="unicode", with_tail=False))


def from_scrapy(response):
    """Accept a Scrapy TextResponse, including HtmlResponse."""
    return extract_text(response.text)

#!/usr/bin/env python3
"""Compatibility entry point; new commands should use splitter.py."""
from splitter import build_patterns, group_pages, main, section_of_page

if __name__ == "__main__":
    main()

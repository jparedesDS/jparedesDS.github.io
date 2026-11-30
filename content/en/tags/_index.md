+++
title = "Tags"
url = "/en/blog/tags/"
# SEO: the tag index and every tag page (by cascade) are thin listings of
# the same posts, so they are noindex (follow) and left out of the sitemap.
[params]
  noindex = true
[sitemap]
  disable = true
[cascade]
  [cascade.params]
    noindex = true
  [cascade.sitemap]
    disable = true
+++

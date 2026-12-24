# SiteCheck
Install by copying this folder. Python 3.9+, standard library only.
Run `python3 sitecheck.py sample.html` or supply a trusted HTTP(S) page.
See demo.txt for sample output. Run `python3 -m unittest` here.
Exit 0 means clear, 1 findings, 2 input error.

[lychee](https://github.com/lycheeverse/lychee) checks links across formats.
SiteCheck pairs link failures with line numbers for accessibility fixes in a single static page.
Checks anchor hrefs, same-page IDs, headings, language, title and alt presence.
Empty alt is allowed. No JS rendering, base tag support or WCAG certification.
Use trusted inputs only. It follows links including external hosts and redirects
with GET, so avoid private networks and links that trigger actions.

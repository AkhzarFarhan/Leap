# The C++ Leap

A printable book on modern C++, from bytes to big systems: how source code becomes a process, objects
and pointers, memory, ownership, move semantics, exceptions, classes, templates, the standard library,
concurrency, the memory model, caches, low latency, debugging tools, idioms, Linux systems programming
and architecture. Every chapter has diagrams and ends with five quick questions, answered at the back.

18 chapters in six parts, 48 diagrams, 90 quick checks with answers, cheat sheets and a
further-reading list: about 150 pages in A5, or about 105 in A4. Every complete code example is
compiled and run with GCC and Clang under AddressSanitizer and UndefinedBehaviorSanitizer.

## Reading and printing

1. Open https://akhzarfarhan.github.io/Pages/cpp-leap/ (the built book lives in the AkhzarFarhan/Pages repository, `cpp-leap/index.html`).
   It is one self-contained file: fonts and the typesetting engine are embedded, so a saved copy works offline.
2. Open it in Chrome or Edge on a computer. The browser lays out the pages, the contents and the
   page numbers; this takes a few seconds, and the bar at the top shows the page count when it is done.
3. Choose **A5 book** (default) or **A4** in the bar.
4. Print with Ctrl+P (⌘P on a Mac):
   - Paper size: A5 or A4, to match your choice. To print A5 pages on A4 paper, set “Pages per sheet”
     to 2, or Save as PDF and print the PDF as a booklet.
   - Margins: Default. Scale: 100%.
   - Turn on “Background graphics”; turn off “Headers and footers”.

The page numbers in the contents are computed in your browser from the actual layout, so they always
match the printed pages.

## Building from source

The chapters are Markdown files in [`src/`](src/), with diagrams as inline SVG and the quick-check
questions in `<quiz>` blocks. `build.py` turns them into the single HTML file.

```bash
./fetch-vendor.sh                 # Paged.js and the three fonts, via npm
pip install markdown pygments
python3 build.py                  # writes the-cpp-leap.html (not committed here; published to Pages)
python3 check.py                  # compiles and runs every complete code example (GCC and Clang, with sanitizers)
node render.js                    # optional: typesets in headless Chromium and reports overflowing elements
```

`render.js` needs Playwright with Chromium installed.

Third-party components embedded in the HTML are listed in [`third_party/`](third_party/README.md).

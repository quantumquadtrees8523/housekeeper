# Code style

Last checked: 2026-12-24, against the guide's text and this repository's Python files.

The [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html) is the guiding convention
for code here. The guide has the actual rules (its source is `pyguide.md` in `google/styleguide`, if the site
can't be reached). Roughly, code in its form looks like this:

- Small, readable functions with descriptive names, and little happening at the top level of a file: a
  `main()` behind the usual `__name__` check.
- Docstrings that let someone use a module or function without reading its body, with `Args:`, `Returns:`
  and `Raises:` where they help.
- Whole modules imported, one per line, so it's clear where a name comes from. Type annotations on what
  other code calls.
- Specific exceptions, little mutable global state, four-space indents, and lines of about 80 characters.

The guide also puts weight on being consistent with the code around a change, while letting a codebase move
toward the newer style over time.

The Python here (`manual/tools/`, and snippets inside the shell scripts) was written before this was
adopted. It's close in places, but tends toward longer lines, few annotations or function docstrings, and
work done at the top level. New Python takes the guide's form, and older files can move toward it as they're
worked on. No formatter or linter is set up.

The guide covers Python only. The Bash that makes up most of this repository has its own steady form, which
the existing scripts show; the guide's general spirit carries over, but its rules don't.

In the wiki: [build context](../wiki/build-context.md).

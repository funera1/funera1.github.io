# Academic Pages
**Academic Pages is a GitHub Pages template for personal and professional portfolio-oriented websites.**

![Academic Pages template example](images/themes/homepage-light.png "Academic Pages template example")

# Getting Started

1. Register a GitHub account if you don't have one and confirm your e-mail (required!)
1. Click the "Use this template" button in the top right.
1. On the "New repository" page, enter your public repository name as "[your GitHub username].github.io", which will also be your website's URL.
1. Edit site-wide configuration in `_config.yml` and double check that the `url` is the one that you just selected in the previous step and that `repository` reflects the correct path for your repository.
1. Add your site content, upload any files (like PDFs, .zip files, etc.) to the `files/` directory. They will appear at https://[your GitHub username].github.io/files/example.pdf.
1. Check status by going to the repository settings, in the "GitHub pages" section
1. (Optional) Use the Jupyter notebooks or python scripts in the `markdown_generator` folder to generate markdown files for publications and talks from a TSV file.

See more info at https://academicpages.github.io/

### Additional Tutorials

Additional tutorials for working with the Academic Pages template can be found at the following sites:
- https://jayrobwilliams.com/posts/2020/06/academic-website/

## Managing this site’s bibliography

Edit `_bibliography/publications.bib`. Do not edit `_data/publications.json` or
`files/bibtex/*.bib` directly: they are generated, retain the existing JSON schema,
and are committed so GitHub Pages can build without additional Jekyll plugins.
The English and Japanese pages share the same generated data.

```bash
python3 -m venv .venv
.venv/bin/pip install -r scripts/bibliography-requirements.txt
.venv/bin/python scripts/build_publications.py
.venv/bin/python scripts/build_publications.py --check
```

For local Jekyll builds, use the wrapper (with Ruby dependencies installed):

```bash
BIBLIOGRAPHY_PYTHON=.venv/bin/python sh scripts/site.sh build
BIBLIOGRAPHY_PYTHON=.venv/bin/python sh scripts/site.sh serve --config _config.yml,_config_docker.yml
```

Docker also generates the JSON and individual BibTeX files before building/serving:

```bash
docker compose up --build
docker compose run --rm jekyll-site sh scripts/site.sh build --config _config.yml,_config_docker.yml
```

After editing `.bib` while the preview is running, run the generator again (Jekyll
will see the JSON change), or restart the container. Commit the `.bib`, JSON and
`files/bibtex/` changes together before pushing to GitHub Pages. The read-only
`Check bibliography` workflow rejects stale generated output; it does not push or deploy.

Each entry uses standard `title`, `author`, `journal`/`booktitle`, `year`, `month`,
`doi`, and `url` fields. Optional `pdf`, `github`, `slides`, and `poster` fields produce links. Local poster PDFs can be stored under `files/posters/`.
The standard `url` field is retained in citations but is not displayed as a website link.
Use `and` between authors. English names may use `Fujii, Daigo`; Japanese names
may use `藤井, 大悟`. Your own name is automatically bolded.

Website-only fields:

- `site_group`: one of the six `heading` values in `_bibliography/groups.json`.
- `site_venue`: full displayed conference or journal name.
- `site_venue_abbr`: bold abbreviation in parentheses, e.g. `EdgeSys`.
- `site_venue_event`: bold event name appended without parentheses, e.g. `SOSP`.
- `site_venue_context`: optional context, e.g. `co-located with EuroSys`.
- `site_venue_year`: retained venue year metadata; the displayed year appears once in the date line.
- `site_location`: confirmed event location. Metadata is generated in date, location, volume/issue, journal pages order; Japanese pages use Japanese dates.
- `site_event_date`: event year/month (`YYYY-MM`); distinguishes event date from publication date.
- `site_presentation`: set to `oral` or `poster` for a localized presentation label at the end of the metadata line. Conference page numbers remain in BibTeX but are omitted from the website; journal pages remain visible.
- `site_award`: award text.
- `site_source`, `site_bib_source`, `site_source_kind`: provenance, not displayed.

Order within each group follows the `.bib` file. The combined domestic section
is displayed newest first using `site_event_date` (`YYYY-MM`), falling back to
the BibTeX year/month; use the event date rather than the proceedings publication date. Existing visible categories are
mapped by `_data/publication_sections.yml`, including the separate Talks section.
Downloadable BibTeX omits the `site_*` fields.

Research performed on 2026-12-03: three records use official J-STAGE/Crossref
BibTeX exports, five use author-lab BibTeX, and two are transcribed from official
poster/program information. Original fetched exports are kept in
`_bibliography/sources/`; per-entry URLs/status are in `_bibliography/provenance.json`.
The J-STAGE citation key contained a space, so the working copy uses an ASCII key.
Japanese author ordering is normalized in the working copy; fetched copies remain intact.

The SOSP 2025 SRC title/authorship still relies on the user’s supplied information;
an individual public record/BibTeX was not located. Its `site_source_kind` is
`user-provided-pending`; the SOSP link only verifies the event, not the individual submission.
The May 2026 OS research meeting entry and the final ComSys 2026 poster title/authors
were later supplied by the user (`user-provided`). No DOI, PDF, exact date, or venue
has been inferred for these entries.
The official ETNET title omits `機構`, so it has been corrected. The journal’s
volume/issue/pages/DOI are now confirmed by J-STAGE, replacing the old pending note.

Run parser/generator checks with:

```bash
.venv/bin/python -m unittest discover -s scripts/tests
```

## Research experience

Edit `_data/research_experience.json`. Entries render on both profile pages in
array order using `_includes/research-experience.html`. The home-only styles are
in `_sass/layout/_research-experience.scss`; they share the existing home font,
content width, section headings, and light/dark color variables.

`institution` contains `name` (`en`/`ja`) and optional `url`. `role`, `period`,
and optional `summary` contain localized `en`/`ja` strings; missing Japanese
values fall back to English. `group` and `project` are optional objects in the
same shape as `institution`. `mentors` is an optional array of these objects,
allowing a separate URL for each mentor. Use `null`/`[]` or omit optional fields
to hide their rows. Add another entry for an internship or visiting position.
Only supplied experience details should be entered; the current start date is
still a placeholder, and the unconfirmed group/mentors/project are unset.

Example optional fields within an experience entry:

```json
{
  "group": {"name": {"en": "Group name", "ja": "グループ名"}, "url": "https://example.org/group"},
  "mentors": [{"name": {"en": "Mentor name", "ja": "氏名"}, "url": "https://example.org/mentor"}],
  "project": {"name": {"en": "Project name", "ja": "プロジェクト名"}, "url": "https://example.org/project"}
}
```

Dark mode follows the system preference. An explicit `data-theme="dark"` or
`data-theme="light"` on the root HTML element takes precedence; the existing
`site_theme: dark` configuration is also honored.

## Running locally

When you are initially working on your website, it is very useful to be able to preview the changes locally before pushing them to GitHub. To work locally you will need to:

1. Clone the repository and made updates as detailed above.

### Using a different IDE
1. Make sure you have ruby-dev, bundler, and nodejs installed
    
    On most Linux distributions and [Windows Subsystem Linux](https://learn.microsoft.com/en-us/windows/wsl/about) the command is:
    ```bash
    sudo apt install ruby-dev ruby-bundler nodejs
    ```
    If you see error `Unable to locate package ruby-bundler`, `Unable to locate package nodejs `, run the following:
    ```bash
    sudo apt update && sudo apt upgrade -y
    ```
    then try running `sudo apt install ruby-dev ruby-bundler nodejs` again.

    On MacOS the commands are:
    ```bash
    brew install ruby
    brew install node
    gem install bundler
    ```
1. Run `bundle install` to install ruby dependencies. If you get errors, delete Gemfile.lock and try again.

    If you see file permission error like `Fetching bundler-2.6.3.gem ERROR:  While executing gem (Gem::FilePermissionError) You don't have write permissions for the /var/lib/gems/3.2.0 directory.` or `Bundler::PermissionError: There was an error while trying to write to /usr/local/bin.`
    Install Gems Locally (Recommended):
    ```bash
    bundle config set --local path 'vendor/bundle'
    ```
    then try run `bundle install` again. If succeeded, you should see a folder called `vendor` and `.bundle`.

1. Run `jekyll serve -l -H localhost` to generate the HTML and serve it from `localhost:4000` the local server will automatically rebuild and refresh the pages on change to Markdown (*.md) and HTML files, while changes to the core template and configuration (i.e., `_config.yml`) will require stopping and restarting Jekyll.
    You may also try `bundle exec jekyll serve -l -H localhost` to ensure jekyll to use specific dependencies on your own local machine.

If you are running on Linux it may be necessary to install some additional dependencies prior to being able to run locally: `sudo apt install build-essential gcc make`

## Using Docker

Working from a different OS, or just want to avoid installing dependencies? You can use the provided `Dockerfile` to build a container that will run the site for you if you have [Docker](https://www.docker.com/) installed.

You can build and execute the container by running the following command in the repository:

```bash
chmod -R 777 .
docker compose up
```

You should now be able to access the website from `localhost:4000`.

### Using the DevContainer in VS Code

If you are using [Visual Studio Code](https://code.visualstudio.com/) you can use the [Dev Container](https://code.visualstudio.com/docs/devcontainers/containers) that comes with this Repository. Normally VS Code detects that a development container configuration is available and asks you if you want to use the container. If this doesn't happen you can manually start the container by **F1->DevContainer: Reopen in Container**. This restarts your VS Code in the container and automatically hosts your academic page locally on http://localhost:4000. All changes will be updated live to that page after a few seconds.

# Maintenance

Bug reports and feature requests to the template should be [submitted via GitHub](https://github.com/academicpages/academicpages.github.io/issues/new/choose). For questions concerning how to style the template, please feel free to start a [new discussion on GitHub](https://github.com/academicpages/academicpages.github.io/discussions).

This repository was forked (then detached) by [Stuart Geiger](https://github.com/staeiou) from the [Minimal Mistakes Jekyll Theme](https://mmistakes.github.io/minimal-mistakes/), which is © 2016 Michael Rose and released under the MIT License (see LICENSE.md). It is currently being maintained by [Robert Zupko](https://github.com/rjzupkoii), and additional maintainers would be welcome.

## Bugfixes and enhancements

If you have bugfixes and enhancements that you would like to submit as a pull request, you will need to [fork](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/fork-a-repo) this repository as opposed to using it as a template. This will also allow you to [synchronize your copy](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/syncing-a-fork) of the template to your fork as well.

Unfortunately, one logistical issue with a template theme like Academic Pages that makes it a little tricky to get bug fixes and updates to the core theme. If you use this template and customize it, you will probably get merge conflicts if you attempt to synchronize, although [rebasing](https://git-scm.com/docs/git-rebase) the changes from this template will work along with manually [cherry picking](https://git-scm.com/docs/git-cherry-pick) the relevant commits. If you are not comfortable with the Git command line, you can save your various `.yml` configuration files and Markdown files, delete the repository, and fork it again. 

---
<div align="center">
    
![pages-build-deployment](https://github.com/academicpages/academicpages.github.io/actions/workflows/pages/pages-build-deployment/badge.svg)
[![GitHub contributors](https://img.shields.io/github/contributors/academicpages/academicpages.github.io.svg)](https://github.com/academicpages/academicpages.github.io/graphs/contributors)
[![GitHub release](https://img.shields.io/github/v/release/academicpages/academicpages.github.io)](https://github.com/academicpages/academicpages.github.io/releases/latest)
[![GitHub license](https://img.shields.io/github/license/academicpages/academicpages.github.io?color=blue)](https://github.com/academicpages/academicpages.github.io/blob/master/LICENSE)

[![GitHub stars](https://img.shields.io/github/stars/academicpages/academicpages.github.io)](https://github.com/academicpages/academicpages.github.io)
[![GitHub forks](https://img.shields.io/github/forks/academicpages/academicpages.github.io)](https://github.com/academicpages/academicpages.github.io/fork)
</div>

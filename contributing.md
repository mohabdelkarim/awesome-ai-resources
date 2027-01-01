# Contributing

Thanks for helping keep this list high-signal and trustworthy.

## What belongs here

* Resources that are **free or meaningfully freemium** and **legal** to access
* Official docs, open textbooks, reputable courses, and maintained repos
* Links that fit a clear spot on the learning roadmap or in Tools / Practice
* Resources in English. Other languages may come later

## What does not belong

* Paywalled ebook dumps, cracked PDFs, or shady mirrors
* Duplicate entries of something already listed
* Pure marketing pages with no learning value
* Tools for work or for studying other subjects. The list is for learning and building AI

## How to add a resource

1. Fork the repo and create a branch
2. Add the entry to the right section of [data/resources.yml](data/resources.yml). `README.md` is generated from it, so do not edit it by hand
3. Use this format:

   ```yaml
   - id: example-course
     name: "Example Course"
     url: https://example.com/
     description: "Short description ending with a full stop."
     level: beginner
     access: free
     requires: [python]
   ```

4. Pick the values from the list at the top of the file. `access` is what a reader can use without paying, and a free trial counts as `preview`. Leave out `pick`, which is chosen by the maintainer
5. Rebuild the README and run the tests:

   ```bash
   pip install -r scripts/requirements.txt
   python scripts/build_readme.py
   python -m unittest discover -s scripts -p "test_*.py"
   ```

6. Open a pull request using the PR template

If you cannot run Python, change only `data/resources.yml` and say so in the pull request. The README check will fail until the maintainer rebuilds it.

The website in [website/](website/README.md) reads the same file, so you do not need to change it.

## Your own project

You may suggest something you made. Say so in the pull request, and describe it without marketing language.

## License

The list is released under [CC0 1.0](LICENSE). The code in `scripts/` and `website/` is under the [MIT License](scripts/LICENSE). By contributing you agree to the same terms.

## Suggesting without a PR

Open an issue with the **Resource suggestion** template if you prefer maintainers to add it.

## Link health

URLs are auto-checked every Thursday. Broken, moved and archived links are listed in `link-health-report.md`, along with links that block the script and need a look in a browser. Suggested replacements are reviewed by the maintainer before they reach the list.

## Scheduled publishing

Scheduled Git writes require the repository secret `PUSH_TOKEN`. The workflow checks the account, primary verified email, remote and branch before publishing through the GitHub CLI. A missing or mismatched credential stops publication. Checkout credentials are never reused for pushes.

For a fork, review the repository and owner checks in the workflow and `.github/owner-git.sh` before enabling scheduled writes. Use a token limited to the intended repository with Contents read/write and Email addresses read. Grant issue or pull request permissions only if you use those features.

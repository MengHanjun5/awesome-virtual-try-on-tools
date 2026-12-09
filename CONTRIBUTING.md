# Contributing

Tool users, developers, and competing providers are welcome to contribute. Every submission follows the same criteria.

## Suggest or update a tool

1. Open the official tool or public interactive demo in a browser. Check the available try-on controls, supported categories, pricing, and whether an account is required. A product announcement, research paper, directory, or landing page without access to an online try-on tool does not qualify.
2. Look for the product and its domain in [data/tools.json](data/tools.json). Update the existing entry when the same product moves, changes name, or adds a feature.
3. [Open an issue](https://github.com/MengHanjun5/awesome-virtual-try-on-tools/issues/new/choose) or submit a pull request. Include the official tool URL, supporting official pages, the date you verified the information, and any relationship to the tool. Describe any login wall, regional restriction, or step you could not verify. Keep personal photos, account details, and session URLs out of submissions.

## Edit the dataset

Edit [data/tools.json](data/tools.json) and regenerate the README. The dataset uses a JSON array with one object per product.

| Field | How to fill it in |
| --- | --- |
| `id` | Stable, lowercase kebab-case identifier. Keep it when updating a product. |
| `name` | Product or brand name as shown on the official site. |
| `url` | Public official tool page or official demo. Remove unnecessary tracking parameters. |
| `description` | 20–40 words in English about what users can preview and how the tool works. |
| `categories` | One or more of `clothes`, `glasses`, `jewelry`, `hair`, `makeup`, and `all-in-one`. Put the README category first. |
| `pricing` | `free` for a free linked experience, `freemium` for free access or starter credits with paid options, `paid` for a paid experience, or `unknown`. |
| `requires_login` | `true` if previewing or generating requires an account, `false` if guest try-on is available, or `"unknown"`. |
| `maintainer_owned` | Boolean used to count third-party entries. |
| `last_verified` | The date you manually checked the official experience, in `YYYY-MM-DD` format. Use `null` when the date is unknown. |
| `sources` | An array of public official URLs that support the entry. |
| `verification_notes` | Optional single-line note for a material limitation in what you could verify. |

## Run the checks

Run from the repository root with Python 3.11 or later.

```sh
python3 scripts/validate-tools.py
python3 scripts/generate-readme.py
python3 scripts/generate-readme.py --check
```

Include both the JSON change and the generated README change in your pull request. Update the [changelog](CHANGELOG.md) for additions, removals, and material information corrections.

## Report a broken link

Use the broken link issue form and include the exact listed URL, when you checked it, and what happened. A status code, redirect destination, or visible error message helps. Include a replacement only if you verified the official page.

You can run `python3 scripts/check-links.py` to get an HTTP report. Access restrictions and temporary failures call for a manual recheck before changing an entry.

# Awesome Virtual Try-On Tools [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

A curated list of online tools for previewing clothes, glasses, jewelry, hairstyles, hair colors, and makeup in a browser.

## Contents

- [AI Clothes Try-On](#ai-clothes-try-on)
- [Virtual Glasses Try-On](#virtual-glasses-try-on)
- [Virtual Jewelry Try-On](#virtual-jewelry-try-on)
- [Virtual Hairstyle and Hair Color](#virtual-hairstyle-and-hair-color)
- [Virtual Makeup](#virtual-makeup)
- [All-in-One Virtual Try-On](#all-in-one-virtual-try-on)
- [Download the data](#download-the-data)
- [Local maintenance](#local-maintenance)
- [Inclusion criteria](#inclusion-criteria)
- [Contributing](#contributing)
- [License](#license)

Pricing and registration apply to the linked try-on experience. Free retailer previews and public demos can sit alongside paid products or business plans. Freemium includes tools that offer a limited set of free starter credits. Unknown means the detail could not be confirmed.

<!-- BEGIN GENERATED TOOLS -->

Last Updated: 2026-12-09

## AI Clothes Try-On

| Tool | Description | Try-On Type | Pricing | Registration | Website |
| --- | --- | --- | --- | --- | --- |
| FASHN | Generate on-model images from product photos and a person photo, or choose a model from the library. The web app supports clothing, shoes, and fashion accessories as product inputs. | Clothing | Freemium | Required | [Official tool](<https://fashn.ai/virtual-try-on>) |
| FitRoom | Preview an outfit on a portrait by pairing a garment image with a photo of a person. The browser tool offers sample garments and model photos alongside custom uploads. | Clothing | Freemium | Required | [Official tool](<https://fitroom.app/>) |

## Virtual Glasses Try-On

| Tool | Description | Try-On Type | Pricing | Registration | Website |
| --- | --- | --- | --- | --- | --- |
| Eyebuydirect | Preview selected eyeglass and sunglass frames with a live camera or an uploaded photo. Open the Try On control on a frame to compare different styles and colors. | Eyewear | Free | Optional | [Official tool](<https://www.eyebuydirect.com/virtual-try-on>) |
| Zenni Optical | Preview Zenni eyeglasses or sunglasses using a live camera or an uploaded photo. The try-on control appears on frame pages and supports browsing and comparing different styles. | Eyewear | Free | Unknown | [Official tool](<https://www.zennioptical.com/tryon>) |

## Virtual Jewelry Try-On

| Tool | Description | Try-On Type | Pricing | Registration | Website |
| --- | --- | --- | --- | --- | --- |
| iJewel3D | Preview a sample ring with a live camera or a hand photo. The public demo shows the try-on experience that iJewel3D offers for jewelry stores and product viewers. | Jewelry | Free | Optional | [Official tool](<https://demo.ijewel3d.com/web-vto/index.html>) |
| SeeJewel | Preview sample rings, earrings, necklaces, and bracelets using the live camera. The ring preview also offers a hand photo mode, with controls for selecting different sample designs. | Jewelry | Free | Optional | [Official tool](<https://seejewel.com/virtual-ar>) |

## Virtual Hairstyle and Hair Color

| Tool | Description | Try-On Type | Pricing | Registration | Website |
| --- | --- | --- | --- | --- | --- |
| Fotor | Upload a portrait to preview different haircuts and colors. The hairstyle tool offers preset looks and a text prompt option for describing a custom cut or shade. | Hair | Freemium | Unknown | [Official tool](<https://www.fotor.com/ai-hairstyle-changer/>) |
| TheHairStyler | Upload a portrait to preview hairstyles, colors, and highlights. The embedded Virtual Hairstyler offers a limited guest mode and a larger daily allowance with a free account. | Hair | Free | Optional | [Official tool](<https://www.thehairstyler.com/virtual-hairstyler>) |

## Virtual Makeup

| Tool | Description | Try-On Type | Pricing | Registration | Website |
| --- | --- | --- | --- | --- | --- |
| Maybelline | Preview individual Maybelline makeup products or compare full looks. The tool offers a live camera, photo upload, and sample models for exploring shades across makeup categories. | Makeup | Free | Unknown | [Official tool](<https://www.maybelline.com/virtual-try-on-makeup-tools>) |

## All-in-One Virtual Try-On

| Tool | Description | Try-On Type | Pricing | Registration | Website |
| --- | --- | --- | --- | --- | --- |
| Perfect Corp. | Explore browser demos for lipstick shades and hair color from the same showcase. The lipstick tool lets visitors compare shades, while a separate hair demo previews dye colors. | Makeup, Hair | Free | Unknown | [Official tool](<https://www.perfectcorp.com/business/showcase/lip-color>) |
| VirtualTryOn | Upload a photo to preview a new garment, glasses frame, ring, hairstyle, or hair color. The tools use the selected photo and a reference image or style input. | Clothing, Eyewear, Jewelry, Hair | Freemium | Required | [Official tool](<https://virtualtryon.pro/>) |

<!-- END GENERATED TOOLS -->

## Download the data

[View the JSON dataset](data/tools.json) or [download the raw JSON](https://raw.githubusercontent.com/MengHanjun5/awesome-virtual-try-on-tools/main/data/tools.json). The dataset includes stable IDs, all applicable categories, verification dates, and official sources. Each tool appears once in the README, under its primary category.

## Local maintenance

Run these commands from the repository root with Python 3.11 or later. The scripts use the Python standard library.

```sh
python3 scripts/validate-tools.py
python3 scripts/generate-readme.py
python3 scripts/generate-readme.py --check
python3 scripts/check-links.py
```

The generator updates the list and its date from the JSON. The link checker reports HTTP access, redirects, broken links, access restrictions, and network errors. A confirmed HTTP 404 or 410 makes it exit with status 1. Review the report and verify affected links in a browser before editing the data.

## Inclusion criteria

- Include official browser tools or public interactive demos that let users preview an item or style on a person, model, or photo.
- Verify the official tool page, its try-on controls, and available pricing and registration information. Record the date of the human check. A link check measures HTTP access only.
- Use one entry per product and a clean official URL. Describe the available inputs and previews in plain English.
- Use the same criteria and alphabetical order for every brand.

## Contributing

[Suggest a tool or report a broken link](https://github.com/MengHanjun5/awesome-virtual-try-on-tools/issues/new/choose), or open a pull request. [Read the contribution guide](CONTRIBUTING.md) for submission and verification steps.

## License

The repository's original documentation, scripts, and dataset curation are dedicated to the public domain under [CC0 1.0 Universal](LICENSE). Third-party sites, trademarks, and materials remain subject to their respective rights and terms.

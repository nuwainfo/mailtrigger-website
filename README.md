# MailTrigger website

This project is the website at [www.mailtrigger.net](https://www.mailtrigger.net/). It explains MailTrigger to people who meet it for the first time and leads them to create a mailbox.

MailTrigger is a mailbox that gets things done. When an email arrives, it follows your rules to notify people, reply, forward the email or call another system. The website shows this as a route map: a letter travels along coloured lines and stops where it is needed.

## How it works

```mermaid
flowchart LR
    A["Copy, stories, documentation"] --> B["GitHub"]
    B --> C["GitHub Actions<br/>tests"]
    B --> D["Cloudflare Pages<br/>builds and publishes"]
    D --> E["Readers"]
```

- **[Nuwa CMS](https://github.com/nuwainfo/nuwa-cms)** is the publishing package that Nuwa websites share. It reads the stories, checks their translations, holds the rule that picks a reader's language, writes the files for RSS and search engines, and replaces the site only after a complete build.
- **Cloudflare Pages** hosts the website. It takes the source from GitHub, builds it and publishes it.
- **The Worker** is a small program that Cloudflare runs when a reader opens a page. It picks the language and sends old addresses to their current page.
- **GitHub Actions** tests every change.

## Languages

The website speaks English, Traditional Chinese and Simplified Chinese.

```mermaid
flowchart LR
    A["Reader opens<br/>/blog/flight-alerts/"] --> B{"Chosen a language<br/>before?"}
    B -- "Yes" --> C["That language"]
    B -- "No" --> D["Browser language"]
```

- An address without a language, such as `/blog/`, opens in the first of the reader's languages that the site has. English is the default.
- An address with a language, such as `/zh-hant/blog/`, always opens in that language.
- The language menu switches the current page and remembers the choice for a year.

English and Traditional Chinese each have their own source. The build converts Traditional Chinese into Simplified Chinese, so one edit updates both. The product documentation, terms and privacy policy are in English.

## What to edit

| To change | Edit |
| --- | --- |
| Home page copy | `content/<language>/home.yml` |
| Menu and footer text | `content/<language>/interface.yml` |
| Stories | `content/<language>/blog/` |
| Terms and privacy policy | `content/en/pages/` |
| Plan prices and limits | `data/plans.yml` |
| Languages, domains, outside links, analytics | `data/site.yml` |
| Layout, colours, animation | `templates/`, `static/` |
| Language choice and redirects | `worker/` |

### Write a story

Add a Markdown file with the same name to `content/en/blog/` and `content/zh-hant/blog/`. Start it with:

```yaml
---
title: Every customer hears back at once
slug: customer-support          # The address, the same in both languages
date: 2024-03-14
status: published
description: One sentence about the story.
line: violet                    # Line colour: teal, blue, violet, crimson or orange
stops: [Customer writes, Reply goes out, Support gets the email]   # Three stops on the line
featured: true                  # Show it on the home page
featured_order: 3               # Its place on the home page
---
```

Open a pull request. The tests check that the story exists in both languages and that its links work.

### Update the product documentation

`documentation/` is a copy of `Documents/public` in the product. Edit it in the product, then copy the whole folder here. The build turns it into `/doc/` with Sphinx.

## Run it on your computer

You need Python 3.13, Node.js 22, Chrome and Git 2.42 or later.

```bash
pip install -r requirements.txt -r REQUIREMENTS_TEST.txt
npm ci

python build.py      # Build into site/
npm run dev          # Open http://localhost:8788, served the way Cloudflare Pages does
```

## Test it

```bash
python -m unittest tests.CoreFlowTest                               # The core flow: from the home page to sign-up
python -m unittest discover -s tests -t . -p '*Test.py' -v          # Every scenario
npm run test:worker                                                 # Domain, language and search engine rules, after a build
```

The tests read the built site in a real Chrome browser. Code and tests follow the team's [code principles](https://github.com/company-notes/agent-address/blob/main/CODE_PRINCIPLES.md) and [testing principles](https://github.com/company-notes/agent-address/blob/main/docs/TestingPrinciples.md).

## Publish it

The Cloudflare Pages project `mailtrigger-website` is connected to this repository and builds every push.

| Push to | Published at |
| --- | --- |
| `main` | The official website |
| Any other branch | A preview address for review |

1. Open a pull request and check the page at its preview address.
2. Merge into `main` after the tests pass. The official website updates by itself.
3. To go back, choose an earlier version in the deployment list of the Pages project.

The project uses these build settings:

| Setting | Value |
| --- | --- |
| Production branch | `main` |
| Build command | `pip install -r requirements.txt && python build.py` |
| Build output directory | `site` |

## Rules to keep

- **The product decides the plans.** Prices and limits in `data/plans.yml` match `AristotleAPI/payment/Plans.py` in MailTrigger. Change both together.
- **Describe only what readers can use today.** `isActive` in the product's `SMTP/actions/` tells whether an action is available.
- **Every MailTrigger domain leads to the official address.** Add a new one to `redirected_hosts` in `data/site.yml` and to the custom domains of the Pages project.
- **Search engines index the official address only.** The Worker adds `noindex` everywhere else.
- **Keep images, fonts, styles and scripts in a folder under `static/`.** Cloudflare serves them directly, without using the Worker's quota.
- **Renew the link preview images after changing the home page headline or the route map.** Build, run `python -m tools.SocialImages`, and commit the images.
- **Keep to common characters in Chinese headlines.** The build lists any character that the headline font lacks. Choose another word for it.

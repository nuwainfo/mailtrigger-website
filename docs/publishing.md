# Publish a blog post

The [MailTrigger blog](https://www.mailtrigger.net/blog/) shows people what they can do with MailTrigger, a mailbox that follows your rules when an email arrives. This guide takes a post from a draft to the official website. A browser and access to this GitHub repository are enough.

```mermaid
flowchart LR
    A["Write<br/>text and pictures"] --> B["Pull request<br/>one per post"]
    B --> C["Preview<br/>a copy of the site"]
    C --> D["Approve<br/>and merge"]
    D --> E["Official website<br/>updates by itself"]
```

Four terms are used throughout:

- **Markdown** is plain text with simple marks, such as `##` for a heading. Every post is a Markdown file.
- A **branch** is your own working copy of the project. The branch called `main` is the official website.
- A **pull request** asks to bring your branch into `main`. The team reviews the post there.
- A **preview** is a complete copy of the website built from your branch, at its own address.

## What a post consists of

A post is written in English and in Traditional Chinese. The website converts Traditional Chinese into Simplified Chinese, so two files cover three languages.

```text
content/
├── en/blog/backup-alerts.md         English
├── zh-hant/blog/backup-alerts.md    Traditional Chinese, same file name
└── images/backup-alerts/report.png  Pictures, shared by all languages
```

Readers then find the post in four places:

| Place | What appears there |
| --- | --- |
| The post's own page | Everything |
| Blog list | Every post, newest first, five to a page |
| Home page | The three posts that you feature |
| RSS feed, which news readers follow | Title and description of every post |

Both numbers are set in [data/site.yml](../data/site.yml).

## 1. Write the post

1. Create a branch from `main` and name it after the post, for example `post/backup-alerts`.
2. Put the pictures into `content/images/<post name>/`. PNG, JPEG and WebP all work. The website makes light copies for readers, so upload the originals.
3. Copy [the example post](new-post.example.md) to `content/en/blog/<post name>.md` and write the English text.
4. Save the Traditional Chinese text under the same file name in `content/zh-hant/blog/`.

The block between the `---` lines describes the post. Text fields are translated; all other fields are the same in both files.

| Field | What to write |
| --- | --- |
| `title`, `description` | The headline, and one or two sentences for the blog list and search results. |
| `slug` | The address, in lowercase letters, numbers and hyphens. `backup-alerts` becomes `/blog/backup-alerts/`. |
| `date` | The publication date, as `YYYY-MM-DD`. |
| `status` | `published`. |
| `featured`, `featured_order` | See [Choose the home page posts](#choose-the-home-page-posts). |
| `line`, `stops` | See [Draw the route](#draw-the-route). |

In the text, refer to pictures and other posts by file name. The website fills in the addresses for each language.

| To add | Write |
| --- | --- |
| A picture | `![What the picture shows](images/backup-alerts/report.png)` |
| A link to another post | `[link text]({filename}/how_mailtrigger_was_born.md)` |

### Choose the home page posts

Set `featured: true` and give the post a `featured_order`. The home page shows the three featured posts with the lowest numbers. To replace one, change its `featured` to `false` in the same pull request.

### Draw the route

A route is what MailTrigger does with an email, step by step. A post that describes one shows it as a coloured line with three stops, in the lists and above the text.

- `stops` names the three stops, in a few words each.
- `line` is the colour: `teal`, `blue`, `violet`, `crimson` or `orange`.

Leave both fields out of a post that describes no route, such as an announcement.

## 2. Check the preview

1. Open a pull request from your branch into `main`.
2. Wait for two checks to turn green: **Build and test** and **Cloudflare Pages**. When one fails, open its details. The message names the file and what to correct.
3. Open the **Branch Preview URL** in the comment that Cloudflare adds to the pull request.
4. Read the post in all three languages, on a computer and on a phone. Look at the pictures, the links, the route and the blog list.

A preview stays out of search engines, and everyone who has the address can open it. Put in only what may be public.

## 3. Publish

1. Ask the person responsible for the content to approve the pull request.
2. Merge it. The official website updates within a few minutes.
3. Open the post at `https://www.mailtrigger.net/blog/<slug>/` and find it in the [blog list](https://www.mailtrigger.net/blog/).

## Change or withdraw a post

Both follow the same steps: a branch, a pull request, a preview and a merge.

- **To change a post**, edit the two language files.
- **To withdraw a post**, set `status: review` in both files. It leaves the website and stays in the project.

## Rules to keep

- **The slug and the file name stay as they are once a post is published.** Readers have saved the address, and other posts link to the file. Posts from the earlier blog also carry a `legacy` field, which leads their old address to the current page.
- **An approved text is changed only at its author's request.** Fields such as `featured` and `stops` can change without touching the text.
- **Edit Traditional Chinese for both Chinese versions.** The Simplified Chinese files are rebuilt every time.

The [README](../README.md#rules-to-keep) lists the rules that apply to the whole website.

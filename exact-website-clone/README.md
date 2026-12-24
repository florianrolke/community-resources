# Exact website clone

Copy your own website's page into one editable HTML file. Then Claude Code can try new copy, a new section or a new
design on it without touching the live site.

`clone_website.py` asks Firecrawl for the page and saves the HTML, the brand colors and a screenshot. An optional second
script puts the result on a preview address on your own server.

## Responsible use

Clone only a site you own or have written permission to copy. A copy of someone else's logo, text and design on your
domain can be copyright or trademark infringement and can be mistaken for the real company. Keep previews private
(password or noindex), never collect form data on them, and take one down when asked.

## First use in ten minutes

You need Python 3.10 or newer and a [Firecrawl](https://firecrawl.dev) key.

```bash
git clone https://github.com/florianrolke/community-resources.git
cd community-resources/exact-website-clone
pip install firecrawl-py python-dotenv requests
```

Copy `.env.example` to `.env` and fill in `FIRECRAWL_API_KEY`. Leave the rest empty for now.

```bash
python -X utf8 execution/clone_website.py --url "https://YOUR-OWN-SITE.com" --slug my-site
```

Open `.tmp/clones/my-site/index.html` in your browser. Nothing was put online.

Now say to Claude Code: "Take `.tmp/clones/my-site/index.html`, keep the header, and write three new sections below it."

## A useful order for the sections below the header

1. One sentence about the reader's situation
2. Three or four numbers you can prove
3. Before and after
4. A quote from a client who agreed to it
5. A small calculator with the reader's own numbers
6. One clear next step

## Put it on a preview address (optional, not a ten-minute job)

You need a GitHub repository for the pages, a server with [Coolify](https://coolify.io) and a domain at Cloudflare.

1. Put `Dockerfile` and `nginx.conf` into the root of your deploy repository. In `nginx.conf`, replace `yourdomain` with
   your domain. The repository also needs the folders `sites/` and `landing/` and an `index.html`.
2. Create an app in Coolify that builds this repository.
3. Fill in the deploy part of `.env` (see the table).
4. Run `python execution/deploy_redesign.py --setup-dns` once.
5. Deploy: `python execution/deploy_redesign.py --slug my-site --html-file .tmp/clones/my-site/index.html`

The page is then at `https://my-site.preview.yourdomain.com`. The address is public: add a password or a noindex tag.

| Setting in `.env` | What it is |
|---|---|
| `FIRECRAWL_API_KEY` | reads the page |
| `DEPLOY_GITHUB_REPO` | your deploy repository, as `your-name/your-deploy-repo` |
| `GITHUB_TOKEN` | may write to that repository |
| `COOLIFY_API_URL`, `COOLIFY_API_TOKEN`, `COOLIFY_APP_UUID` | your Coolify server and app |
| `SERVER_IP` | the address of your server |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ZONE_ID` | create the address |
| `PREVIEW_DOMAIN`, `LANDING_DOMAIN` | your preview and landing page domains |

## Scripts

| Script | What it does |
|---|---|
| `execution/clone_website.py` | saves a page to `.tmp/clones/<slug>/` |
| `execution/deploy_redesign.py` | puts a page on your preview address |
| `execution/deploy_static_site.py` | the same for one file and one full domain |
| `execution/animate_static_page.py`, `animate_hero_image.py`, `generate_hero_video.py` | add motion; some need extra keys |
| `execution/inject_widget.py` | adds your chat widget |

## What it costs

Firecrawl charges per page read; see its price page. The deploy scripts are free, your server and domain are not.

## Limits

- Pages that load everything with JavaScript, need a login or block readers may come out incomplete.
- Forms, carts and search on the copy do not work.
- Pictures are loaded from the original address. Copy them into your page before you put it online.

## License

MIT, like the rest of this repository.

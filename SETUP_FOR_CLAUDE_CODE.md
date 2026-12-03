# One-time setup: publish this site to GitHub Pages

Instructions for Claude Code running in a terminal on Tamara's computer.
Work through the steps in order. Stop and ask Tamara before any step marked **ASK FIRST**.

Target repository: https://github.com/Hacking-Founders/HackingFounders
Old site (WordPress, still live): https://www.hackingfounders.com

## 1. Check the tools

- `python3 --version` (3.9 or newer) and `git --version` must work.
- `gh auth status` tells you if the GitHub CLI is installed and signed in. It is optional but makes steps 6 and 7 easier.
- Confirm you can reach the repo: `git ls-remote https://github.com/Hacking-Founders/HackingFounders.git`.
  If this fails with "not found" or asks for a login, tell Tamara her GitHub account needs write access to the Hacking-Founders organisation and stop.

## 2. Install the build tools

From this folder:

```
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Copy the images from the WordPress site

```
python3 fetch_media.py
```

It downloads the 29 files listed in `media-manifest.txt` into `uploads/`. It must end with `failed 0`.
If any fail, run it again (it skips what it already has). If the same files keep failing, list them for Tamara and continue; the site still builds, those images will just be missing.

## 4. Build and check locally

```
python3 build.py --strict
```

It must print `Built 14 episodes + home + terms` with no WARNING lines.
Then run `python3 build.py --serve`, open http://localhost:8000 and compare it side by side with https://www.hackingfounders.com:
home page sections, the episode carousel, the supporter cards (they flip on hover), and one episode page.
Stop the preview with Ctrl+C when done.

## 5. Push to GitHub

```
git init -b main
git add .
git commit -m "Static rebuild of hackingfounders.com for GitHub Pages"
git remote add origin https://github.com/Hacking-Founders/HackingFounders.git
git push -u origin main
```

If the push is rejected because the repo already has commits (for example a README made on github.com):
run `git pull --rebase origin main`, fix any conflict by keeping this folder's files, and push again.
**ASK FIRST** before any `--force` push.

Make sure `uploads/` was committed (`git ls-files uploads | wc -l` should print 29).

## 6. Turn on GitHub Pages

The site is built by the workflow in `.github/workflows/deploy.yml`, so Pages must use "GitHub Actions" as its source.

With the GitHub CLI:

```
gh api -X POST repos/Hacking-Founders/HackingFounders/pages -f build_type=workflow
```

(If it answers that Pages already exists, run the same command with `-X PUT`.)

Without the CLI, ask Tamara to open the repo on github.com, go to **Settings > Pages**, and under **Build and deployment > Source** choose **GitHub Actions**.

Note: GitHub Pages on a free organisation plan only works for **public** repositories.
If the repo is private and Pages is not offered, tell Tamara; she can make the repo public (nothing secret is in it) or upgrade the plan.

## 7. Run the deploy and check it

```
gh workflow run deploy.yml      # only needed if the push in step 5 happened before Pages was on
gh run watch
```

Or watch the **Actions** tab on github.com. When it is green, the preview is at:
https://hacking-founders.github.io/HackingFounders/

Check on the preview:
- home page images, carousel arrows and dots, supporter cards, icons
- the episode with the rocket emoji in its address opens (search the home carousel for "From Humble Beginnings")
- `/terms-and-conditions/` opens
- a made-up address shows the "Page not found" page

If an action version in `deploy.yml` is reported as deprecated, update it to the version GitHub suggests and push again.

Give Tamara the preview link and stop here. The steps below change the live site.

## 8. Contact form key (Tamara does this, about 2 minutes)

1. Go to https://web3forms.com, enter hackingfounders@gmail.com, and copy the access key from the email.
2. Paste it into `site.yml` at `web3forms_access_key: "..."`.
3. Commit and push. Then send a test message from the preview and confirm it arrives.

Until the key is added the form still works: it opens the visitor's own email app addressed to hackingfounders@gmail.com.

## 9. Switch the domain (**ASK FIRST**, do only when Tamara says go)

1. On github.com: **Settings > Pages > Custom domain**, enter `www.hackingfounders.com`, save.
2. At the domain's DNS provider, change only these records:
   - `www` : CNAME to `hacking-founders.github.io`
   - root domain `hackingfounders.com` : four A records
     `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
     (double-check these against GitHub's "Managing a custom domain" docs on the day).
   - Do **not** touch MX, TXT or other email records, and do not change the `roulette` subdomain.
   - Do not move the domain's nameservers.
3. Wait for GitHub to show the DNS check as successful, then tick **Enforce HTTPS**.
4. Recommended: verify the domain under the organisation's **Settings > Pages** so nobody else can claim it.
5. Keep the WordPress hosting and a full backup for a few weeks before cancelling it.

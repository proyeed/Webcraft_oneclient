# GH1: proyeed/Webcraft_oneclient set to private

Date: 2026-12-27, about 3:28-3:29 PM PST.

## Signed-in account
Kiro's browser (JJ's Chrome profile) was signed in to GitHub as **proyeed**, the repo owner (checked in the user menu). The Settings tab was available. No password, sudo, 2FA or sign-in prompt appeared, and nothing was typed.

## What changed
Settings > General > Danger Zone > Change visibility > Change to private > "I want to make this repository private" > "I have read and understand these effects" > "Make this repository private". GitHub showed the lock icon next to the repo name afterwards. This GitHub flow did not ask for the repo name to be typed.

Name (Webcraft_oneclient), files (main at 4087bdb67a9c9b0b4dcdf9b31fbf3961aa75fd2f) and collaborators were not touched.

Side effect from GitHub's free plan: Wikis are now off ("Upgrade or make this repository public to enable Wikis") and "Allow auto-merge" is greyed out. The repo had no wiki content in use for this project.

## Before / after (anonymous API, no sign-in)
- Before, 3:28:01 PM: `GET https://api.github.com/repos/proyeed/Webcraft_oneclient` -> 200, `private=False visibility=public`.
- Right after the click (3:28:52 PM) the API still returned the cached public answer; 20 s later it returned **HTTP 404**, and again 404 at 3:29:33 PM.
- `git ls-remote https://github.com/proyeed/Webcraft_oneclient` with git's saved credential still works: `4087bdb... HEAD` and `refs/heads/main`.

## Browser
Only the tab Kiro opened was closed. No Chrome process or window was ended.

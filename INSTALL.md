# Install the Moonlit Archive

Copy the contents of this folder into your GitHub profile repository (Miqu3lla/Miqu3lla).
Keep the folder structure: README.md, assets/, scripts/, and .github/workflows/.

1. Back up your old README.md and banner.svg if desired.
2. Commit and push the new files to your profile repository's default branch.
3. Open the repository's Actions tab and manually run **Refresh Astral Ledger**.
4. The generated SVGs initially display an explicit waiting state, then show the public GitHub data when the action succeeds. The workflow also runs once a day.

The workflow uses the repo's built-in GitHub token initially. It needs permission to commit to the default branch. If token permissions prevent GraphQL reads, you may configure an appropriate read-capable GitHub token as a repository Actions secret called PROFILE_STATS_TOKEN. Never paste a token into the README or source code. If branch protection prevents direct commits, allow the workflow to write via an approved mechanism or adjust the workflow to use a permitted target branch.

The stats reference the trailing 365 UTC calendar dates and public repositories owned by miqu3lla. The current streak allows today to be empty if yesterday had activity. The longest streak is within the same window, not all-time. Contribution visibility depends on the API token and GitHub's privacy settings. Repo stars include stars received on owned public repositories. Private activity is not guaranteed. No fictional values are used. The existing third-party live panels are retained inside a collapsible section while the custom stats refresh independently; their availability is controlled by their respective providers.

Artwork is original, procedural SVG with inline SMIL animation (no scripts or external assets). Some GitHub clients or proxies may reduce or omit animation; the static artwork remains visible. Run python scripts/build_art.py to regenerate the static theme assets. Run python scripts/update_stats.py --placeholder only to intentionally reset the stats to their initial waiting state; otherwise run with a GitHub API token in GH_TOKEN to generate real stats.

The lowercase/uppercase account spelling follows the provided README: miqu3lla. No changes have been pushed to GitHub.

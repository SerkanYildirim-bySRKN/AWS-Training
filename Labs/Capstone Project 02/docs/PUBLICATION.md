# Publish to the AWS-Training repository

This archive is deliberately rooted at `Labs/Capstone Project 02/`, not at a new repository. No root README replacement or GitHub push is included. Review all source and media before publication, including synthetic document IDs. Live console URLs and email token links have been removed from public-facing evidence where identified; publication review is still required.

1. Extract the ZIP into a temporary directory, not directly over the repository.
2. In your local AWS-Training clone, verify remote and clean worktree. Check that `Labs/Capstone Project 02` is new or back up/review any existing contents. Copy only this folder.

Example PowerShell (adjust paths):

```powershell
$repo = "C:\path\to\AWS-Training"
$unpacked = "C:\path\to\extracted-package"
$target = Join-Path $repo "Labs\Capstone Project 02"
if (Test-Path $target) { throw "Review existing Capstone 02 before replacing anything." }
Copy-Item -Recurse (Join-Path $unpacked "Labs\Capstone Project 02") $target
Set-Location $repo
git status --short
git add -- "Labs/Capstone Project 02"
git diff --cached --stat
git diff --cached --name-only
git commit -m "Add Capstone 02 DocFlow Enterprise"
git push
```

Run `git push` only after reviewing the staged subtree. GitHub's normal file browser shows Markdown and screenshots; links to MP4 files permit viewing/downloading. The interactive architecture explorer is an HTML file and requires GitHub Pages or a local browser (open architecture/index.html). The Pages URL in README is conditional upon repository Pages configuration.

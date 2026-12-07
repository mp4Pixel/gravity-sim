# Git & GitHub — Personal Reference Notes

My setup log and command cheat sheet, built while making the `gravity-sim` project.

**Environment:** Windows 11 · PowerShell 5.1 · Python 3.12 · Git for Windows · GitHub CLI

---

## Table of Contents

1. [Installing the tools](#1-installing-the-tools)
2. [Problems I hit and how I fixed them](#2-problems-i-hit-and-how-i-fixed-them)
3. [One-time Git configuration](#3-one-time-git-configuration)
4. [Creating the project](#4-creating-the-project)
5. [Connecting to GitHub](#5-connecting-to-github)
6. [Daily workflow](#6-daily-workflow)
7. [Command reference](#7-command-reference)
8. [Glossary](#8-glossary)

---

## 1. Installing the tools

### Installing winget (Windows package manager)

winget comes with Windows via the **App Installer** package.

| Source | Link |
|---|---|
| Microsoft Store | https://apps.microsoft.com/detail/9nblggh4nns1 |
| Direct download | https://aka.ms/getwinget |
| GitHub releases | https://github.com/microsoft/winget-cli/releases/latest |

Check whether it's installed:
```powershell
winget --version
Get-AppxPackage Microsoft.DesktopAppInstaller    # shows the package details
```

### Installing Git, GitHub CLI and Python

```powershell
winget install --id Git.Git -e
winget install --id GitHub.cli -e
winget install --id Python.Python.3.12 -e
```

| Flag | Meaning |
|---|---|
| `--id` | Exact package ID, instead of searching by name |
| `-e` | `--exact`, don't match similar names |

**Close and reopen the terminal** afterwards, because PATH changes only apply to new windows.

### Manual downloads (no winget needed)

| Tool | Link |
|---|---|
| Git for Windows | https://git-scm.com/download/win |
| GitHub CLI | https://cli.github.com |
| Python | https://python.org/downloads |

### Verifying

```powershell
git --version
gh --version
python --version
py --version          # Windows Python launcher, works even if `python` doesn't
```

---

## 2. Problems I hit and how I fixed them

### `winget` not recognised, even though it was installed

**Cause:** `%LOCALAPPDATA%\Microsoft\WindowsApps` wasn't on my user PATH. My PATH pointed at a *different* user's folder (`C:\Users\Setup Game\...`).

**Diagnosis:**
```powershell
Test-Path "$env:LOCALAPPDATA\Microsoft\WindowsApps\winget.exe"   # True = installed
& "$env:LOCALAPPDATA\Microsoft\WindowsApps\winget.exe" --version # works = PATH problem
$env:Path -split ';' | Select-String WindowsApps                  # check PATH entries
```

**Fix — add it permanently to the user PATH:**
```powershell
$dir = "$env:LOCALAPPDATA\Microsoft\WindowsApps"
$old = [Environment]::GetEnvironmentVariable("Path", "User")
[Environment]::SetEnvironmentVariable("Path", "$old;$dir", "User")
$env:Path += ";$dir"      # also apply to the current window
winget --version
```

**Other things to try if that isn't enough:**
```powershell
# re-register the package
Add-AppxPackage -RegisterByFamilyName -MainPackage Microsoft.DesktopAppInstaller_8wekyb3d8bbwe

# official repair module
Install-Module -Name Microsoft.WinGet.Client -Force -Repository PSGallery
Repair-WinGetPackageManager
```
Also check **Settings → Apps → Advanced app settings → App execution aliases** and make sure `winget.exe` is **On**.

### winget downloads were very slow

**Fix:** adjusted **Settings → Windows Update → Advanced options → Delivery Optimization**. Recent winget versions route downloads through Delivery Optimization, so its settings do affect speed.

### PowerShell blocked the venv activation script

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### VS Code interpreter broke after clicking the popup

Press **Ctrl+Shift+P** → **Python: Select Interpreter** → choose `.venv`.
The saved setting lives in `.vscode/settings.json` as `"python.defaultInterpreterPath"`, and the whole `.vscode` folder can be deleted since it's gitignored.

---

## 3. One-time Git configuration

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
git config --global core.editor "code --wait"
```

| Command | What it does |
|---|---|
| `user.name` / `user.email` | Stamped onto every commit you make |
| `init.defaultBranch main` | New repos start on `main` instead of `master` |
| `core.editor "code --wait"` | Use VS Code for commit messages and interactive rebase |

Viewing and editing config:
```powershell
git config --list --show-origin     # every setting and which file it came from
git config --global --edit          # open the global config file
git config user.email               # read one value
```

**Scopes:** `--system` (whole machine) → `--global` (your user) → `--local` (one repo). The most specific wins.

### Handy aliases
```powershell
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --global alias.st "status -sb"
```
Then just run `git lg` and `git st`.

### Logging into GitHub CLI
```powershell
gh auth login       # GitHub.com → HTTPS → login with a browser
gh auth status      # check who you're logged in as
```

---

## 4. Creating the project

```powershell
mkdir gravity-sim
cd gravity-sim
git init                      # creates the hidden .git folder = a new repo
python -m venv .venv          # virtual environment for this project's packages
.venv\Scripts\Activate.ps1    # PowerShell
# source .venv/Scripts/activate   (Git Bash)
# .venv\Scripts\activate.bat      (CMD)

pip install numpy matplotlib pytest
pip freeze > requirements.txt
```

### `.gitignore` — create it **before** the first commit

```gitignore
.venv/
__pycache__/
*.pyc
.pytest_cache/
*.egg-info/
.idea/
.vscode/
```

Rules:
- Each line is a pattern of files Git should ignore.
- `.gitignore` only affects **untracked** files. Something already committed keeps being tracked.
- To untrack something you committed by mistake:
  ```powershell
  git rm -r --cached .venv
  git commit -m "Stop tracking .venv"
  ```

### First commit

```powershell
git status                    # see what's changed/untracked
git add .gitignore requirements.txt
git commit -m "Initial project setup"
git log --oneline
```

---

## 5. Connecting to GitHub

### Option A: with GitHub CLI (one command)

```powershell
gh repo create gravity-sim --public --source=. --remote=origin --push
```

| Flag | Meaning |
|---|---|
| `gh repo create NAME` | Creates an empty repo on GitHub under your account |
| `--public` / `--private` | Visibility |
| `--source=.` | Use the local repo in the current folder |
| `--remote=origin` | Name the connection `origin` (the usual convention) |
| `--push` | Upload the existing commits immediately |

Requirements: you must be inside the project folder, have at least one commit, and be logged in.

### Option B: manually through the website

1. Go to https://github.com/new
2. Name it, choose **Private** or **Public**.
3. **Leave every checkbox unchecked** — no README, no .gitignore, no license. Adding files there creates a separate history that clashes with your local commits.
4. Create the repo, then:

```powershell
git remote add origin https://github.com/USERNAME/gravity-sim.git
git push -u origin main
```

| Part | Meaning |
|---|---|
| `git remote add origin <url>` | Save the URL under the nickname `origin` |
| `git push -u origin main` | Upload `main`; `-u` links local `main` to `origin/main` so later you can just type `git push` |

**Authentication (HTTPS):** GitHub doesn't accept account passwords in the terminal. Git for Windows ships with **Git Credential Manager**, so the first push opens a browser login and then stores a token for you.

### Option C: SSH instead of HTTPS

```powershell
ssh-keygen -t ed25519 -C "you@example.com"             # make a key pair (Enter for defaults)
Get-Content $HOME\.ssh\id_ed25519.pub | Set-Clipboard  # copy the PUBLIC key
# paste it at GitHub → Settings → SSH and GPG keys → New SSH key
ssh -T git@github.com                                   # test it
git remote add origin git@github.com:USERNAME/gravity-sim.git
git push -u origin main
```
Never share the file *without* `.pub` — that's the private key.

### Checking and changing remotes

```powershell
git remote -v                           # list remotes + URLs
git remote add <name> <url>             # add one
git remote set-url origin <new-url>     # switch between HTTPS and SSH
git remote rename origin upstream       # rename
git remote remove origin                # disconnect
git branch -vv                          # show which remote branch each local branch tracks
git branch -M main                      # rename current branch (e.g. master → main)
gh repo view --web                      # open the repo in a browser
```

---

## 6. Daily workflow

```powershell
git pull                                  # get the latest changes
git switch -c feature/my-thing            # new branch for the work
# ...edit files...
git status                                # what changed
git diff                                  # review it
git add src/gravity/body.py               # stage specific files
git commit -m "Add something"             # save a snapshot
git push -u origin feature/my-thing       # upload the branch
gh pr create --fill                       # open a pull request
gh pr merge --squash --delete-branch      # merge it
git switch main
git pull                                  # bring main up to date locally
```

**Habits**
- Small commits, one logical change each.
- Imperative commit messages: "Add", "Fix", "Refactor" — not "Added" or "fixing stuff".
- Run `git status` and `git diff` before every commit.
- Don't work directly on `main` once the project is going.
- Never commit secrets, tokens, or virtual environments.

---

## 7. Command reference

### The three areas
```
Working directory  →  Staging area (index)  →  Repository (commits)
                 git add                 git commit
```

### Setup & info
| Command | What it does |
|---|---|
| `git init` | Turn the current folder into a Git repo |
| `git clone <url>` | Download an existing repo |
| `git clone <url> <folder>` | Clone into a specific folder name |
| `git status` | Show changed, staged and untracked files |
| `git status -sb` | Short, compact version |
| `git help <command>` | Full documentation for a command |

### Staging & committing
| Command | What it does |
|---|---|
| `git add <file>` | Stage one file |
| `git add .` | Stage everything in the current folder |
| `git add -A` | Stage everything in the repo, including deletions |
| `git add -p` | Interactively stage **parts** of a file, chunk by chunk |
| `git add -u` | Stage only files that are already tracked |
| `git commit -m "msg"` | Commit the staged changes |
| `git commit -am "msg"` | Stage tracked files **and** commit in one step |
| `git commit --amend` | Rewrite the last commit (message or contents) |
| `git commit --amend --no-edit` | Add staged changes to the last commit, keep the message |
| `git rm <file>` | Delete a file and stage the deletion |
| `git rm --cached <file>` | Stop tracking a file but keep it on disk |
| `git mv <old> <new>` | Rename/move a file and stage it |

### Looking at changes
| Command | What it does |
|---|---|
| `git diff` | Unstaged changes (working dir vs staging) |
| `git diff --staged` | Staged changes (what the next commit will contain) |
| `git diff HEAD` | Everything since the last commit |
| `git diff main..feature` | Difference between two branches |
| `git diff <hash1> <hash2>` | Difference between two commits |
| `git show <hash>` | Full details and diff of one commit |
| `git show HEAD~2` | Two commits before the current one |

### History
| Command | What it does |
|---|---|
| `git log` | Full commit history |
| `git log --oneline` | One line per commit |
| `git log --oneline --graph --decorate --all` | Visual branch graph of everything |
| `git log -p` | History with the diffs included |
| `git log -n 5` | Last 5 commits |
| `git log --author="Name"` | Filter by author |
| `git log --since="2 weeks ago"` | Filter by date |
| `git log -S "def gravity"` | Find commits that added/removed a string |
| `git log -- <file>` | History of one file |
| `git blame <file>` | Who last changed each line, and in which commit |
| `git shortlog -sn` | Commit count per author |
| `git reflog` | **Every** HEAD movement — your safety net for recovering "lost" commits |

### Undoing things
| Command | What it does |
|---|---|
| `git restore <file>` | Discard unstaged changes to a file |
| `git restore --staged <file>` | Unstage, keeping the edits |
| `git restore --source=HEAD~2 <file>` | Restore a file as it was 2 commits ago |
| `git checkout -- <file>` | Old syntax for discarding changes |
| `git revert <hash>` | Create a **new** commit that undoes an old one — safe for shared history |
| `git reset --soft HEAD~1` | Undo the last commit, keep the changes **staged** |
| `git reset --mixed HEAD~1` | Undo the last commit, keep changes **unstaged** (the default) |
| `git reset --hard HEAD~1` | Undo the last commit and **destroy** the changes ⚠️ |
| `git clean -n` | Preview which untracked files would be deleted |
| `git clean -fd` | Actually delete untracked files and folders ⚠️ |

> **Rule of thumb:** `revert` for commits that are already pushed, `reset` only for local commits.
> Deleted a commit by accident? `git reflog`, find the hash, then `git reset --hard <hash>`.

### Branching
| Command | What it does |
|---|---|
| `git branch` | List local branches |
| `git branch -a` | List local **and** remote branches |
| `git branch -vv` | Branches with their tracking info and last commit |
| `git branch <name>` | Create a branch without switching to it |
| `git switch <name>` | Switch to a branch |
| `git switch -c <name>` | Create **and** switch |
| `git switch -` | Switch back to the previous branch |
| `git checkout <name>` | Older command that does both switch and restore |
| `git branch -d <name>` | Delete a merged branch |
| `git branch -D <name>` | Force-delete an unmerged branch ⚠️ |
| `git branch -m <new>` | Rename the current branch |

### Merging & rebasing
| Command | What it does |
|---|---|
| `git merge <branch>` | Merge a branch into the current one |
| `git merge --no-ff <branch>` | Always create a merge commit, preserving branch history |
| `git merge --squash <branch>` | Combine all its commits into one set of staged changes |
| `git merge --abort` | Cancel a merge that hit conflicts |
| `git rebase main` | Replay your branch's commits on top of `main` |
| `git rebase -i HEAD~4` | Interactive: squash, reword, reorder or drop the last 4 commits |
| `git rebase --continue` | Carry on after resolving a conflict |
| `git rebase --abort` | Cancel the rebase |
| `git cherry-pick <hash>` | Copy a single commit onto the current branch |

> **Never rebase commits that other people have already pulled.** Rebasing rewrites history.

**Resolving a conflict:**
1. `git status` shows the conflicted files.
2. Open them and look for `<<<<<<<`, `=======`, `>>>>>>>`.
3. Edit until the file is correct and remove the markers.
4. `git add <file>` then `git commit` (or `git rebase --continue`).

### Stashing (park work temporarily)
| Command | What it does |
|---|---|
| `git stash` | Shelve your uncommitted changes and clean the working dir |
| `git stash push -m "wip: energy calc"` | Stash with a label |
| `git stash -u` | Include untracked files |
| `git stash list` | Show all stashes |
| `git stash pop` | Re-apply the newest stash and remove it from the list |
| `git stash apply stash@{1}` | Re-apply a specific stash, keeping it in the list |
| `git stash drop stash@{0}` | Delete one stash |
| `git stash clear` | Delete them all ⚠️ |

### Remotes
| Command | What it does |
|---|---|
| `git remote -v` | List remotes |
| `git fetch` | Download remote changes **without** merging |
| `git fetch --prune` | Also delete local refs to branches deleted on the remote |
| `git pull` | `fetch` + `merge` |
| `git pull --rebase` | `fetch` + `rebase`, giving a linear history |
| `git push` | Upload commits on the current branch |
| `git push -u origin <branch>` | Upload and set the upstream link |
| `git push --tags` | Upload tags |
| `git push origin --delete <branch>` | Delete a branch on the remote |
| `git push --force-with-lease` | Force push, but abort if someone else pushed first ⚠️ |

### Tags & releases
| Command | What it does |
|---|---|
| `git tag` | List tags |
| `git tag v0.1.0` | Lightweight tag on the current commit |
| `git tag -a v0.2.0 -m "message"` | Annotated tag (stores author, date, message) |
| `git tag -a v0.1.0 <hash>` | Tag an older commit |
| `git show v0.1.0` | Show what a tag points at |
| `git tag -d v0.1.0` | Delete a local tag |
| `git push origin v0.1.0` | Push one tag |
| `gh release create v0.1.0 --generate-notes` | Create a GitHub release with auto notes |

### Debugging
| Command | What it does |
|---|---|
| `git bisect start` | Begin a binary search for the commit that introduced a bug |
| `git bisect bad` | Mark the current commit as broken |
| `git bisect good <hash>` | Mark a known-working commit |
| `git bisect run pytest` | Let Git run your tests automatically until it finds the culprit |
| `git bisect reset` | Finish and return to where you were |
| `git grep "pattern"` | Search the tracked files |
| `git fsck` | Check the repo for corruption / dangling objects |
| `git gc` | Garbage-collect and compress the repo |

### Advanced
| Command | What it does |
|---|---|
| `git worktree add ../hotfix-dir hotfix` | Check out another branch into a second folder at the same time |
| `git worktree list` | List worktrees |
| `git submodule add <url> <path>` | Embed another repo inside this one |
| `git submodule update --init --recursive` | Fetch submodule contents after cloning |
| `git archive -o out.zip HEAD` | Export the project as a zip without the `.git` folder |
| `git bundle create repo.bundle --all` | Pack the whole repo into one transferable file |

### GitHub CLI
| Command | What it does |
|---|---|
| `gh auth login` / `gh auth status` | Log in / check login |
| `gh repo create` | Create a repo |
| `gh repo clone <owner>/<repo>` | Clone |
| `gh repo view --web` | Open the repo in a browser |
| `gh repo fork` | Fork someone else's repo |
| `gh repo edit --visibility private --accept-visibility-change-consequences` | Change visibility |
| `gh issue create` | Open an issue |
| `gh issue list` | List issues |
| `gh pr create --fill` | Open a PR using the commit messages |
| `gh pr list` | List open PRs |
| `gh pr checkout <number>` | Check out a PR locally to test it |
| `gh pr diff <number>` | View a PR's changes |
| `gh pr merge <number> --squash --delete-branch` | Merge and tidy up |
| `gh run list` / `gh run watch` | Watch GitHub Actions workflows |

---

## 8. Glossary

| Term | Meaning |
|---|---|
| **Repository (repo)** | A project folder tracked by Git, plus its hidden `.git` database |
| **Commit** | A snapshot of the project at a point in time, with a message and a unique hash |
| **Hash / SHA** | The commit's ID, e.g. `a3f9c21`. The first 7 characters are usually enough |
| **HEAD** | A pointer to where you currently are, normally the tip of the current branch |
| **`HEAD~1`** | One commit before HEAD. `HEAD~3` is three before |
| **Working directory** | The actual files you edit |
| **Staging area / index** | The waiting room for changes you've `git add`-ed |
| **Branch** | A movable pointer to a commit, used to develop in parallel |
| **`main`** | The default primary branch (formerly `master`) |
| **Remote** | A copy of the repo hosted elsewhere, usually nicknamed `origin` |
| **`origin`** | Conventional name for the remote you cloned from or pushed to |
| **Upstream** | The remote branch your local branch tracks |
| **Fast-forward** | A merge where the branch pointer just slides forward, with no merge commit needed |
| **Merge commit** | A commit with two parents, created when histories diverged |
| **Conflict** | Two branches changed the same lines, so Git needs you to decide |
| **Pull request (PR)** | A GitHub request to merge one branch into another, with review and discussion |
| **Fork** | Your own copy of someone else's repo on GitHub |
| **Detached HEAD** | You checked out a commit directly rather than a branch, so new commits belong to no branch |
| **Tracked / untracked** | Whether Git already knows about a file |
| **`.gitignore`** | Lists patterns of files Git should ignore |

---

## Quick recovery cheat sheet

| "I want to..." | Command |
|---|---|
| Undo edits to a file | `git restore <file>` |
| Unstage a file | `git restore --staged <file>` |
| Fix my last commit message | `git commit --amend` |
| Undo my last commit but keep the work | `git reset --soft HEAD~1` |
| Undo a commit that's already pushed | `git revert <hash>` |
| Find a commit I "lost" | `git reflog` |
| Abandon a messy merge | `git merge --abort` |
| Save work without committing | `git stash` |
| See what I'm about to commit | `git diff --staged` |
| Find out who wrote a line | `git blame <file>` |
| Find the commit that broke things | `git bisect` |
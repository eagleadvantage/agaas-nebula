# The Orphan Snapshot Strategy

This strategy collapses the entire local history into a single clean commit for the remote, bypassing the timeout issue while preserving the local `.git/` history.

1. **Kill stuck processes:**
   ```bash
   pkill -f "git push"
   ```

2. **Create an orphan branch:**
   ```bash
   git checkout --orphan snapshot-temp
   ```

3. **Exclude large binary files:**
   Ensure large binary directories (like `mempalace-palace/`) are excluded. Even if they are in `.gitignore`, `git add -A` on an orphan branch might pick them up if they were tracked in the previous commit.
   ```bash
   git reset HEAD -- mempalace-palace/
   git rm -r --cached mempalace-palace/ 2>/dev/null
   ```

4. **Stage and commit:**
   ```bash
   git add -A
   git commit -m "Workspace snapshot (YYYY-MM-DD)"
   ```

5. **Push the snapshot:**
   ```bash
   git push origin snapshot-temp
   ```

6. **Merge to main (if successful):**
   ```bash
   git push origin snapshot-temp:main --force
   ```

7. **Clean up:**
   ```bash
   git push origin --delete snapshot-temp
   git checkout main
   git reset --hard snapshot-temp
   git branch -D snapshot-temp
   ```
   # If you were on a different branch originally, switch back to it
   ```

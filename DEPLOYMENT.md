# User-testing deployment

The shared source repository remains https://github.com/Rimcheb/Resume_reviewer.
This fork hosts the `deploy/user-testing` branch in Noah's Vercel project
`resume-reviewer-testing`, with a separate Neon Postgres database. New testers
create new accounts; existing Render/PythonAnywhere records have not been copied.

Initial code: current team main, Postgres support from #94, the reviewed upload
confirmation flow from #118, and the isolated parser modules/dependency versions
from Khalifa's #120. The parser keeps the Python dependency path so it can find
Vercel's packaged libraries, but receives no database/session credentials.
The blue design from #123 is integrated with current forms and ownership controls
in `fix/blue-ui-current-app`; required display names, field dropdowns, editing,
ratings, navigation logout and the upload review step are retained.
This deployment does not mean these PRs have been merged into the shared main.

## Updates

The `Sync team main for user testing` GitHub Actions workflow checks the shared
main branch about every 15 minutes (GitHub can delay scheduled runs). It merges
new commits into a candidate, runs tests, and checks the existing hosted schema
without modifying it. Only then does it push this deployment branch, which
triggers Vercel. Conflicts, failed tests or incompatible schema stop the update
and preserve the current branch. Review any required migration before retrying.
This check cannot prevent every runtime or build failure; check Vercel after updates.

Use Actions → Sync team main for user testing → Run workflow to check immediately.
Select `redeploy` to rebuild even without new team commits. Work on feature PRs
in the original repository; individual feature-branch pushes are not published.

The fork's default branch is `deploy/user-testing` so its scheduled workflow runs.
The team's main branch and repository settings remain managed by the team.

## Private settings

Vercel Production needs `DATABASE_URL`, `SECRET_KEY`, and `COOKIE_SECURE=true`.
GitHub's `DEPLOY_DATABASE_URL` secret is used only by the compatibility check.
Credentials are stored in service settings, never in committed files. The database
is initialized once with the existing Flask `init-db` command, outside deployments.
Do not rerun initialization as a reset or put it in a build command.

## Testing a release

Check `/health` and `/ready`, then register two fictional accounts. Submit a
resume from one, comment from the other, and rate the comment as the owner.
Check a PDF/DOCX import: review the extracted text before saving it. Trigger a
second deployment, log in again, and confirm the same discussion and rating remain.

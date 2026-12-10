# User-testing deployment

Public link: https://resume-reviewer-testing.vercel.app

The shared source is `Rimcheb/Resume_reviewer`. Noah's Vercel project builds
`Nomoo0603/Resume_reviewer`, branch `deploy/user-testing`, using Flask and persistent
Neon Postgres. This hosted app runs in combined mode. The separate web, feedback,
and database services remain the local Docker Compose setup (see DOCKER.md).

## Updating the site

The fork's default branch is `deploy/user-testing`. Its scheduled sync checks team
main about every 15 minutes; GitHub may delay scheduled runs. A manual run is
available in Actions under **Sync team main for user testing**.

The workflow merges reviewed main into a candidate, runs tests with a disposable
Postgres database, and checks the hosted schema without changing it. Merge
conflicts, failing tests, or an incompatible schema stop publication. A successful
push is followed by an availability and exact-commit check of the public site;
if Vercel does not serve that commit, the workflow fails instead of claiming the
release was verified. A verification failure after pushing does not undo the push.
Inspect Vercel before deciding whether to retry or roll back.

`redeploy` creates a rebuild commit after the checks pass. Feature branches and
unmerged team PRs do not enter the scheduled deployment. Database upgrades are
manual: first take a managed snapshot or dump, restore it separately, test the
upgrade on a copy, then apply the reviewed upgrade to the live database. Never
put `init-db` or schema upgrades into the automatic build.

## Private settings

Production uses `DATABASE_URL`, `SECRET_KEY`, and `COOKIE_SECURE=true` in Vercel.
The workflow uses GitHub's `DEPLOY_DATABASE_URL` secret for its read-only schema
check. Keep secrets out of Git and logs. Keep the production session key stable.
Use separate, branch-specific Preview settings for release candidates.

Vercel's system variables supply the build SHA. Check a deployment with:

```bash
python scripts/check_deployment.py https://resume-reviewer-testing.vercel.app --expected-commit FULL_DEPLOYMENT_COMMIT
```

Use the commit on the deployment branch, which may differ from the team main
commit because the fork retains its deployment workflow. `/version` returns
`unknown` if build metadata is missing; health alone does not prove freshness.

## Release checks and recovery

Before promoting a release, check two fictional accounts, login destination,
upload confirmation, peer feedback, ownership rules and rating persistence.
Observe the actual five-minute review timer. Rebuild and sign in again to check
that the same saved discussion remains. Record the tested commit and results.
These technical checks are separate from real user-testing sessions.

For recovery, keep the previous Vercel deployment and the pre-upgrade database
snapshot. Restore snapshots into a separate branch first. Do not replace the live
database with an older snapshot without accounting for newer user writes. An
application rollback and a database restore are separate operations.

The December update candidate reconciles team main `ca13d72` after the scheduled
merge conflicted. It also includes the version check proposed in team PR #153;
that PR still requires teammate review before merging into team main. The
production release is only complete after the candidate and public checks pass.

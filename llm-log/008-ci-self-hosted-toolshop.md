# Session 008 – Run Toolshop inside CI

- Date: 2026-12-06 (Asia/Jerusalem)
- Tool: Claude (Claude Sonnet 5.5), continuation of session 007
- Led to: the commit that adds this file

## Prompt 1 (unedited)

````text
go with A
````

("A" is the option offered after session 007: run Toolshop's published Docker images inside the CI job.)

## Outcome

- `ci/toolshop/`: compose file and nginx config based on the upstream production compose file. The API and UI images are pinned to tag 2.5. A stock nginx replaces the upstream web image, which is published for arm64 only.
- `scripts/start_toolshop.py`: generates throwaway credentials, starts the containers, seeds the database and waits until the API and web application answer.
- `ci/tests.yml`: updated workflow, to be copied by the owner into `.github/workflows/` (the assistant cannot write there). Toolshop starts while the dependencies install; the test job timeout goes from 3 to 4 minutes.
- README and test plan: CI tests a private copy, not the public site, and why.
- Not verified: Docker was not run. The YAML parses, and the start script's control flow was checked with a stand-in `docker` command. The first CI run has to confirm that the containers start, the tests pass and the pipeline stays within 5 minutes (the two job timeouts, 4 and 2 minutes, add up to more than 5).

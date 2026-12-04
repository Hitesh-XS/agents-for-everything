# Publishing releases and packages

This guide covers the one-time setup for publishing Agents for Everything to **PyPI** (Python) and **npm** (JavaScript), and how to cut a release.

## Packages

| Registry | Name | Folder | What it is |
|---|---|---|---|
| PyPI | `agents-for-everything` | `packages/core-python` | Core runtime: manifests, runner, safety, providers, exporters |
| PyPI | `agents-for-everything-cli` | `cli` | The `afe` command-line tool |
| npm | `@agents-for-everything/core` | `packages/core-typescript` | TypeScript runtime (built to `dist/` with `tsc`) |
| npm | `@agents-for-everything/adapters` | `packages/adapters` | Framework adapters (not published yet: only one TypeScript adapter so far) |

## One-time setup: PyPI (Trusted Publishing, no API tokens)

PyPI has no "reserve a name" button: a name belongs to whoever publishes it first. With Trusted Publishing, GitHub Actions publishes for you, so you never create or store an API token.

1. Create an account at <https://pypi.org/account/register/> and turn on two-factor authentication.
2. Go to <https://pypi.org/manage/account/publishing/> → **Add a new pending publisher** → **GitHub**, and fill in:

   | Field | Value |
   |---|---|
   | PyPI Project Name | `agents-for-everything` |
   | Owner | `rupeshbharambe24` |
   | Repository name | `agents-for-everything` |
   | Workflow name | `release.yml` |
   | Environment name | `pypi` |

3. Repeat step 2 with the project name `agents-for-everything-cli`.
4. On GitHub: **Settings → Environments → New environment** named `pypi`. (Optional: add yourself as a required reviewer so every publish waits for your click.)

A pending publisher does **not** reserve the name until the first upload succeeds, so cut the first release soon after.

## One-time setup: npm (Trusted Publishing, no API tokens)

Scoped names like `@agents-for-everything/core` belong to the npm **organization** `agents-for-everything`. Creating the organization claims every name under it, without publishing anything.

1. Create an account at <https://www.npmjs.com/signup> and turn on two-factor authentication.
2. Go to <https://www.npmjs.com/org/create>, enter `agents-for-everything`, and pick the **free** plan (unlimited public packages).
3. **Publish the first version yourself.** npm configures Trusted Publishing from a package's settings page, so the package must exist first. From the repository root:

   ```bash
   npm ci
   npm login
   npm publish -w @agents-for-everything/core --access public
   ```

   `prepack` cleans and rebuilds `dist/` automatically. npm asks for your two-factor code.
4. On npmjs.com, open the package → **Settings** → **Trusted Publisher** → **GitHub Actions**, and fill in (all fields are case-sensitive):

   | Field | Value |
   |---|---|
   | Organization or user | `rupeshbharambe24` |
   | Repository | `agents-for-everything` |
   | Workflow filename | `release.yml` |
   | Environment name | `npm` |

   A new trusted publisher must be used for a successful publish within **2 days**, or it expires. Cut the next release soon after setting it up.
5. Recommended: in the package's **Settings → Publishing access**, choose **Require two-factor authentication and disallow tokens**. Trusted Publishing keeps working, because it uses OIDC rather than a token.
6. Optional: on GitHub, **Settings → Environments → `npm`**, add yourself as a required reviewer so every npm publish waits for your click (like `pypi`).

From then on, each release tag publishes the npm package automatically, with provenance. If that version is already on npm, the job skips it.

## Cutting a release

```bash
git tag -a v0.1.0 -m "v0.1.0"
git push origin v0.1.0
```

The [`release.yml`](../../.github/workflows/release.yml) workflow then:

1. exports A2A cards and Agent Skills for every agent,
2. builds both Python packages,
3. creates a GitHub Release with the exports, catalog and packages attached,
4. publishes both packages to PyPI (only after the PyPI setup above),
5. publishes `@agents-for-everything/core` to npm (only after the npm setup above).

Use a hyphenated tag (for example `v0.2.0-rc.1`) for a pre-release. Before each new tag, bump `version` in `packages/core-python/pyproject.toml`, `cli/pyproject.toml` and `packages/core-typescript/package.json`: PyPI and npm both reject re-publishing an existing version.

## Troubleshooting

**`400 Non-user identities cannot create new projects`**: PyPI has no pending publisher for that package name, or the name differs from `name` in its `pyproject.toml`. Check the list at <https://pypi.org/manage/account/publishing/>, add or fix the publisher, then publish again. Already-uploaded files are skipped (`skip-existing: true`), so a re-run only uploads what is missing. Because PyPI never accepts the same version twice, any files that changed need a new version and tag.

## Check a build locally

```bash
uv build packages/core-python --out-dir /tmp/afe-dist
uv build cli --out-dir /tmp/afe-dist
uvx twine check /tmp/afe-dist/*

npm ci
npm pack -w @agents-for-everything/core --dry-run   # lists exactly what would be published
```

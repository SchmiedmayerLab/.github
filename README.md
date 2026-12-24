<!--

This source file is part of the Schmiedmayer Lab open-source organization

SPDX-FileCopyrightText: 2026 Schmiedmayer Lab and the project authors (see CONTRIBUTORS.md)

SPDX-License-Identifier: MIT

-->

# Schmiedmayer Lab

[![Build and Test](https://github.com/SchmiedmayerLab/.github/actions/workflows/self-standards.yml/badge.svg)](https://github.com/SchmiedmayerLab/.github/actions/workflows/self-standards.yml)
[![REUSE status](https://api.reuse.software/badge/github.com/SchmiedmayerLab/.github)](https://api.reuse.software/info/github.com/SchmiedmayerLab/.github)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/SchmiedmayerLab/.github/blob/main/LICENSE.md)

This repository provides default community health files, reusable GitHub Actions workflows, templates, and shared documentation for the Schmiedmayer Lab organization.

## GitHub Actions

This repository publishes reusable GitHub Actions workflows for common Schmiedmayer Lab project tasks.
Use them from another repository with `jobs.<job_id>.uses` and a version tag.
Each workflow documents its own inputs and secrets in its `workflow_call` block.

### Secrets and Repository Setup

Where a value belongs:

| Scope | When to use it |
|---|---|
| Organization secret | The value is the same everywhere. Restrict it to the repositories that need it. |
| Repository secret | The value differs per repository and is not tied to a deployment target. |
| Environment secret | The value differs per deployment target, or the deployment should require approval. |
| Repository or environment variable | Not sensitive: project identifiers, bundle identifiers, feature flags. |

Deployment credentials belong on an environment. It is the only scope that can withhold a value until
a reviewer approves the run, and the only one where staging and production can hold different values
under the same name. A job that calls a reusable workflow cannot set `environment:` itself, so those
workflows declare it on their own jobs.

Encode binary material as Base64 and give the secret a `_BASE64` suffix. Public repositories do not
need a Codecov token; private ones do.

#### Repository baseline

Applied by [`scripts/apply-repository-settings.sh`](scripts/apply-repository-settings.sh), which
audits and re-applies it. Run it after creating a repository.

| Setting | Value |
|---|---|
| Squash merge | the only merge method |
| Delete branch on merge | enabled |
| Wikis, Projects | disabled |
| Secret scanning and push protection | enabled on every public repository |
| Dependabot security updates | enabled |
| Dependabot version updates | grouped, weekly, via `.github/dependabot.yml` |
| Default workflow permissions | read |
| Required status checks | the four `Standards / …` contexts |

Because the default is read, a job starts with `contents: read` and `packages: read` and nothing
else. Declaring a `permissions:` block **replaces** that default rather than adding to it, so list
every scope the job needs. `repository-standards.yml` fails a pull request when a caller grants less
than the workflow it calls requires.

### Workflow Catalog

#### Repository Checks

| Workflow | Use |
|---|---|
| [`actionlint.yml`](#lint-github-actions-workflows) | Lint GitHub Actions workflow files with actionlint. |
| [`eslint.yml`](#run-eslint) | Run ESLint for JavaScript and TypeScript projects. |
| [`markdown-links.yml`](#check-markdown-links) | Check Markdown links. |
| [`periphery.yml`](#run-periphery) | Run Periphery to detect unused Swift declarations. |
| [`repository-standards.yml`](#check-repository-standards) | Check the organization repository baseline in one call. |
| [`reuse.yml`](#check-reuse-compliance) | Check REUSE license and copyright metadata. |
| [`swiftlint.yml`](#run-swiftlint) | Run SwiftLint for Swift style and quality checks. |

#### Swift and Apple Platforms

| Workflow | Use |
|---|---|
| [`coverage.yml`](#merge-and-upload-coverage) | Merge coverage artifacts and upload the result to Codecov. |
| [`docc-github-pages.yml`](#deploy-docc-documentation) | Build DocC documentation and deploy it to GitHub Pages. |
| [`swift-api-breaking-changes.yml`](#diagnose-swift-api-breaking-changes) | Diagnose Swift API breaking changes with package metadata detection. |
| [`swift-package-breaking-changes.yml`](#diagnose-swift-package-api-breaking-changes) | Diagnose Swift package API breaking changes with explicit product and platform inputs. |
| [`swift-package-ci.yml`](#swift-package-ci) | Run the standard Swift Package CI pipeline. |
| [`swift-package-setup.yml`](#set-up-swift-package) | Parse Swift package metadata for downstream workflows. |
| [`swift-package-static-analysis.yml`](#analyze-swift-package) | Run the standard static analysis checks for Swift packages. |
| [`swift-package-test.yml`](#test-swift-package) | Test a Swift package across the configured Apple and Linux matrices. |
| [`swift-test.yml`](#run-swift-tests) | Run SwiftPM tests and optionally export LCOV coverage. |
| [`xcodebuild.yml`](#build-and-test-with-xcodebuild) | Build and test Apple projects with xcodebuild. |
| [`xcodebuild-or-fastlane.yml`](#test-using-xcodebuild-or-run-fastlane) | Build, test, sign or deploy an Apple project through xcodebuild or a Fastlane lane. |
| [`firebase-emulators-exec.yml`](#run-command-with-firebase-emulator) | Run a trusted command through the Firebase Emulator. |
| [`xcode-deploy.yml`](#deploy-xcode-project) | Deploy Xcode projects with signing and file injection setup. |
| [`xcarchive.yml`](#build-xcarchive) | Build an XCArchive and upload it as an artifact. |
| [`xcframework.yml`](#build-xcframework) | Build an XCFramework from XCArchive artifacts. |
| [`xcframework-release.yml`](#release-xcframework) | Commit and release an XCFramework artifact. |

#### Android

| Workflow | Use |
|---|---|
| [`android.yml`](#android-build-test-and-analysis) | Run the standard Android pipeline: Detekt, unit tests, CodeQL, screenshot tests, and instrumented tests. |
| [`android-google-play.yml`](#android-google-play-deployment) | Sign an Android bundle and publish it to a Google Play track. |
| [`android-google-play-bootstrap.yml`](#android-google-play-bootstrap) | Build the first signed bundle needed to create the Play Console listing. |
| [`android-google-play-access.yml`](#android-google-play-access-check) | Verify that the Play service account can reach the application. |

#### Web, Node.js, and Firebase

| Workflow | Use |
|---|---|
| [`firebase-deploy.yml`](#deploy-firebase) | Deploy Firebase projects. |
| [`firebase-deploy-workload-identity.yml`](#deploy-firebase-with-workload-identity-federation) | Deploy Firebase projects without a service account key. |
| [`npm-pages.yml`](#build-and-deploy-npm-project-pages) | Build and deploy an npm or pnpm project to GitHub Pages. |
| [`npm-publish.yml`](#publish-npm-packages) | Safely publish a fixed-version npm package or workspace release from an npm or pnpm project. |
| [`npm-test-coverage.yml`](#test-npm-package-and-upload-coverage) | Test an npm or pnpm package and upload coverage to Codecov. |

The three npm workflows set up Node.js, the package manager, and dependencies through the shared [`setup-node-project`](actions/setup-node-project/action.yml) action, so every caller project must meet the [Node.js project requirements](#nodejs-project-requirements).

#### Containers

| Workflow | Use |
|---|---|
| [`docker-build-and-push.yml`](#build-and-push-docker-image) | Build and publish multi-architecture Docker images. |
| [`docker-compose-test.yml`](#test-docker-compose-stack) | Test a Docker Compose stack. |

#### Releases

| Workflow | Use |
|---|---|
| [`action-release-tag.yml`](#tag-action-release) | Maintain major and minor release tags for GitHub Actions repositories. |
| [`format-release-notes.yml`](#format-release-notes) | Format GitHub release notes. |

### Workflow Reference

#### Repository Checks

##### Lint GitHub Actions Workflows

[`actionlint.yml`](.github/workflows/actionlint.yml) installs actionlint and checks GitHub Actions workflow syntax.
Use it for repositories that maintain their own workflows.

```yml
jobs:
  actionlint:
    name: Lint GitHub Actions Workflows
    uses: SchmiedmayerLab/.github/.github/workflows/actionlint.yml@v0.5
    with:
      runs_on_labels: '["ubuntu-latest"]'
```

##### Run ESLint

[`eslint.yml`](.github/workflows/eslint.yml) installs Node.js dependencies, runs the repository lint command, annotates pull requests, and uploads the ESLint report.
Use it for JavaScript and TypeScript projects with `npm run lint:ci`.

```yml
jobs:
  eslint:
    name: Run ESLint
    uses: SchmiedmayerLab/.github/.github/workflows/eslint.yml@v0.5
```

##### Check Markdown Links

[`markdown-links.yml`](.github/workflows/markdown-links.yml) checks Markdown links with Linkspector.
Use it for documentation-heavy repositories. Findings appear as workflow annotations, not PR comments.
It uses Linkspector's latest `0.5.x` release and the runner's installed Google Chrome. GitHub-hosted
Ubuntu runners provide Chrome; custom runners must provide it with a working browser sandbox.

Linkspector browses anonymously, so in a **private** repository every link back into that repository
— badge targets, `blob/main/LICENSE.md` — answers 404 no matter what the file tree contains. The
workflow therefore adds an ignore pattern for the repository's own URL when the repository is
private, and leaves every other link checked.

External links that answer HTTP 408, 429, or 5xx are retried for about 150 seconds per run.
A 2xx answer resolves the finding, a 404 or other 4xx answer fails the check, and any other result
becomes an **unverified warning** that does not block a merge. The retry rules are documented in
[`check_links.py`](actions/markdown-links/check_links.py).

For sites that block the initial browser check, `globalping_hosts` enables a second check of
HTTP 403 results from those exact hosts. Linkspector still checks them first; this is not an
ignore list. The fallback uses [Globalping](https://globalping.io/) without an account or API key.
**Measurement URLs and results are public.** Opt in only hosts whose documentation paths may be
disclosed. HTTPS URLs with credentials, query strings, fragments, or nonstandard ports are never
submitted. Other hosts and error codes retain their original failure behavior.

The fallback asks two non-datacenter probes to GET the exact path. Two successful responses with
verified TLS resolve the finding; two 404/410 responses fail the check. Redirects, mixed responses,
blocked requests, API failures, and exhausted quotas remain **unverified warnings**. They do not
block a merge and must not be interpreted as successful verification. This verifies HTTP
reachability, not page contents or JavaScript-rendered content. The probes are community operated
and may share a network; they do not provide independent security attestations. Hosts that
challenge every non-browser client, such as sites behind a Cloudflare bot challenge, block the
probes too, so their links only ever yield unverified warnings.

At most ten unique URLs are submitted per run (two probes each); repeated references share one
result. The job summary lists outcomes and measurement links, and a seven-day artifact retains
the original Linkspector report and processed results. Checker failures and unreadable reports
fail the job. Leaving `globalping_hosts` empty preserves strict Linkspector results.

```yml
jobs:
  markdown-links:
    name: Check Markdown Links
    uses: SchmiedmayerLab/.github/.github/workflows/markdown-links.yml@v0.5
    permissions:
      contents: read
      pull-requests: read
    with:
      globalping_hosts: 'zenodo.org'
```

`repository-standards.yml` accepts and forwards the same optional input. Existing callers need
an updated shared-workflow release before enabling it. Self-repository references keep the
workflow and action at the same commit, independently of the caller's checkout.

`Link Check Regressions` runs on pull requests, pushes to `main`, and weekly. It exercises the
shared action against Zenodo, a valid local document, and a deliberately missing document.
A separate live fallback check requires the public URL to return successful
responses with verified TLS; unverified warnings fail this regression. Unit tests cover
retries, blocked probes, outages, malformed reports, and preservation of other link errors without
depending on external services. Reports are retained for seven days; no PR comments are posted.

##### Run Periphery

[`periphery.yml`](.github/workflows/periphery.yml) runs Periphery to detect unused Swift declarations.
Use it for Swift packages and Xcode projects that can be scanned from the repository root.

```yml
jobs:
  periphery:
    name: Run Periphery
    uses: SchmiedmayerLab/.github/.github/workflows/periphery.yml@v0.5
```

##### Check Repository Standards

[`repository-standards.yml`](.github/workflows/repository-standards.yml) gives a repository the whole
organization baseline in one call: REUSE compliance, Markdown link health, and the repository surface
— required files, `CITATION.cff`, `CONTRIBUTORS.md`, badges, README structure, copyright holder, and
repository settings. See [REPOSITORY_STANDARDS.md](REPOSITORY_STANDARDS.md) for the standard it
enforces.
Use it in every repository. It takes no inputs and there is no opt-out — every rule applies
everywhere.

```yml
name: Repository Standards

on:
  pull_request:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pull-requests: read

jobs:
  standards:
    name: Standards
    uses: SchmiedmayerLab/.github/.github/workflows/repository-standards.yml@v0.5
```

##### Check REUSE Compliance

[`reuse.yml`](.github/workflows/reuse.yml) checks that files carry REUSE-compliant license and copyright metadata.
Use it for repositories that follow the REUSE specification.

```yml
jobs:
  reuse:
    name: Check REUSE Compliance
    uses: SchmiedmayerLab/.github/.github/workflows/reuse.yml@v0.5
```

##### Run SwiftLint

[`swiftlint.yml`](.github/workflows/swiftlint.yml) runs SwiftLint in strict mode.
Use it for Swift repositories that define SwiftLint rules.

```yml
jobs:
  swiftlint:
    name: Run SwiftLint
    uses: SchmiedmayerLab/.github/.github/workflows/swiftlint.yml@v0.5
```

#### Swift and Apple Platforms


##### Merge and Upload Coverage

[`coverage.yml`](.github/workflows/coverage.yml) downloads coverage artifacts, merges `.xcresult` and `.lcov` reports, and uploads the result to Codecov.
Use it after test jobs that upload coverage artifacts.

```yml
jobs:
  coverage:
    name: Merge and Upload Coverage
    uses: SchmiedmayerLab/.github/.github/workflows/coverage.yml@v0.5
    with:
      coveragereports: ResultBundle1.xcresult ResultBundle2.xcresult
    secrets:
      token: ${{ secrets.CODECOV_TOKEN }}
```

##### Deploy DocC Documentation

[`docc-github-pages.yml`](.github/workflows/docc-github-pages.yml) builds DocC documentation with xcodebuild and deploys the generated site to GitHub Pages.
Use it for Swift packages and Xcode projects that publish API documentation.

```yml
permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  docc:
    name: Deploy DocC Documentation
    uses: SchmiedmayerLab/.github/.github/workflows/docc-github-pages.yml@v0.5
    with:
      scheme: ExamplePackage
```

##### Diagnose Swift API Breaking Changes

[`swift-api-breaking-changes.yml`](.github/workflows/swift-api-breaking-changes.yml) detects library products and platform metadata before running Swift API breakage diagnostics.
Use it for Swift packages that can rely on automatic metadata detection.

```yml
jobs:
  api-breaking-changes:
    name: Diagnose Swift API Breaking Changes
    uses: SchmiedmayerLab/.github/.github/workflows/swift-api-breaking-changes.yml@v0.5
```

##### Diagnose Swift Package API Breaking Changes

[`swift-package-breaking-changes.yml`](.github/workflows/swift-package-breaking-changes.yml) runs Swift API breakage diagnostics with explicit library product and platform inputs.
Use it when another workflow already knows the package metadata.

```yml
jobs:
  package-breaking-changes:
    name: Diagnose Swift Package API Breaking Changes
    uses: SchmiedmayerLab/.github/.github/workflows/swift-package-breaking-changes.yml@v0.5
    with:
      library_products: '["ExamplePackage"]'
      platform_name: ios
      platform_version: '18.0'
```

##### Swift Package CI

Use [`swift-package-ci.yml`](.github/workflows/swift-package-ci.yml) as the default entry point for Swift packages.
It detects package metadata, runs tests, uploads coverage when available, and runs static analysis.

```yml
jobs:
  swift-package-ci:
    name: Swift Package CI
    uses: SchmiedmayerLab/.github/.github/workflows/swift-package-ci.yml@v0.5
    secrets: inherit
```

##### Set Up Swift Package

[`swift-package-setup.yml`](.github/workflows/swift-package-setup.yml) parses Swift package metadata and exposes it as workflow outputs.
Use it as a setup job before lower-level Swift package workflows.

```yml
jobs:
  setup:
    name: Set Up Swift Package
    uses: SchmiedmayerLab/.github/.github/workflows/swift-package-setup.yml@v0.5
  test:
    name: Test Swift Package
    needs: setup
    uses: SchmiedmayerLab/.github/.github/workflows/swift-package-test.yml@v0.5
    with:
      package_name: ${{ needs.setup.outputs.package_name }}
      scheme: ${{ needs.setup.outputs.scheme }}
      platform_matrix: ${{ needs.setup.outputs.platform_matrix }}
      ui_platform_matrix: ${{ needs.setup.outputs.ui_platform_matrix }}
```

##### Analyze Swift Package

[`swift-package-static-analysis.yml`](.github/workflows/swift-package-static-analysis.yml) combines REUSE, SwiftLint, Markdown link checking, and Swift API breakage diagnostics.
Use it when package metadata is already available from `swift-package-setup.yml`.

```yml
jobs:
  analyze:
    name: Analyze Swift Package
    uses: SchmiedmayerLab/.github/.github/workflows/swift-package-static-analysis.yml@v0.5
    with:
      library_products: '["ExamplePackage"]'
      platform_name: ios
      platform_version: '18.0'
```

##### Test Swift Package

[`swift-package-test.yml`](.github/workflows/swift-package-test.yml) runs Apple platform test matrices, optional UI test matrices, optional Linux tests, and coverage upload.
Use it when package metadata and platform matrices are provided explicitly.

```yml
jobs:
  test:
    name: Test Swift Package
    uses: SchmiedmayerLab/.github/.github/workflows/swift-package-test.yml@v0.5
    with:
      package_name: ExamplePackage
      scheme: ExamplePackage
      platform_matrix: >-
        [{"name":"iOS","destination":"platform=iOS Simulator,name=iPhone 18 Pro"}]
      ui_platform_matrix: '[]'
    secrets:
      CODECOV_TOKEN: ${{ secrets.CODECOV_TOKEN }}
```

##### Run Swift Tests

[`swift-test.yml`](.github/workflows/swift-test.yml) runs SwiftPM tests and can upload an LCOV artifact for later coverage merging.
Use it for Linux Swift package tests or simple SwiftPM test jobs.
The workflow uses `swift test --enable-code-coverage` to build the package and its tests together before running the tests.
Pass `build_flags` for build options such as `--build-system native`, and `test_flags` for test options such as `--filter`; both are forwarded to `swift test`.

```yml
jobs:
  swift-test:
    name: Run Swift Tests
    uses: SchmiedmayerLab/.github/.github/workflows/swift-test.yml@v0.5
```

##### Build and Test with xcodebuild

Use [`xcodebuild.yml`](.github/workflows/xcodebuild.yml) for Apple projects that need direct xcodebuild tests or builds.
When `scheme` is omitted, the workflow infers the Swift package scheme from `Package.swift` or the only shared Xcode scheme in the selected `path`.
Swift packages use the package name as the scheme, or `PackageName-Package` when the package defines multiple library products.
Swift package result bundles use `PackageName.xcresult` in both cases.
Test runs upload the resolved `.xcresult` bundle automatically; set `resultBundle` only when you need a custom bundle name.
The workflow intentionally does not declare its own `permissions` block because its CodeQL path is optional.
Callers that set `codeql: true` must grant `security-events: write`; normal build and test jobs can omit that permission.

```yml
jobs:
  app-tests:
    name: Build and Test App
    permissions:
      contents: read
    uses: SchmiedmayerLab/.github/.github/workflows/xcodebuild.yml@v0.5
    with:
      runsonlabels: '["macOS", "self-hosted"]'
  package-tests:
    name: Build and Test Swift Package
    uses: SchmiedmayerLab/.github/.github/workflows/xcodebuild.yml@v0.5
    with:
      path: ExamplePackage
      runsonlabels: '["macOS", "self-hosted"]'
```

CodeQL analysis uses the same workflow with `codeql: true`.
Because GitHub sets unspecified token scopes to `none` when any explicit permission is declared, grant both `contents: read` and `security-events: write` on the calling job.
When CodeQL runs on a GitHub-hosted runner, the workflow builds the project without running tests even though `test` defaults to `true`.

```yml
jobs:
  codeql:
    name: Build and Analyze with CodeQL
    permissions:
      contents: read
      security-events: write
    uses: SchmiedmayerLab/.github/.github/workflows/xcodebuild.yml@v0.5
    with:
      codeql: true
      scheme: TemplatePackage
```

##### Test Using xcodebuild or Run Fastlane

[`xcodebuild-or-fastlane.yml`](.github/workflows/xcodebuild-or-fastlane.yml) is the general-purpose
Apple build workflow. It runs `xcodebuild` by default, or a named Fastlane lane instead, and can
optionally set up code signing, a Firebase emulator, CodeQL, and injected configuration files.

```yml
jobs:
  buildandtest:
    name: Build and Test
    uses: SchmiedmayerLab/.github/.github/workflows/xcodebuild-or-fastlane.yml@v0.5
    permissions:
      contents: read
    with:
      scheme: MyApp
```


##### Run Command with Firebase Emulator

Use [`firebase-emulators-exec.yml`](.github/workflows/firebase-emulators-exec.yml) for test or validation commands that must run while Firebase emulators are active.
The `command` input is executed through `firebase emulators:exec` and can be any trusted shell command.
Use `artifact_path` to upload command output such as an `.xcresult` bundle; the artifact name is inferred from the path.

```yml
jobs:
  firebase-ui-tests:
    name: Run UI Tests with Firebase Emulator
    uses: SchmiedmayerLab/.github/.github/workflows/firebase-emulators-exec.yml@v0.5
    with:
      command: bundle exec fastlane uitest
      artifact_path: fastlane/test_output/UITests.xcresult
      firebase_emulator_import: ./firebase-export
    secrets:
      GOOGLE_APPLICATION_CREDENTIALS_BASE64: ${{ secrets.GOOGLE_APPLICATION_CREDENTIALS_BASE64 }}
```

##### Deploy Xcode Project

Use [`xcode-deploy.yml`](.github/workflows/xcode-deploy.yml) for Xcode deployments that need code signing, App Store Connect environment variables, or a Base64-encoded secret file written before deployment.
The `injected_secret_file_path` input defines the injected file path, name, and extension.
The workflow does not start Firebase emulators and does not validate that `command` is a fastlane command.
Use `fastlane`, `bundle exec fastlane`, or another trusted deployment command.

```yml
jobs:
  deploy:
    name: Deploy Xcode Project
    permissions:
      contents: read
    uses: SchmiedmayerLab/.github/.github/workflows/xcode-deploy.yml@v0.5
    with:
      command: >-
        bundle exec fastlane deploy environment:"staging"
        versionname:"4.0.5" releasenotes:"Test Deployment."
      environment: staging
      setup_signing: true
      injected_secret_file_path: App/DeploymentConfiguration.json
    secrets:
      APP_STORE_CONNECT_API_KEY_BASE64: ${{ secrets.APP_STORE_CONNECT_API_KEY_BASE64 }}
      APP_STORE_CONNECT_API_KEY_ID: ${{ secrets.APP_STORE_CONNECT_API_KEY_ID }}
      APP_STORE_CONNECT_ISSUER_ID: ${{ secrets.APP_STORE_CONNECT_ISSUER_ID }}
      APPLE_ID: ${{ secrets.APPLE_ID }}
      BUILD_CERTIFICATE_BASE64: ${{ secrets.BUILD_CERTIFICATE_BASE64 }}
      BUILD_PROVISION_PROFILE_BASE64: ${{ secrets.BUILD_PROVISION_PROFILE_BASE64 }}
      INJECTED_SECRET_FILE_BASE64: ${{ secrets.DEPLOYMENT_CONFIGURATION_BASE64 }}
      P12_PASSWORD: ${{ secrets.P12_PASSWORD }}
```

##### Build XCArchive

[`xcarchive.yml`](.github/workflows/xcarchive.yml) builds an XCArchive and uploads it as an artifact.
Use it for binary distribution pipelines that package Apple platform archives.

```yml
jobs:
  xcarchive:
    name: Build XCArchive
    uses: SchmiedmayerLab/.github/.github/workflows/xcarchive.yml@v0.5
    with:
      workspaceFile: example.xcworkspace
      xcArchiveName: ExampleKit
      scheme: ExampleKit
      version: 0.1.0
```

##### Build XCFramework

Use [`xcframework.yml`](.github/workflows/xcframework.yml) to package XCArchive outputs into an XCFramework artifact.

```yml
jobs:
  xcframework:
    name: Build XCFramework
    uses: SchmiedmayerLab/.github/.github/workflows/xcframework.yml@v0.5
    with:
      workspaceFile: example.xcworkspace
      xcFrameworkName: ExampleKit
      scheme: ExampleKit
      version: 0.1.0
```

##### Release XCFramework

[`xcframework-release.yml`](.github/workflows/xcframework-release.yml) downloads built XCFramework artifacts, commits them to the repository, tags the release, and creates a GitHub release.
Use it after `xcframework.yml` has produced the XCFramework artifact.

```yml
permissions:
  actions: read
  contents: write

jobs:
  release-xcframework:
    name: Release XCFramework
    uses: SchmiedmayerLab/.github/.github/workflows/xcframework-release.yml@v0.5
    with:
      version: v0.2
    secrets:
      access-token: ${{ secrets.PERSONAL_ACCESS_TOKEN }}
```

#### Android


##### Android Build, Test, and Analysis

[`android.yml`](.github/workflows/android.yml) runs Detekt, unit tests, CodeQL, screenshot tests and
instrumented tests. It reads the JDK, the Ruby version, the Detekt configuration and the available
Fastlane lanes from the project, so a conventional repository passes no inputs.

```yml
jobs:
  android:
    name: Android
    uses: SchmiedmayerLab/.github/.github/workflows/android.yml@v0.5
    permissions:
      actions: read
      contents: read
      packages: read
      security-events: write
    secrets: inherit
```

##### Android Google Play Deployment

[`android-google-play.yml`](.github/workflows/android-google-play.yml) signs the app and publishes it
to a Google Play track. Name the deployment environments after the tracks — `internal`, `alpha`,
`beta`, `production` — so the environment carries that track's credentials and `track` never has to
be passed.

```yml
  google_play:
    name: Google Play Upload
    needs: android
    uses: SchmiedmayerLab/.github/.github/workflows/android-google-play.yml@v0.5
    permissions:
      contents: read
    secrets: inherit
    with:
      environment: internal
```

##### Android Google Play Bootstrap

[`android-google-play-bootstrap.yml`](.github/workflows/android-google-play-bootstrap.yml) builds the
first signed bundle, which Google Play requires before a listing exists, and uploads it as an
artifact.

```yml
  signed_bundle:
    name: Signed Bootstrap Bundle
    needs: android
    uses: SchmiedmayerLab/.github/.github/workflows/android-google-play-bootstrap.yml@v0.5
    permissions:
      contents: read
    secrets: inherit
    with:
      version: 1.0.0
```

##### Android Google Play Access Check

[`android-google-play-access.yml`](.github/workflows/android-google-play-access.yml) checks that the
Play service account can reach the application. Run it before a release, or after rotating
credentials.

```yml
  google_play_access:
    name: Google Play Access
    uses: SchmiedmayerLab/.github/.github/workflows/android-google-play-access.yml@v0.5
    permissions:
      contents: read
    secrets: inherit
```

#### Web, Node.js, and Firebase


##### Deploy Firebase

[`firebase-deploy.yml`](.github/workflows/firebase-deploy.yml) installs Firebase tooling and deploys a Firebase project with service-account credentials.
Use it for Firebase Hosting, Functions, Firestore rules, or other Firebase deploy targets.

```yml
jobs:
  firebase:
    name: Deploy Firebase
    uses: SchmiedmayerLab/.github/.github/workflows/firebase-deploy.yml@v0.5
    with:
      arguments: --only hosting
    secrets:
      GOOGLE_APPLICATION_CREDENTIALS_BASE64: ${{ secrets.GOOGLE_APPLICATION_CREDENTIALS_BASE64 }}
```

##### Deploy Firebase With Workload Identity Federation

[`firebase-deploy-workload-identity.yml`](.github/workflows/firebase-deploy-workload-identity.yml) deploys like [`firebase-deploy.yml`](#deploy-firebase), but authenticates through [Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines) instead of a service account key.
Use it when a Google Cloud organization does not allow service account keys.
The job exchanges its GitHub OIDC token for short-lived credentials of `serviceAccount`, so the caller must grant `id-token: write`.
The credentials file lands in the workspace root as `gha-creds-*.json`; ignore it in `firebase.json` if a Hosting `public` directory or a Functions `source` is the repository root.

```yml
jobs:
  firebase:
    name: Deploy Firebase
    uses: SchmiedmayerLab/.github/.github/workflows/firebase-deploy-workload-identity.yml@v0.5
    permissions:
      contents: read
      id-token: write
    with:
      arguments: --only hosting
      workloadIdentityProvider: projects/123456789/locations/global/workloadIdentityPools/github/providers/github
      serviceAccount: firebase-deployer@my-project.iam.gserviceaccount.com
```

##### Node.js Project Requirements

[`npm-publish.yml`](#publish-npm-packages), [`npm-pages.yml`](#build-and-deploy-npm-project-pages), and [`npm-test-coverage.yml`](#test-npm-package-and-upload-coverage) set up the project through [`setup-node-project`](actions/setup-node-project/action.yml), which fails unless the project provides the following.
`package.json` and the lockfile live in the project directory: the repository root, or `working-directory` in `npm-test-coverage.yml`.

- **A Node.js version file:** `.nvmrc` at the repository root by default; set `nodeVersionFile` when the repository keeps it elsewhere.
  It is the only source of Node.js for npm and pnpm projects.
- **A lockfile:** `pnpm-lock.yaml` selects pnpm, which installs with `pnpm install --frozen-lockfile`; any other project uses npm, which installs with `npm ci` from `package-lock.json`.
- **A `packageManager` entry in `package.json`:** npm pinned to an exact version, such as `npm@11.6.2`, or pnpm 11 or newer, such as `pnpm@12.21.0`.
  `devEngines.packageManager` does not replace it, and `npm-test-coverage.yml` accepts `npmVersion` to override the npm version of npm projects.
- **No `devEngines.runtime` in pnpm projects:** the setup fails instead of installing a second Node.js runtime next to the one from the version file.

##### Publish npm Packages

Use [`npm-publish.yml`](.github/workflows/npm-publish.yml) for repositories that publish one package or a fixed-version npm workspace collection.
The workflow reads a published GitHub release tag, Node.js from `.nvmrc`, and the package manager version from the `packageManager` entry in `package.json`, so release-event callers normally provide no inputs.
The project must meet the [Node.js project requirements](#nodejs-project-requirements).
pnpm workspaces are discovered from `pnpm-workspace.yaml`; internal `workspace:` ranges stay in place and pnpm packs them as the release version.
pnpm projects are packed with pnpm and published with the npm CLI bundled with Node.js, so OIDC Trusted Publishing and provenance work the same way for both package managers.
It validates bare semantic versions, orders workspace packages by runtime dependencies, synchronizes internal dependency versions, skips versions already present on npm, publishes existing packages through OIDC, and verifies the registry state.

Keep the top-level caller at `.github/workflows/deployment.yml`.
npm validates the caller workflow name when a reusable workflow performs the publication, and every Trusted Publisher must authorize `deployment.yml`.

```yml
permissions:
  contents: read
  id-token: write

jobs:
  publish:
    uses: SchmiedmayerLab/.github/.github/workflows/npm-publish.yml@v0.5
```

Manual release callers pass their dispatch input as `packageVersion`.

Releases must come from the default branch: a published release from a commit it contains, a manual run from its current head.
Set `allowBranchPrereleases: true` to also accept a published prerelease, such as `0.2.0-alpha.1`, from any other commit.
Its GitHub release must have the prerelease flag, and its tag must be the version itself, annotated, and signed with a signature that GitHub verifies.
With this input, a release whose prerelease flag and version disagree is refused, also on the default branch.
Rerunning a refused release does not pick up a corrected flag; delete the GitHub release and publish it again.
Prereleases use the npm `next` tag, and packages that are not yet on npm can only be bootstrapped from the default branch.

These checks validate the release, and do not control who can publish.
npm trusts the repository and the caller workflow file name, and a release runs the workflow file and package scripts of the tagged commit.
The publishing job uses no deployment environment, so leave the environment of the npm Trusted Publisher empty.

For the first publication of a new package, temporarily pass its package name in `bootstrapPackages` and expose a short-lived granular `NPM_TOKEN` with read/write scope access and **Bypass two-factor authentication** enabled.
The token is available only to the bootstrap step.
After publication, the workflow summary provides the interactive `npm trust` commands required to authorize `deployment.yml` with npm 11.15.0 or later; remove the token after a subsequent OIDC publication succeeds.

Repositories may define an optional `release:prepare` script for package-specific preparation after versions are synchronized.
The workflow automatically runs `build`, `pack:check`, and `pack:lint` when those scripts exist.
Callers pinned to an earlier release continue to use the earlier interface unchanged.
When adopting v0.5, remove the former runtime, workspace, and npm-tag inputs because the workflow now reads the runtime from the repository, discovers workspaces, and selects `latest` or `next` from the version.
Replace `bootstrapWithToken: true` with explicit package names in `bootstrapPackages`, or use `*` only when every unpublished package is intentionally being bootstrapped.

##### Build and Deploy npm Project Pages

Use [`npm-pages.yml`](.github/workflows/npm-pages.yml) when an npm or pnpm project can build its complete Pages artifact with its `pages:build` script.
By default, the script must create `deploy/index.html`; when `artifactPath` is set, it must create `<artifactPath>/index.html`.
All routing and framework-specific build decisions stay in the caller repository.
By default, Node.js is read from `.nvmrc` and the package manager version from the root `packageManager` entry.
The project must meet the [Node.js project requirements](#nodejs-project-requirements).

```yml
permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  pages:
    uses: SchmiedmayerLab/.github/.github/workflows/npm-pages.yml@v0.5
```

Call the `pages:build` script directly in pull-request CI so that build jobs do not receive deployment permissions.
`nodeVersionFile` and `artifactPath` are available only for repositories that cannot follow the default conventions.
This convention also supports static Next.js exports, replacing the former framework-specific workflow.
Existing callers can remain on their pinned Next.js workflow release until their repository provides `pages:build` and adopts `npm-pages.yml@v0.5`.

##### Test npm Package and Upload Coverage

Use [`npm-test-coverage.yml`](.github/workflows/npm-test-coverage.yml) for npm or pnpm projects that should install from their lockfile, run their `test` script, and upload coverage to Codecov.
It reads Node.js from `.nvmrc` and the package manager version from the `packageManager` entry in the selected project's `package.json`, so the standard caller does not provide runtime versions.
The selected project must meet the [Node.js project requirements](#nodejs-project-requirements); `npmVersion` overrides only the npm version of npm projects.
Set `coverage-files` to a comma-separated list when a repository contains non-coverage files whose names could be discovered by Codecov.
Firebase projects can enable emulator tooling with `setup-firebase-emulator: true`; callers must install `firebase-tools` through their lockfile, which also keys the emulator cache.

```yml
jobs:
  npm-test:
    name: Test npm Package and Upload Coverage
    uses: SchmiedmayerLab/.github/.github/workflows/npm-test-coverage.yml@v0.5
    with:
      coverage-files: coverage/lcov.info
    secrets:
      token: ${{ secrets.CODECOV_TOKEN }}
```

#### Containers


##### Build and Push Docker Image

Use [`docker-build-and-push.yml`](.github/workflows/docker-build-and-push.yml) to publish a multi-architecture Docker image.

```yml
permissions:
  contents: read
  packages: write

jobs:
  docker:
    name: Build and Push Docker Image
    uses: SchmiedmayerLab/.github/.github/workflows/docker-build-and-push.yml@v0.5
    with:
      imageName: schmiedmayerlab/example
```

##### Test Docker Compose Stack

[`docker-compose-test.yml`](.github/workflows/docker-compose-test.yml) builds and starts a Docker Compose stack and can run an optional smoke-test script.
Use it for projects where integration tests run against local services.

```yml
jobs:
  docker-compose:
    name: Test Docker Compose Stack
    uses: SchmiedmayerLab/.github/.github/workflows/docker-compose-test.yml@v0.5
    with:
      testscript: scripts/smoke-test.sh
```

#### Releases


##### Tag Action Release

Use [`action-release-tag.yml`](.github/workflows/action-release-tag.yml) for GitHub Actions repositories that publish semantic version tags.
For example, publishing `v2.4.2` can also update `v2` and `v2.4`.

```yml
permissions:
  contents: write

jobs:
  release-tags:
    name: Tag Action Release
    uses: SchmiedmayerLab/.github/.github/workflows/action-release-tag.yml@v0.5
    secrets:
      access-token: ${{ secrets.PERSONAL_ACCESS_TOKEN }}
    with:
      user: PaulsAutomationBot
```

##### Format Release Notes

[`format-release-notes.yml`](.github/workflows/format-release-notes.yml) fetches a GitHub release and formats its release notes for downstream release automation.
Use it when another job needs the formatted notes from the `releasenotes` output.

```yml
jobs:
  release-notes:
    name: Format Release Notes
    uses: SchmiedmayerLab/.github/.github/workflows/format-release-notes.yml@v0.5
    with:
      release-tag: ${{ github.ref_name }}
      repository: ${{ github.repository }}
```

## Contributing

Contributions to this project are welcome. Please make sure to read the [contribution guidelines](https://github.com/SchmiedmayerLab/.github/blob/main/CONTRIBUTING.md) and the [contributor covenant code of conduct](https://github.com/SchmiedmayerLab/.github/blob/main/CODE_OF_CONDUCT.md) first. You can find a list of contributors in the [CONTRIBUTORS.md](CONTRIBUTORS.md) file.

## License

This project is licensed under the MIT License. See [LICENSE.md](LICENSE.md) for more information.

## Citation

If you use this software, please cite it using the metadata in [CITATION.cff](CITATION.cff), which GitHub surfaces through the [*Cite this repository*](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-citation-files) button.

## Our Research

For more information, visit the [Schmiedmayer Lab GitHub organization](https://github.com/SchmiedmayerLab).

![Schmiedmayer Lab](https://raw.githubusercontent.com/SchmiedmayerLab/.github/main/assets/footer-light.png#gh-light-mode-only)
![Schmiedmayer Lab](https://raw.githubusercontent.com/SchmiedmayerLab/.github/main/assets/footer-dark.png#gh-dark-mode-only)

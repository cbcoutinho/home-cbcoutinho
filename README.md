# home:cbcoutinho

Sources for the [home:cbcoutinho](https://build.opensuse.org/project/show/home:cbcoutinho)
OBS project, which builds this repository via project level scmsync. Each top
level directory listed in [`_manifest`](_manifest) is a package.

## Adding a package

**It takes two merges, with a manual OBS step in between.** Doing it in one
merge breaks syncing for the whole project — see below.

1. **Add the package, and merge that on its own.** Create the directory with
   its `_service`, spec, `.changes` and rpmlintrc, add it to `_manifest`, and
   generate the committed artifacts with `tools/obs-refresh <package>`.

2. **Make OBS create the package.** Merging does *not* do this. Only the
   project level scm sync reads `_manifest`, and a GitHub push does not run
   it: OBS only implements project level push notifications for Gitea, and the
   push webhook here re-syncs existing packages, never the project. Nor can
   you create the package by hand — OBS refuses with
   `home:cbcoutinho is controlled by obs-scm`.

   What does run the project sync is changing the `<scmsync>` URL in the
   project meta. Re-saving it unchanged, or editing other parts of the meta,
   does nothing. Alternate between two equivalent spellings of the URL, with
   and without the `.git` suffix:

   ```bash
   osc meta prj -e home:cbcoutinho
   #   <scmsync>https://github.com/cbcoutinho/home-cbcoutinho.git#master</scmsync>
   # <-> <scmsync>https://github.com/cbcoutinho/home-cbcoutinho#master</scmsync>
   ```

   The sync is reconciled against `_manifest` in both directions, so it also
   drops packages that were removed from it. Confirm before continuing:

   ```bash
   osc ls home:cbcoutinho
   osc results home:cbcoutinho <package>
   ```

3. **Then add the package to [`.obs/workflows.yml`](.obs/workflows.yml), in a
   second pull request.** Until this lands, the package builds but never
   re-syncs — a version bump reaches git and stops there.

### Why the order matters

Every step in `.obs/workflows.yml` names one package, and a step naming a
package OBS does not have fails the **entire webhook delivery**, not just that
step:

```
<status code="no_source_service_defined">
  Package home:cbcoutinho/gcx does not have a source service defined:
  package 'gcx' does not exist
</status>
```

So no package syncs at all, while git and the pull request checks stay green —
the project just quietly keeps building an older commit. `trigger_services`
cannot create a package, only re-sync one that exists, so listing a package
there in the same merge that adds it is always backwards.

This happened in #20, and took #21 and #22 to unpick. #22 also concluded that
the master push for #21 had created gcx; it had not. The project sync that
created it ran a day earlier, most likely triggered by hand. That mistake is why this
section used to say that merging was enough, and why smartctl_exporter (#53)
sat merged but unregistered until the `<scmsync>` change above.

### Local checks

```bash
tools/obs-refresh <package>   # regenerate .obscpio, .obsinfo, vendor.tar.*
tools/obs-build   <package>   # build the RPM locally, a pre-merge sanity check
```

`tools/obs-build` stands in for the buildtime services and catches a broken
spec in seconds, but it builds standalone — it will not catch anything that
depends on the real OBS build root, rpmlint included. Read the OBS build log
after the first build of a new package:

```bash
osc api '/build/home:cbcoutinho/openSUSE_Tumbleweed/x86_64/<package>/_log'
```

## Version bumps

Renovate rewrites the `revision` pinned in a package's `_service`. The
committed `.obscpio`, `.obsinfo` and `vendor.tar.*` beside it then have to be
regenerated, which the
[obs-refresh workflow](.github/workflows/obs-refresh.yml) does on top of
Renovate's commit — OBS cannot do it itself, since builds there have no network
access and `obs-service-go_modules` only runs in manual mode.

That workflow's Go version is shared by every package, so it has to be new
enough for the newest `go.mod` in the repo.

### sonic-pi is the exception

Its sources (~280 MB with the SuperSonic submodule) are too large for git, so
there is no `.obscpio`. The spec names upstream tarball URLs, which
`download_files` fetches on the OBS server, and only the Rust `vendor.tar.zst`
is committed. Renovate bumps the spec's `Version` (marked by a `# renovate:`
comment); the obs-refresh workflow then runs `tools/sonic-pi-pins`, which
re-derives the SuperSonic, Ableton Link and asio pins that tag implies, and
`tools/obs-refresh sonic-pi` to regenerate the vendor tarball. To do it by
hand, run the same two tools (the second needs `obs-service-download_files`
and `obs-service-cargo`).

### kestrel's crates are a release asset

Kestrel's vendored Rust crates are over GitHub's 100 MB file limit. On a
version bump the obs-refresh workflow runs `tools/kestrel-vendor`, which
uploads them to a `kestrel-vendor-<version>` release of this repository, and
`download_files` fetches them on the OBS server. Keep the release of the
version on master: OBS needs it to build.

The first OBS build of a Renovate pull request can fail because it starts
before the upload is done. The workflow's refresh commit starts another one.

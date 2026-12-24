## @file version.py
## @brief Single authoritative versioning policy (Phase VI-B §17).

"""Authoritative version metadata.

Policy:

- ``PACKAGE_VERSION`` is the PEP 440 package version (``pyproject.toml`` and
  ``jiminy.__version__`` must agree).
- ``RELEASE_LABEL`` is the human-readable release label used in reports and
  manifests.  It is not a PEP 440 version and must not be used as package
  metadata.
- Phase suffixes (``-phase-vi``, ``-phase-vib``) and release-candidate suffixes
  (``-rc.1``) belong to the release label, never to the package version.

This policy was introduced for the Phase VI releases and is retained for the
stable v0.4.0 release, which supersedes the v0.3.1-rc.1 release candidate.
"""

PACKAGE_VERSION = "0.4.0"
RELEASE_LABEL = "v0.4.0"
RELEASE_STAGE = "stable"

VERSION_POLICY = {
    "package_version": PACKAGE_VERSION,
    "release_label": RELEASE_LABEL,
    "release_stage": RELEASE_STAGE,
    "pep440_package_version": True,
    "phase_suffix_location": "release_label only",
    "authoritative_sources": ["pyproject.toml", "jiminy.version.PACKAGE_VERSION"],
}


def version_info():
    return dict(VERSION_POLICY)

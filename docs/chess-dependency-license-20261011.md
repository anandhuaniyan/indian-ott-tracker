# Chess dependency packaging review

CHESS_DEPENDENCY_LICENSE_REVIEWED: YES
LEGAL_COMPLIANCE_SIGNOFF: NO

The user confirmed **only infrastructure they control**, not third-party image distribution. The installed `chess==1.11.2` metadata identifies Niklas Fiekas and GPL-3.0-or-later. Its Python source and `chess-1.11.2.dist-info/licenses/LICENSE.txt` are present. The API Dockerfile installs the pinned requirement and does not strip those files.

GPLv3 section 2 distinguishes non-conveyed use from conveying copies; sections 4–6 address notices, covered combined works and corresponding source. This is a packaging review, not a legal opinion or universal compliance certificate. Sources: [pinned package metadata](https://pypi.org/project/chess/1.11.2/), [upstream license at the pinned tag](https://github.com/niklasf/python-chess/blob/v1.11.2/LICENSE.txt).

Required release actions:

- Retain upstream Python source, author/package metadata, GPL text and warranty notices in the API image.
- Record the exact dependency/source version and verify those files in the eventual candidate image; the local installation is verified, not a built release image.
- Keep the image registry/access restricted to the confirmed operating model.
- Before conveying an image outside that model, review covered combined-work licensing and provide appropriate corresponding source/build instructions/notices. Merely linking the upstream repository is not a blanket substitute for distribution obligations.

No rules library was removed or rewritten. The original SVG frontend artwork is repository-native, not copied from python-chess SVG artwork.

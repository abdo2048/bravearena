# For User Only

This folder is for my release instructions, checksums, and the versioned GitHub Release attachment. **I do not copy this folder into my downloaded GitHub repository or push it to `bravearena`.**

## Update the repository files

The sibling folder `../Ask-Brave-Chat-Exporter/` contains the five files intended for the repository root:

- `README.md`
- `CHANGELOG.md`
- `TECHNICAL.md`
- `LICENSE`
- `Ask-Brave-Chat-Exporter.js`

I open my downloaded `bravearena` repository in GitHub Desktop, copy the **contents** of `Ask-Brave-Chat-Exporter/` into that repository's root, and replace matching files. I copy the contents—not the enclosing folder—and I do **not** copy anything from `For User Only/` into the repository. The included `LICENSE` is byte-identical to the existing public license.

After reviewing the five changed repository files in GitHub Desktop, I commit and push them to the intended branch in `bravearena` as I normally do.

## Update the existing v1.5.9 release

The public v1.5.9 release already exists. After the repository files have been pushed, I use GitHub's **Edit release** action on that existing release; I do not draft a new release, create a tag, or bump the version.

- Keep tag `v1.5.9` and the existing release title/settings.
- Replace the attached `Ask Brave Chat Exporter-1.5.9.js` with the prepared file in `Release Assets/`.
- Use `GITHUB-RELEASE-v1.5.9.md` for the updated release description and full steps.
- Do not attach the stable alias or old v1.2 / v1.5.2 assets. Do not commit the `Release Assets/` folder.

Updating `main` and replacing the release attachment does not change the source archive for the existing tag. I will not retarget the tag as part of this handoff.

The v1.2 and v1.5.2 assets remain attached to their original releases; I do not copy or re-attach them here.

## Checksums

`SHA256SUMS.txt` covers the five repository-root files and the separate v1.5.9 release attachment. From the `/home/user/arena/public_repo/` folder, I can verify them with:

```bash
sha256sum -c "For User Only/SHA256SUMS.txt"
```

The checksum manifest, this guide, the release instructions, the diagram, and `Release Assets/` are for my use only; none belong in `bravearena`.

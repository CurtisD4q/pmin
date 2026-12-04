## Install

Download, check and install the latest release in one go (Linux and macOS):

```
gh api repos/CurtisD4q/@REPO@/contents/install.sh -H 'Accept: application/vnd.github.raw' | sh
```

While the repository is private this needs the [GitHub CLI](https://cli.github.com), logged in (`gh auth login`). Once it is public, `curl -fsSL https://raw.githubusercontent.com/CurtisD4q/@REPO@/main/install.sh | sh` does the same. Add `-s -- --system` after `sh` to install for everyone in `/usr/local`.

The script makes two checks before it installs anything. The checksum shows the download arrived whole. The build attestation shows who built it: that the archive came out of the release workflow for this repository. The second check needs the GitHub CLI, logged in; without it the script says so and goes by the checksum. `ATTEST=require` refuses to install unless both checks pass.

Or by hand, which also works on a machine with no internet: download the archive for your machine and `SHA256SUMS` from Releases, carry them over, and run `sha256sum -c --ignore-missing SHA256SUMS`. Where the GitHub CLI is available, `gh attestation verify @NAME@-*.tar.gz --repo CurtisD4q/@REPO@ --signer-repo CurtisD4q/pmin` checks who built it. Then unpack it and run `./@NAME@ install`. Either way @NAME@ ends up in `~/.local/bin`, and the download can be deleted.

To remove it: `@NAME@ uninstall`. Your settings and data are kept.

### Build from source

Needs Go and access to the private pmin libraries:

```
git clone https://github.com/CurtisD4q/@REPO@
cd @REPO@
export GOPRIVATE='github.com/CurtisD4q/*'
make install        # builds, then installs into ~/.local/bin
```

After `make install` the cloned folder can be deleted. To clone and fetch the libraries over SSH instead of HTTPS, tell git once: `git config --global url."git@github.com:".insteadOf "https://github.com/"`, and clone `git@github.com:CurtisD4q/@REPO@.git`.

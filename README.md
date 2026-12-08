# radioBerrry

Accessories for a [Radioberry](https://github.com/pa3gsb/Radioberry-2.x) HF SDR stack on a Raspberry Pi 4B (HAT + preamp / PA board).

## Contents

| Path | Description |
| --- | --- |
| [`enclosure/`](enclosure/) | 3D-printable case — Pi ports, preamp ANT access, 8.4 V feed, 50 mm exhaust fan |
| [`scripts/setup-radioberry-ssh-key.sh`](scripts/setup-radioberry-ssh-key.sh) | SSH public-key login + optional passwordless sudo for the Pi |

More accessories (mountable brackets, power-distribution PCBs, etc.) will land here as they are designed.

### SSH key login (and passwordless sudo)

Run this **on the machine that already reaches the Pi** (not a cloud agent on the public internet):

```bash
./scripts/setup-radioberry-ssh-key.sh youruser@radioberry01
# defaults HostName to 10.10.24.46; override with --hostname if needed
```

That installs an `ed25519` key, copies the public half to `authorized_keys`, writes an SSH `Host radioberry01` entry pointing at **10.10.24.46**, and (unless you pass `--no-sudo`) adds a NOPASSWD sudoers drop-in. Sudo itself does not use your SSH private key — key login plus NOPASSWD is the usual combo.

## License

MIT — see [`LICENSE`](LICENSE).

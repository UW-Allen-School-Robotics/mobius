# Security

## Report a problem

Please report it privately. Open the repository's Security tab and choose "Report a vulnerability". Don't open a public issue for it, so we can fix it
before others use it.

## Running a MÖBIUS

Nobody has built a MÖBIUS yet, and the controller's software doesn't exist. The [API draft](docs/api.md) plans for these rules:

- **Keep it on a network that you trust.** The API moves motors, so don't put it on the public internet.
- **Keep both keys secret.** The experiment key can do everything. The robot key can do only what the experiment allows.
- **The red button needs no software.** It cuts motor power by itself, whatever the network does.

## No secrets in this repository

Keys, passwords and Wi-Fi names don't belong here. If you find one, please report it privately.

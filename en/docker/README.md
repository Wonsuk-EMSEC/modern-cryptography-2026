[한국어](../../docker/README.md) | **English**

# Course Docker environment

All labs use one student environment: `docker/Dockerfile` builds the
`modern-cryptography-2026` image, and `docker/compose.yml` runs it as `course`.
Keep the programming tools and Python dependencies for the labs in that
Dockerfile. A Part that needs a separate server adds a target Dockerfile in
its own subdirectory and a service in the same Compose file.

```text
docker/
├── Dockerfile                    # Shared environment for every lab
├── compose.yml                   # Course container and optional targets
├── lab01-ssh-target/
│   ├── Dockerfile                # Lab01 Part 2 SSH server
│   ├── README.md
│   └── sshd_config
├── lab02-target/
│   ├── Dockerfile                # Lab02 Parts 4–6 server; staff build
│   └── README.md
├── lab03-target/
│   ├── Dockerfile                # Lab03 Parts 06/08 server; staff build
│   └── README.md
├── lab04-ca/
│   ├── Dockerfile                # Lab04 local practice CA
│   └── server.py
└── lab04-proxy/
    ├── Dockerfile                # Lab04 local HTTPS interception practice
    └── server.py
```

## Images required by each lab

Every lab uses `modern-cryptography-2026`, built locally from the repository's
`docker/Dockerfile` and run as the `course` service. Start an additional image
only for the Parts that need it.

| Lab | Additional image (service) | Preparation and scope |
|---|---|---|
| Lab01 | `modern-cryptography-2026-lab01-ssh-target` (`lab01-ssh-target`) | Build locally for Part 2 only |
| Lab02 | `ghcr.io/wonsuk-emsec/modern-cryptography-2026-lab02-target:2026-lab02-v1` (`lab02-target`) | Compose downloads it when needed for Parts 4–6 |
| Lab03 | `ghcr.io/wonsuk-emsec/modern-cryptography-2026-lab03-target:2026-lab03-v1` (`lab03-target`) | Compose downloads it when the local target is selected for Parts 06 and 08 |
| Lab04 | `modern-cryptography-2026-lab04-ca` (`lab04-ca`), `modern-cryptography-2026-lab04-proxy` (`lab04-proxy`) | Build locally after `course`, for the CA in Parts 02 and 08 and the proxy in Part04 |
| Lab05 | No additional image; manual roles use `lab05-alice`, `lab05-bob`, `lab05-charlie`, and `lab05-eve` from the shared image | Automated checks use `course`; role-based execution uses the optional `lab05` profile |

If you select the instructor-hosted server for Lab03, you do not need the
`lab03-target` image. Lab04 Part03 needs the certificate produced in Part02,
but performs its verification in `course`. See each lab README for commands.

## Build once and use for any lab

Run Docker commands in the host terminal from the repository root:

```console
docker compose -f docker/compose.yml build course
docker compose -f docker/compose.yml up -d course
docker compose -f docker/compose.yml exec course bash
```

Inside the shell, choose a lab, for example `cd /workspace/labs/lab02`.
The repository is mounted at `/workspace`, so edits are saved on the host.
Run `exit` to leave the shell; `course` continues running for the next session.
Rebuild the common image when its Dockerfile changes, then run `up -d course`
again to apply the updated image.

## Use VS Code with the course container

Follow the [common VS Code instructions](../README.md#use-vs-code-with-the-course-container):
open the **repository root** and run **Dev Containers: Reopen in Container**.
The repository's `.devcontainer/devcontainer.json` uses the same `course`
service and `/workspace` mount. It installs the Python extensions in the
container and sets `/opt/course-venv/bin/python3` as the default interpreter.
Use this connected window for editing, Python run/debug, and integrated
terminals across all labs. If VS Code already saved a different interpreter,
follow the common guide to correct that selection once.

`docker compose ... exec course bash` opens only a shell. It does not connect
a host VS Code window to the container. Dev Containers starts only `course`;
start optional target services separately from a **host terminal** as below.
Closing the VS Code window leaves the shared course container running.

## Start an extra service only when needed

The targets use Compose profiles and do not start with the plain course
command. Run these commands on the host, using the same Compose file.

For Lab01 Part 2, build and start the supplied SSH server:

```console
docker compose -f docker/compose.yml --profile lab01-ssh up -d --build --wait lab01-ssh-target
```

See [lab01-ssh-target/README.md](lab01-ssh-target/README.md) for the target's
build files, course-shell entry, and shutdown command.

For Lab02 Parts 4–6, start the common course container and the prebuilt target:

```console
docker compose -f docker/compose.yml --profile lab02 up -d --wait course lab02-target
docker compose -f docker/compose.yml --profile lab02 ps
```

Compose automatically pulls the public GHCR image
`ghcr.io/wonsuk-emsec/modern-cryptography-2026-lab02-target:2026-lab02-v1`
when needed. The first `up` may take longer while it downloads the image;
no manual image download or registry login is needed. Students do not build
this target locally. Use the Lab02 files and image from the same
**`2026-lab02-v1`** release: Part 5's ciphertext must match the target image.
The target should appear as `healthy` in `ps`.

Use the same `course` shell to run both labs. It can reach each target by its
service name. Each target is on its own internal network, and neither target
publishes a host port. Server runtime data lives in its target container.

The Lab02 target's build recipe is public; its Python server and secret data
are excluded from the student source release. The image contains the private
implementation and secrets needed at runtime and can be inspected by anyone
with local access to it. Solve the exercises through the supplied clients.
See [lab02-target/README.md](lab02-target/README.md) for the staff image
publication workflow.

To stop just the Lab02 target while keeping the course shell and Lab01 server:

```console
docker compose -f docker/compose.yml --profile lab02 stop lab02-target
```

To finish a Lab02 session and remove its target, the course container, and
their networks:

```console
docker compose -f docker/compose.yml --profile lab02 down
```

Use the target-only `stop` command above if you want to keep the course
container available for other labs.

When finished with **all** labs, remove the course container, the lab target containers,
and their networks:

```console
docker compose -f docker/compose.yml --profile lab01-ssh --profile lab02 --profile lab03 --profile lab04 --profile lab05 down
```

## Lab03 target

Parts06 and08 use the same `course` shell to access `lab03-target:8080`.
The `lab03` profile uses a separate internal network and exposes no host ports.
Existing dependencies in the shared Dockerfile are sufficient; no extra installation
is needed.

```console
docker compose -f docker/compose.yml --profile lab03 up -d --wait course lab03-target
docker compose -f docker/compose.yml --profile lab03 ps
docker compose -f docker/compose.yml --profile lab03 logs --tail 30 lab03-target
docker compose -f docker/compose.yml --profile lab03 stop lab03-target
```

Check that the target is `healthy` in `ps`. Staff must validate the course and target
images using the [Lab03 build guide](lab03-target/README.md). The target uses GHCR
tag `2026-lab03-v1`; publication must be verified separately. Local targets are for
practice. Real grading secrets belong on instructor-hosted targets; students can
select the hosted service with `LAB03_TARGET_URL`.

## Lab04 services

Build the shared `course` image first, then build the practice `lab04-ca` and
`lab04-proxy` images using the commands in the
[Lab04 overview](../labs/lab04/README.md). `lab04-ca` accepts CSRs only on its
Docker network and provides a CRL for [Part08](../labs/lab04/part08/README.md).
`lab04-proxy` runs both the synthetic HTTPS target and the
practice interception proxy; only the proxy is exposed to the host at
`127.0.0.1:18080`. The services use separate practice CAs and generate new
keys when recreated. Reissue old practice materials or remove and reimport a
PC-trusted practice CA after recreation.

```console
docker compose -f docker/compose.yml --profile lab04 build lab04-ca lab04-proxy
docker compose -f docker/compose.yml --profile lab04 up -d --wait course lab04-ca lab04-proxy
docker compose -f docker/compose.yml --profile lab04 ps
docker compose -f docker/compose.yml --profile lab04 down
```

For browser trust, proxy settings, and cleanup, see
[Part04](../labs/lab04/part04/README.md).

## Lab05 OpenPGP exercises

[Lab05](../labs/lab05/README.md) uses the shared image with GnuPG. Automated
checks run in `course`; role-based file exchange can use Alice, Bob, Charlie,
and Eve containers running the same image. Students do not need to install
tools with `apt` or `pip`.

From the **repository root on the host**, build the shared image, create the
exchange directory, and start the actor services:

```console
docker compose -f docker/compose.yml build course
mkdir -p labs/lab05/output/manual-exchange
docker compose -f docker/compose.yml --profile lab05 up -d lab05-alice lab05-bob lab05-charlie lab05-eve
docker compose -f docker/compose.yml --profile lab05 exec lab05-alice bash
```

Run the following in the **Alice container** opened by the last command.
First complete Part01's key-generation and public-key export TODOs.

```console
cd /workspace
python3 -m labs.lab05.actor init
python3 -m labs.lab05.actor gpg -- --list-keys
```

`actor init` prompts for that role's practice passphrase without displaying
it. Start the other roles in the same way by changing the service name.
Every role has `GNUPGHOME=/tmp/lab05/gnupg`, but each container has its own
memory filesystem at `/tmp`. Private keys, passphrases, and revocation
certificates remain there. Put only exchange materials such as public keys,
ciphertexts, and signatures in shared `/exchange`. Follow Part08's instructions
for the deliberate private-key disclosure experiment.

Actor containers have no network access. Stopping or removing a container
discards the private keys and passphrases in `/tmp`; verify the fingerprints of
newly generated public keys again. Automated checks also keep their private
keyrings under `/tmp/course-lab05/` in `course`, outside the shared repository.

After the role-based exercises, run `exit` to leave the shell, then stop the
services from the **host**:

```console
docker compose -f docker/compose.yml --profile lab05 down
```

## Adding a future lab

1. Add any student tools or libraries to the common `Dockerfile`.
2. If a Part needs a server, add `labXX-target/Dockerfile` and the required
   non-secret build files. Keep private source and values under `instructor/`.
3. Add an optional target service and its internal network to `compose.yml`,
   and attach `course` to that network. Use `build:` for student-buildable
   targets or `image:` for targets supplied as prebuilt images.
4. Document target startup and shutdown in the Part README. Check the new lab
   and the existing labs in the common image.

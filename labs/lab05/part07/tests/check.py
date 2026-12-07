"""Observe four isolated Web of Trust experiments in the course container."""
from __future__ import annotations

import csv
from pathlib import Path
import secrets
import shutil
import sys

# Also support direct execution from the repository checkout.
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from labs.lab05.common import configure_home, run_gpg, stop_agent
from labs.lab05.tests.support import Experiment, require

PART = 7
OWNERTRUST = {"unknown": "2", "never": "3", "marginal": "4", "full": "5"}
VALIDITY_MEANINGS = {
    "": "unspecified", "-": "unknown", "q": "undefined", "o": "unknown-new-key",
    "n": "not-valid", "m": "marginal", "f": "full", "u": "ultimate",
    "r": "revoked", "e": "expired", "i": "invalid", "d": "disabled",
}


def fresh_persona(experiment, name: str, label: str) -> Path:
    """Copy this persona's protected key material, with a fresh public trustdb.

    The snapshot stays in container-private fixture storage. Copying Alice's
    own protected store to another Alice snapshot is not an attacker transfer.
    Only the selected persona's public certificate is imported initially.
    """
    source = experiment.actor(name)
    stop_agent(source)
    home = configure_home(experiment.private / label)
    experiment.homes.add(home)
    shutil.copytree(source / "private-keys-v1.d", home / "private-keys-v1.d")
    shutil.copy2(source / ".lab05-passphrase", home / ".lab05-passphrase")
    (home / ".lab05-passphrase").chmod(0o600)
    experiment.implementation.import_key(
        home, experiment.workspace / experiment.actors[name]["public_key"])
    # The persona's own key is its trust anchor; an introducer is never made
    # ultimate by the student ownertrust operation.
    run_gpg(home, ["--import-ownertrust"],
            input_data=f"{experiment.fpr(name)}:6:\n".encode("ascii"))
    run_gpg(home, ["--check-trustdb"])
    require(experiment.implementation.key_validity(home, experiment.fpr(name)) == "u",
            "Start from this persona's own ultimate trust anchor")
    return home


def public_key(experiment, name: str) -> Path:
    return experiment.workspace / experiment.actors[name]["public_key"]


def new_persona(experiment, label: str, uid: str) -> tuple[Path, str, Path]:
    home = configure_home(experiment.private / label, secrets.token_urlsafe(24))
    experiment.homes.add(home)
    fingerprint = experiment.implementation.create_identity(home, uid)
    exported = experiment.artifacts / f"{label}-public.asc"
    experiment.implementation.export_public_key(home, fingerprint, exported)
    return home, fingerprint, exported


def trust_policy(experiment, home: Path, label: str) -> None:
    result = run_gpg(home, ["--with-colons", "--list-keys"])
    (experiment.artifacts / f"{label}-policy.colons").write_bytes(result.stdout)
    records = [line.split(":") for line in result.stdout.decode().splitlines()
               if line.startswith("tru:")]
    require(len(records) == 1 and records[0][5:8] == ["3", "1", "5"],
            "Observe marginals-needed=3, completes-needed=1 and max-cert-depth=5")


def ownertrust(experiment, home: Path, fingerprint: str, level: str, label: str) -> str:
    result = run_gpg(home, ["--export-ownertrust"])
    (experiment.artifacts / f"{label}-ownertrust.txt").write_bytes(result.stdout)
    values = [line.split(":")[1] for line in result.stdout.decode().splitlines()
              if line.startswith(fingerprint + ":")]
    require(values == [OWNERTRUST[level]], "Observe the requested local ownertrust value")
    return values[0]


def validity(experiment, home: Path, fingerprint: str, name: str,
             expected: str, label: str) -> dict:
    observed = experiment.implementation.key_validity(home, fingerprint)
    result = run_gpg(home, ["--with-colons", "--list-keys", fingerprint])
    (experiment.artifacts / f"{label}-{name}.colons").write_bytes(result.stdout)
    require(any(line.startswith(f"pub:{observed}:".encode())
                for line in result.stdout.splitlines()),
            "Report the actual primary-key validity from this GnuPG trustdb")
    if observed in {"", "-", "q", "o", "n"}:
        outcome = "insufficient"
    else:
        outcome = VALIDITY_MEANINGS.get(observed, "unrecognized")
    require(outcome == expected, f"Unexpected {name} validity in experiment {label}")
    return {f"{name}_validity_code": observed,
            f"{name}_validity_meaning": VALIDITY_MEANINGS.get(observed, "unrecognized"),
            f"{name}_validation_outcome": outcome, f"{name}_expected_outcome": expected}


def certifications(experiment, home: Path, fingerprint: str, label: str) -> bytes:
    listing = run_gpg(home, ["--with-colons", "--list-sigs", fingerprint])
    (experiment.artifacts / f"{label}-certifications.colons").write_bytes(listing.stdout)
    checked = run_gpg(home, ["--check-sigs", fingerprint])
    (experiment.artifacts / f"{label}-checked-certifications.txt").write_bytes(checked.stdout)
    return listing.stdout


def contains_certification(listing: bytes, signer: str) -> bool:
    # Key IDs are used only to locate a known fixture's certification record,
    # not to authenticate an unknown user's identity.
    return any(len(fields) > 4 and fields[0] == "sig" and fields[4] == signer[-16:]
               for fields in (line.split(":") for line in listing.decode().splitlines()))


def write_rows(path: Path, rows: list[dict]) -> None:
    columns = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def experiment_a(experiment) -> list[dict]:
    impl = experiment.implementation
    alice = fresh_persona(experiment, "alice", "aa")
    impl.import_key(alice, public_key(experiment, "bob"))
    impl.certify_key(alice, experiment.fpr("alice"), experiment.fpr("bob"), local=True)
    local = certifications(experiment, alice, experiment.fpr("bob"), "A-local")
    require(contains_certification(local, experiment.fpr("alice")), "Create an actual local certification")
    exported = experiment.artifacts / "A-bob-public-export.asc"
    impl.export_public_key(alice, experiment.fpr("bob"), exported)
    recipient = experiment.observer("ap", ("alice",))
    impl.import_key(recipient, exported)
    forwarded = certifications(experiment, recipient, experiment.fpr("bob"), "A-export")
    require(not contains_certification(forwarded, experiment.fpr("alice")),
            "A local certification must not accompany a normal public export")
    trust_policy(experiment, alice, "A")
    rows = []
    for level in OWNERTRUST:
        impl.set_ownertrust(alice, experiment.fpr("bob"), level)
        row = {"experiment": "A", "bob_ownertrust": level,
               "bob_ownertrust_value": ownertrust(experiment, alice, experiment.fpr("bob"), level, f"A-{level}")}
        row.update(validity(experiment, alice, experiment.fpr("bob"), "bob", "full", f"A-{level}"))
        rows.append(row)
    return rows


def experiment_b(experiment) -> list[dict]:
    impl = experiment.implementation
    alice = fresh_persona(experiment, "alice", "ba")
    bob = fresh_persona(experiment, "bob", "bb")
    for name in ("bob", "charlie"):
        impl.import_key(alice, public_key(experiment, name))
    impl.certify_key(alice, experiment.fpr("alice"), experiment.fpr("bob"), local=True)
    impl.import_key(bob, public_key(experiment, "charlie"))
    impl.certify_key(bob, experiment.fpr("bob"), experiment.fpr("charlie"))
    exported = experiment.artifacts / "B-charlie-certified-by-bob.asc"
    impl.export_public_key(bob, experiment.fpr("charlie"), exported)
    impl.import_key(alice, exported)
    listed = certifications(experiment, alice, experiment.fpr("charlie"), "B")
    require(contains_certification(listed, experiment.fpr("bob")), "Export Bob's actual certification")
    trust_policy(experiment, alice, "B")
    rows = []
    for level in OWNERTRUST:
        impl.set_ownertrust(alice, experiment.fpr("bob"), level)
        expected = {"unknown": "insufficient", "never": "insufficient",
                    "marginal": "marginal", "full": "full"}[level]
        row = {"experiment": "B", "bob_ownertrust": level,
               "bob_ownertrust_value": ownertrust(experiment, alice, experiment.fpr("bob"), level, f"B-{level}")}
        row.update(validity(experiment, alice, experiment.fpr("bob"), "bob", "full", f"B-{level}"))
        row.update(validity(experiment, alice, experiment.fpr("charlie"), "charlie", expected, f"B-{level}"))
        rows.append(row)
    target = experiment.artifacts / "B-to-valid-charlie.gpg"
    impl.encrypt_file(alice, [experiment.fpr("charlie")], experiment.notice, target)
    impl.decrypt_file(experiment.actor("charlie"), target, experiment.artifacts / "B-charlie.txt")
    require((experiment.artifacts / "B-charlie.txt").read_bytes() == experiment.notice.read_bytes(),
            "The established PGP certification path must permit ordinary encryption")
    return rows


def experiment_c(experiment) -> list[dict]:
    impl = experiment.implementation
    alice = fresh_persona(experiment, "alice", "ca")
    bob = fresh_persona(experiment, "bob", "cb")
    second = new_persona(experiment, "i2", "Introducer Two <introducer2@lab05.test>")
    third = new_persona(experiment, "i3", "Introducer Three <introducer3@lab05.test>")
    introducers = [(bob, experiment.fpr("bob"), public_key(experiment, "bob")), second, third]
    require(len({fingerprint for _, fingerprint, _ in introducers}) == 3,
            "Use three distinct introducers, not three copies of one certification")
    impl.import_key(alice, public_key(experiment, "charlie"))
    exported_certificates = []
    for index, (home, fingerprint, exported_key) in enumerate(introducers, 1):
        impl.import_key(alice, exported_key)
        impl.certify_key(alice, experiment.fpr("alice"), fingerprint, local=True)
        impl.set_ownertrust(alice, fingerprint, "marginal")
        validity(experiment, alice, fingerprint, f"introducer{index}", "full", f"C-introducer-{index}")
        ownertrust(experiment, alice, fingerprint, "marginal", f"C-introducer-{index}")
        impl.import_key(home, public_key(experiment, "charlie"))
        impl.certify_key(home, fingerprint, experiment.fpr("charlie"))
        certified = experiment.artifacts / f"C-charlie-certified-by-{index}.asc"
        impl.export_public_key(home, experiment.fpr("charlie"), certified)
        exported_certificates.append(certified)
    trust_policy(experiment, alice, "C")
    rows = []
    for index, certified in enumerate(exported_certificates, 1):
        impl.import_key(alice, certified)
        run_gpg(alice, ["--check-trustdb"])
        expected = "full" if index == 3 else "marginal"
        row = {"experiment": "C", "valid_marginal_introducers": index,
               "introducer_ownertrust_value": "4", "target_uid": "Charlie <charlie@lab05.test>"}
        row.update(validity(experiment, alice, experiment.fpr("charlie"), "charlie", expected, f"C-{index}"))
        listed = certifications(experiment, alice, experiment.fpr("charlie"), f"C-{index}")
        require(all(contains_certification(listed, fingerprint)
                    for _, fingerprint, _ in introducers[:index]),
                "The observed threshold requires distinct actual certification signatures")
        rows.append(row)
    return rows


def experiment_d(experiment) -> list[dict]:
    impl = experiment.implementation
    alice = fresh_persona(experiment, "alice", "da")
    bob = fresh_persona(experiment, "bob", "db")
    charlie = fresh_persona(experiment, "charlie", "dc")
    _, dave_fingerprint, dave_public = new_persona(experiment, "dv", "Dave <dave@lab05.test>")
    for path in (public_key(experiment, "bob"), public_key(experiment, "charlie"), dave_public):
        impl.import_key(alice, path)
    impl.certify_key(alice, experiment.fpr("alice"), experiment.fpr("bob"), local=True)
    impl.set_ownertrust(alice, experiment.fpr("bob"), "full")
    impl.import_key(bob, public_key(experiment, "charlie"))
    impl.certify_key(bob, experiment.fpr("bob"), experiment.fpr("charlie"))
    certified_charlie = experiment.artifacts / "D-charlie-certified-by-bob.asc"
    impl.export_public_key(bob, experiment.fpr("charlie"), certified_charlie)
    impl.import_key(alice, certified_charlie)
    impl.import_key(charlie, dave_public)
    impl.certify_key(charlie, experiment.fpr("charlie"), dave_fingerprint)
    certified_dave = experiment.artifacts / "D-dave-certified-by-charlie.asc"
    impl.export_public_key(charlie, dave_fingerprint, certified_dave)
    impl.import_key(alice, certified_dave)
    certifications(experiment, alice, experiment.fpr("charlie"), "D-charlie")
    certifications(experiment, alice, dave_fingerprint, "D-dave")
    trust_policy(experiment, alice, "D")
    rows = []
    for level in ("unknown", "full"):
        impl.set_ownertrust(alice, experiment.fpr("charlie"), level)
        expected = "insufficient" if level == "unknown" else "full"
        row = {"experiment": "D", "bob_ownertrust": "full",
               "bob_ownertrust_value": ownertrust(experiment, alice, experiment.fpr("bob"), "full", f"D-{level}-bob"),
               "charlie_ownertrust": level,
               "charlie_ownertrust_value": ownertrust(experiment, alice, experiment.fpr("charlie"), level, f"D-{level}-charlie")}
        row.update(validity(experiment, alice, experiment.fpr("bob"), "bob", "full", f"D-{level}"))
        row.update(validity(experiment, alice, experiment.fpr("charlie"), "charlie", "full", f"D-{level}"))
        row.update(validity(experiment, alice, dave_fingerprint, "dave", expected, f"D-{level}"))
        rows.append(row)
    return rows


def check(implementation, workspace: Path) -> dict:
    with Experiment(PART, implementation, workspace) as experiment:
        cases = [
            ("direct-certification.csv", experiment_a),
            ("indirect-validation.csv", experiment_b),
            ("marginal-introducers.csv", experiment_c),
            ("multi-depth-chain.csv", experiment_d),
        ]
        combined = []
        for filename, operation in cases:
            rows = operation(experiment)
            write_rows(experiment.artifacts / filename, rows)
            combined.extend(rows)
        write_rows(experiment.artifacts / "trust-results.csv", combined)
        return {"experiments": "A,B,C,D", "measurement_rows": len(combined),
                "independent_keyrings": True, "local_certifications_stay_local": True,
                "three_marginal_introducers_checked": True, "multi_depth_chain_checked": True,
                "pgp_policy_encrypts_to_valid_charlie": True, "artifacts": str(experiment.artifacts)}


def main() -> int:
    from labs.lab05.check import run_cli
    return run_cli(PART, checker=check)


if __name__ == "__main__":
    raise SystemExit(main())

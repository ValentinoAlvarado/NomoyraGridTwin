# Nomoyra Canonical Contracts

Versioned JSON Schema contracts shared by the product UI, API, Edge acquisition, Twin Core, model services, simulation orchestration and supervisory command path.

Contract version: 1.0.0 (initial draft). Status: schema baseline requiring domain review before production integration.

## Schema inventory

The single Draft 2020-12 schema contains definitions for Asset, Signal, Measurement Event, Model Manifest, Command Intent, Authorized Command Envelope and Command Result. Examples and executable validation tests are included.

## Core rules

- IDs accept UUID or ULID; do not derive identifiers from display names, IPs or scene paths.
- Persist UTC timestamps and preserve device, acquisition and receive timestamps separately.
- Measurement events require explicit quality and provenance.
- MEASURED, OEM_REPORTED, ESTIMATED, FORECAST, SIMULATED and COMMANDED are distinct provenance classes.
- Measurements carry units; signal definitions carry sign direction and AC/DC/phase semantics where relevant.
- A command intent is not an authorized command. Only an authorized envelope enters the restricted Edge command path.
- Envelopes include approval, sequence, expiry, constraint snapshot, OEM map/profile binding and integrity reference.
- Never put credentials, private keys or device passwords in contracts.
- Schema validation does not prove freshness, expiry ordering, RBAC, sequence monotonicity, physical limits, signatures or safety. Runtime services must enforce these invariants.

## Validation in PowerShell

From the repository root, using Python 3.12 or newer:

    py -3.12 -m venv .venv-contracts
    .\.venv-contracts\Scripts\Activate.ps1
    python -m pip install -r packages/contracts/requirements-test.txt
    python -m unittest discover -s packages/contracts/tests -v

These examples are fixtures, not actual measurements, approved setpoints or executable hardware commands.

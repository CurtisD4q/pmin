# Layering

Modules (function, engine, wrap and frameworks) may use only the foundation: min-base, min-sys, min-kit, min-tools and min-contracts. Programs wire modules together. This file lists every module that still requires another module; it is written by `scripts/sync-catalogue.py` and should end empty.

Nothing left: every module uses only the foundation.

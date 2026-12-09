---
name: fmc-cross-fmc-objects
description: Use when writing or changing a script in this repo that takes objects, rules, routes or interfaces exported from one FMC (JSON/CSV backup or a second FMC connection) and creates them on another FMC. Covers re-linking object references to destination UUIDs with utils.resolve_object_by_name instead of writing a new lookup.
---

# Re-linking object references across FMCs

Object UUIDs are not portable between FMC instances. Any payload built from an
export (NAT rules, static routes, sub-interfaces, ACP rules, groups...) carries
references like `{"type": "Host", "id": "<source uuid>", "name": "h1"}` that must
be re-pointed at the object with the same name on the destination FMC.

**Never write a new lookup for this.** Use the shared helper in `utils.py`.

## The helper

```python
utils.resolve_object_by_name(fmc, obj_ref, cache) -> Optional[Dict[str, str]]
```

- `fmc`: connected **destination** FMC (`utils.fmc_connect(...)`).
- `obj_ref`: the exported reference; needs `type` and `name` (the source `id` is ignored).
- `cache`: one dict created per run and passed to every call. Results, failures
  included, are cached per `(type, name)`, so an object shared by many rules is
  looked up once.
- Returns `{"type", "id", "name"}` with the destination UUID, or `None` if the
  reference has no type/name, the type is unsupported, or the object isn't on
  the destination. It already logs the reason, so callers only add context.

Supported types live in `utils.OBJECT_TYPE_TO_CLIENT_ATTR` (keyed by lower-cased
`type` -> `fmc.object.<attr>`): host, network, networkgroup, range, fqdn,
securityzone, interfacegroup, slamonitor, protocolportobject, ipv4addresspool,
ipv6addresspool. **If a new script needs another object type, add it to that map
rather than special-casing it in the script.**

## Pattern for a new script

Follow the wrapper the existing scripts use (for example
`Scripts/migrate_ftd_policy_nat_manualrules_from_json.py`): a small local
function that adds record/field context to the log and collects the misses.

```python
CacheT = Dict[Tuple[str, str], Optional[Dict[str, str]]]

def resolve_object(fmc_dst, obj_ref, field_label, rec_desc, missing, cache: CacheT):
    resolved = utils.resolve_object_by_name(fmc_dst, obj_ref, cache)
    if resolved is None:
        logger.error("[%s] Could not resolve field '%s' on destination FMC: %s",
                     rec_desc, field_label, obj_ref)
        missing.append((obj_ref.get("type") or "Unknown", obj_ref.get("name") or "Unknown"))
    return resolved

def main():
    fmc_dst = utils.fmc_connect(*utils.prompt_fmc_credentials())
    lookup_cache: CacheT = {}
    missing_objects: Set[Tuple[str, str]] = set()
    for i, rec in enumerate(records, start=1):
        rec_missing: List[Tuple[str, str]] = []
        payload = build_payload(fmc_dst, rec, f"Record #{i}", rec_missing, lookup_cache)
        if payload is None:          # any unresolved reference -> skip the record
            missing_objects.update(rec_missing)
            continue
        ...
    # At the end, log every missing (type, name) so the user knows what to create first.
```

When building the payload, copy only the fields the create API accepts (never
`id`, `links`, `metadata`), resolve every nested reference, and return `None`
if any of them failed so the record is skipped instead of half-created.

## Related helpers already in utils.py

- `utils.build_static_route_payload(fmc, route, cache, missing)`: complete IPv4
  static route payload with selectedNetworks, gateway object and SLA monitor
  re-linked. Use it for any route import instead of rebuilding the payload.
- `utils.fmc_connect`, `utils.prompt_fmc_credentials`, `utils.load_routes_from_json`,
  `utils.load_uuids_from_csv`, `utils.read_csv_file`, `utils.write_csv`,
  `utils.save_json_to_file`.

## When NOT to use it

- The script must **create** a missing object on the destination (find-or-create,
  copying it from the source FMC). See `Scripts/import_objects_inventory_to_fmc.py`
  and `Scripts/migrate_ftd_ipv4_static_routes_using_two_fmc*.py`.
- The reference is to a **device-level** item (physical/EtherChannel/sub-interface,
  virtual router). Those live under `fmc.device.devicerecord.*` with the device
  UUID as container, not under `fmc.object`.

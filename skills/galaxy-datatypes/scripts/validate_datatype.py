#!/usr/bin/env python3
"""Validate a Galaxy datatypes_conf.xml (and a datatype's registration) without starting Galaxy.

Galaxy has no standalone validator for datatypes_conf files: problems surface
only as swallowed log records during `Registry.load_datatypes` at startup. This
script replays that load with log capture, inspects one extension's status, and
runs the real sniff pipeline on a sample file.

Run it with a Python that can import Galaxy (its venv), e.g.:

    $GALAXY_ROOT/.venv/bin/python validate_datatype.py --sample
    $GALAXY_ROOT/.venv/bin/python validate_datatype.py --sample --extension myformat
    $GALAXY_ROOT/.venv/bin/python validate_datatype.py --sniff /path/to/sample.myformat
    $GALAXY_ROOT/.venv/bin/python validate_datatype.py --conf config/datatypes_conf.xml

Exit codes: 0 clean, 1 load/configuration errors (or warnings with --strict), 2 usage.
"""

import argparse
import logging
import os
import sys


class ListLogHandler(logging.Handler):
    """Collect galaxy log records emitted during config load (the swallowed errors)."""

    def __init__(self):
        super().__init__(level=logging.WARNING)
        self.records = []

    def emit(self, record):
        self.records.append(record)


def find_galaxy_root(raw):
    root = os.path.abspath(os.path.expanduser(raw))
    if not os.path.isdir(os.path.join(root, "lib", "galaxy")):
        sys.exit(f"error: {raw} does not look like a Galaxy checkout (no lib/galaxy). Set --root or $GALAXY_ROOT.")
    return root


def load_registry(root, conf_path, handler):
    # A Galaxy dev checkout provides the `galaxy` package from <root>/lib on
    # sys.path (same as pytest.ini's pythonpath=lib), not from site-packages.
    lib_dir = os.path.join(root, "lib")
    if lib_dir not in sys.path:
        sys.path.insert(0, lib_dir)
    try:
        from galaxy.datatypes.registry import ConfigurationError, Registry
        from galaxy.util.bunch import Bunch
    except ImportError as e:
        sys.exit(
            f"error: cannot import galaxy ({e}).\n"
            "Run this with the Python from your Galaxy virtualenv, e.g. "
            "$GALAXY_ROOT/.venv/bin/python, or install Galaxy's dependencies."
        )

    galaxy_logger = logging.getLogger("galaxy")
    galaxy_logger.addHandler(handler)

    config = Bunch(sniff_compressed_dynamic_datatypes_default=True)
    registry = Registry(config)
    try:
        registry.load_datatypes(
            root_dir=root,
            config=conf_path,
            override=True,
            use_converters=False,
            use_display_applications=False,
            use_build_sites=False,
        )
    except ConfigurationError as e:
        return None, [f"ConfigurationError: {e}"]
    except Exception as e:  # noqa: BLE001 — a validator must report any load failure, not crash on it
        return None, [f"{type(e).__name__} during load: {e}"]
    return registry, []


def report_logged(handler, strict, warnings_out):
    ok = True
    for record in handler.records:
        kind = "ERROR" if record.levelno >= logging.ERROR else "WARNING"
        msg = f"{kind} from galaxy logs during load [{record.name}]: {record.getMessage()}"
        if record.exc_info:
            exc_type, exc_value, _ = record.exc_info
            msg += f" ({exc_type.__name__}: {exc_value})"
        print(f"  - {msg}")
        if kind == "ERROR" or strict:
            ok = False
            warnings_out.append(msg)
    return ok


def check_extension(registry, ext):
    print(f"Extension: {ext}")
    datatype = registry.get_datatype_by_extension(ext)
    if datatype is None:
        print("  registered: no")
        # distinguish "not registered" from "registered under different case"
        alt = registry.get_datatype_by_extension(ext.lower())
        if alt is not None:
            print(f"  note: '{ext.lower()}' IS registered — extensions are lowercased at load.")
        return True
    cls = type(datatype)
    class_str = f"{cls.__module__}:{cls.__name__}"
    print(f"  registered: yes ({class_str})")
    print(f"  subclass (dynamic, never sniffed directly): {datatype.is_subclass}")
    print(f"  display_in_upload (in upload_file_formats): {ext in registry.upload_file_formats}")
    has_sniff = hasattr(datatype, "sniff")
    print(f"  has sniff method: {has_sniff}")

    explicit = {e.attrib.get("type") for e in registry.sniffer_elems}
    listed = f"{cls.__module__}:{cls.__name__}" in explicit
    order_index = next((i for i, d in enumerate(registry.sniff_order) if type(d) is cls), None)
    if has_sniff:
        print(f"  in explicit <sniffers>: {listed}")
        if order_index is None:
            print("  WARNING: has a sniffer but is NOT in sniff_order (subclass/auto-compressed?)")
        else:
            print(f"  sniff_order position: {order_index + 1} of {len(registry.sniff_order)}")
            if not listed and order_index > 0:
                print(
                    "  WARNING: reached sniff_order only via the auto-append tail "
                    "(registry.py append_to_sniff_order) — it runs after ALL explicit "
                    "sniffers and may lose files to looser formats earlier. Add an "
                    "explicit <sniffer> at the right rigidity position."
                )
    else:
        print("  note: not snifffable — only usable via file extension or explicit type choice")
    return True


def sniff_file(registry, root, path):
    from galaxy.datatypes import sniff

    if not os.path.isfile(path):
        sys.exit(f"error: no such file: {path}")
    print(f"Sniff: {path}")
    by_name = registry.get_datatype_from_filename(os.path.basename(path))
    print(f"  by filename (extensions/infer_from): {by_name.file_ext if by_name else None}")
    ext = sniff.guess_ext(path, registry.sniff_order)
    print(f"  by content (guess_ext over sniff_order): {ext}")
    datatype = registry.get_datatype_by_extension(ext) if ext else None
    if datatype is not None:
        cls = type(datatype)
        print(f"  detected class: {cls.__module__}:{cls.__name__}")
    return ext


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=os.environ.get("GALAXY_ROOT", "~/dev/galaxy"),
                        help="Galaxy checkout root (default: $GALAXY_ROOT or ~/dev/galaxy)")
    conf = parser.add_mutually_exclusive_group()
    conf.add_argument("--conf", help="path to a datatypes_conf.xml to validate")
    conf.add_argument("--sample", action="store_true",
                      help="validate the Galaxy-shipped sample config instead")
    parser.add_argument("--extension", help="report registration/sniffer status for this extension")
    parser.add_argument("--sniff", metavar="FILE", help="run the real sniff pipeline on FILE and report the detected type")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors (exit 1)")
    args = parser.parse_args()

    root = find_galaxy_root(args.root)
    if args.conf:
        conf_path = os.path.abspath(os.path.expanduser(args.conf))
        if not os.path.isfile(conf_path):
            sys.exit(f"error: no such conf file: {conf_path}")
    else:
        conf_path = os.path.join(root, "lib", "galaxy", "config", "sample", "datatypes_conf.xml.sample")

    handler = ListLogHandler()
    registry, errors = load_registry(root, conf_path, handler)

    print(f"Galaxy root : {root}")
    print(f"Config      : {conf_path}")
    ok = True
    if errors:
        for e in errors:
            print(f"  - {e}")
        ok = False

    print("Log records during load (Galaxy normally swallows these at WARNING/ERROR):")
    if handler.records:
        ok = report_logged(handler, args.strict, errors) and ok
    else:
        print("  (none)")

    if registry is None:
        sys.exit(1)
    print(f"Loaded      : {len(registry.datatypes_by_extension)} extensions, "
          f"{len(registry.sniff_order)} sniffers in order")

    if args.extension:
        check_extension(registry, args.extension.lower())
    if args.sniff:
        detected = sniff_file(registry, root, args.sniff)
        if detected is None:
            print("  note: nothing sniffed it — uploads of this file fall back by filename/extension")
    if not ok:
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()

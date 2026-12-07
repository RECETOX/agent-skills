#!/usr/bin/env python3
"""Generate a modern-style Galaxy datatype skeleton (class + conf snippets + unit test).

Stages files in an output directory (default /tmp/scaffold-<ext>) — nothing is
written into Galaxy unless --install is passed. The datatypes_conf.xml entries
are always only *printed* (and saved to conf_snippets.txt) because their
placement inside the file is a manual decision (sniffer ordering = rigidity).

Examples:
    python3 scaffold_datatype.py --class MyFormat --ext myformat --base binary --sniffable
    python3 scaffold_datatype.py --class MyTable --ext mytable --base tabular \\
        --composite auto_primary_file --component results.txt --component plot.pdf:optional
"""

import argparse
import os
import re
import shutil
import sys

SNAKE_RE = re.compile(r"(?<!^)(?=[A-Z])")


def snake(name):
    return SNAKE_RE.sub("_", name).lower()


BASE_IMPORTS = {
    "text": "from galaxy.datatypes.data import Text",
    "tabular": "from galaxy.datatypes.tabular import Tabular",
    "binary": "from galaxy.datatypes.binary import Binary",
    "data": "from galaxy.datatypes.data import Data",
}
BASE_PARENT = {"text": "Text", "tabular": "Tabular", "binary": "Binary", "data": "Data"}


def sniff_methods(args):
    if not args.sniffable:
        return ""
    if args.base == "binary":
        body = (
            '        # TODO: replace with real magic bytes / header check for the format.\n'
            '        # Never read the whole file; FilePrefix already holds one header buffer.\n'
            '        return file_prefix.startswith_bytes(b"CHANGE_ME_MAGIC_BYTES")\n'
        )
    else:
        body = (
            "        # TODO: replace with a real first-line signature check.\n"
            "        try:\n"
            "            first_line = next(file_prefix.line_iterator())\n"
            "        except StopIteration:\n"
            "            return False\n"
            '        return first_line.startswith("CHANGE_ME_SIGNATURE")\n'
        )
    return (
        "\n    def sniff_prefix(self, file_prefix):\n" + body
    )


def doctest_block(args):
    if not args.sniffable:
        return ""
    return (
        f"\n\n        TODO: keep these fixtures small and real; they run in CI.\n"
        f"        >>> from galaxy.datatypes.sniff import get_test_fname\n"
        f"        >>> fname = get_test_fname('1.{args.ext}')\n"
        f"        >>> {args.cls}().sniff(fname)\n"
        f"        True\n"
        f"        >>> fname = get_test_fname('1.not_{args.ext}.txt')  # TODO negative fixture\n"
        f"        >>> {args.cls}().sniff(fname)\n"
        f"        False"
    )


CLASS_TEMPLATE = '''"""Scaffold for the {ext} datatype — TODO: move this class into the existing
module of its family (sequence.py / interval.py / tabular.py / text.py /
binary.py / ...) and delete this file. See references/architecture.md."""

{imports}


{decorator}class {cls}({parent}):
    """TODO: one-line format description.{doctest}
    """
{composite_head}
    file_ext = "{ext}"
{binary_flag}{edam_line}
    # TODO: metadata ONLY if tools consume it (production checklist). Example:
    # MetadataElement(name="n_records", desc="Number of records", default=0,
    #                 readonly=True, visible=True)
{composite_init}{sniffing}
    # TODO: implement set_meta(self, dataset, **kwd) to fill the metadata above
    # TODO: implement set_peek(self, dataset, is_multi_byte=False) for a useful
    # blurb; always handle `dataset.dataset.purged` like Text/Binary do.
{generate_primary}'''

GENERATE_PRIMARY_AUTO = '''
    def generate_primary_file(self, dataset=None):
        """Called only at upload to create the primary (index) file."""
        rval = [
            (
                f"<html><head><title>Files for Composite Dataset ({self.file_ext})</title></head>"
                "<p/>This composite dataset is composed of the following files:<p/><ul>"
            )
        ]
        for composite_name, composite_file in self.get_composite_files(dataset=dataset).items():
            opt_text = " (optional)" if composite_file.optional else ""
            rval.append(f'<li><a href="{composite_name}">{composite_name}</a>{opt_text}')
        rval.append("</ul></html>")
        return "\\n".join(rval)
'''


def build_class(args):
    imports = [BASE_IMPORTS[args.base]]
    if args.sniffable:
        imports.append("from galaxy.datatypes.sniff import build_sniff_from_prefix")
    imports = sorted(set(imports))
    decorator = "@build_sniff_from_prefix\n" if args.sniffable else ""
    binary_flag = ""
    if args.base == "data":
        binary_flag = "    is_binary = False  # Data defaults to True — set explicitly for textual formats\n"
    edam_line = f'    edam_format = "{args.edam}"  # verify at https://edamontology.org — never invent\n' if args.edam else \
                "    # TODO: set edam_format to the real EDAM ontology term (https://edamontology.org)\n"
    composite_head, composite_init, generate_primary = "", "", ""
    if args.composite:
        composite_head = f"\n    composite_type = '{args.composite}'\n"
        composite_init = "\n    def __init__(self, **kwd):\n        super().__init__(**kwd)\n"
        for name, is_binary, optional in args.parsed_components:
            opts = ["is_binary=True"] * is_binary + ["optional=True"] * optional
            tail = (", " + ", ".join(opts)) if opts else ""
            composite_init += f"        self.add_composite_file({name!r}{tail})\n"
        if args.composite == "auto_primary_file":
            generate_primary = GENERATE_PRIMARY_AUTO
    return CLASS_TEMPLATE.format(
        ext=args.ext,
        imports="\n".join(imports),
        decorator=decorator,
        cls=args.cls,
        parent=BASE_PARENT[args.base],
        doctest=doctest_block(args),
        composite_head=composite_head,
        binary_flag=binary_flag,
        edam_line=edam_line,
        composite_init=composite_init,
        sniffing=sniff_methods(args),
        generate_primary=generate_primary,
    )


TEST_TEMPLATE = '''"""Unit tests for {cls} — run with: pytest test/unit/data/datatypes/test_{mod}.py"""

from galaxy.datatypes.{module} import {cls}

from .util import (
    get_dataset,
    get_input_files,
)


{sniff_test}def test_{snake}_set_meta():
    with get_input_files("1.{ext}") as input_files, get_dataset(input_files[0]) as dataset:
        {cls}().set_meta(dataset)
        # TODO: assert metadata, e.g.:
        # assert dataset.metadata.n_records == 3
'''

SNIFF_TEST = '''def test_{snake}_sniff():
    datatype = {cls}()
    with get_input_files("1.{ext}", "1.not_{ext}.txt") as (good, bad):
        assert datatype.sniff(good) is True
        assert datatype.sniff(bad) is False


'''

CONF_TEMPLATE = '''Add to lib/galaxy/config/sample/datatypes_conf.xml.sample
(or your instance's datatypes_conf.xml for local testing):

  <!-- inside <registration ...>, grouped near related formats -->
  <datatype extension="{ext}" type="galaxy.datatypes.{module}:{cls}"
            display_in_upload="true"
            description="TODO: one-line description." />

  <!-- inside <sniffers> — ORDER IS PRIORITY: most rigidly defined formats
       first; a loose sniffer placed early steals detections from later ones.
       Skip if the datatype is not snifffable. -->
  <sniffer type="galaxy.datatypes.{module}:{cls}"/>

Then validate without starting Galaxy:
  $GALAXY_ROOT/.venv/bin/python <skill>/scripts/validate_datatype.py \\
      --conf $GALAXY_ROOT/config/datatypes_conf.xml --extension {ext}
'''

NEXT_STEPS = '''Next steps (see SKILL.md for the full workflow):
1. Move the class into the existing module of its family; fix the module name
   in all generated files (conf snippets, import in test).
2. Replace every CHANGE_ME/TODO; verify the EDAM term at https://edamontology.org.
3. Add real fixtures to $GALAXY_ROOT/lib/galaxy/datatypes/test/ named
   1.{ext} (+ a similar negative fixture). Fixtures are auto-enrolled in
   test/integration/test_datatype_upload.py.
4. Mirror the conf snippets into the sample conf (upstream PR) and/or your
   local instance config; place the <sniffer> at the correct rigidity position.
5. Validate: validate_datatype.py --conf <your conf> --extension {ext}
   and --sniff <your fixture>.
6. Test: pytest test/unit/data/datatypes/test_{mod}.py and
   pytest --doctest-modules lib/galaxy/datatypes/<module>.py
   Then: tox -e lint && tox -e mypy.
'''


def parse_components(raw):
    parsed = []
    for item in raw:
        parts = item.split(":")
        name = parts[0]
        if not name:
            sys.exit(f"error: empty component name in {item!r}")
        flags = parts[1:]
        unknown = [f for f in flags if f not in ("binary", "optional")]
        if unknown:
            sys.exit(f"error: unknown component flag(s) {unknown} in {item!r}; use binary/optional")
        parsed.append((name, "binary" in flags, "optional" in flags))
    return parsed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--class", dest="cls", required=True, metavar="NAME")
    parser.add_argument("--ext", required=True, help="file extension, e.g. myformat")
    parser.add_argument("--base", default="text", choices=sorted(BASE_IMPORTS))
    parser.add_argument("--sniffable", action="store_true")
    parser.add_argument("--edam", help="EDAM format id, e.g. format_3650 (verify it exists!)")
    parser.add_argument("--module", help="target module name in lib/galaxy/datatypes/ "
                        "(default: derived from class name; prefer an existing family module)")
    parser.add_argument("--composite", choices=["basic", "auto_primary_file"])
    parser.add_argument("--component", action="append", default=[],
                        help="repeatable: name[:binary][:optional], e.g. results.pdf:optional")
    parser.add_argument("--out", default=None, help="staging dir (default /tmp/scaffold-<ext>)")
    parser.add_argument("--install", action="store_true",
                        help="also copy files into $GALAXY_ROOT (new files only; conf is never edited automatically)")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9][a-z0-9_.-]*", args.ext):
        sys.exit("error: --ext must be lowercase letters/digits/_/-/. (Galaxy lowercases extensions at load)")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", args.cls):
        sys.exit("error: --class must be a valid Python class name")
    args.parsed_components = parse_components(args.component)
    if args.component and not args.composite:
        sys.exit("error: --component requires --composite")

    module = args.module or snake(args.cls)
    out = os.path.abspath(os.path.expanduser(args.out or f"/tmp/scaffold-{args.ext}"))
    os.makedirs(out, exist_ok=True)

    class_file = os.path.join(out, f"{module}.py")
    test_file = os.path.join(out, f"test_{module}.py")
    conf_file = os.path.join(out, "conf_snippets.txt")
    sniff_test = SNIFF_TEST.format(snake=snake(args.ext), cls=args.cls, ext=args.ext) if args.sniffable else ""

    with open(class_file, "w") as fh:
        fh.write(build_class(args))
    with open(test_file, "w") as fh:
        fh.write(TEST_TEMPLATE.format(cls=args.cls, module=module, ext=args.ext,
                                      snake=snake(args.ext), mod=module, sniff_test=sniff_test))
    with open(conf_file, "w") as fh:
        fh.write(CONF_TEMPLATE.format(cls=args.cls, module=module, ext=args.ext))
    with open(os.path.join(out, "NEXT_STEPS.txt"), "w") as fh:
        fh.write(NEXT_STEPS.format(ext=args.ext, mod=module))

    print(f"Staged: {class_file}\n        {test_file}\n        {conf_file}\n        NEXT_STEPS.txt")
    with open(conf_file) as conf_fh:
        print("\n--- conf snippets ---\n" + conf_fh.read())

    if args.install:
        root = os.environ.get("GALAXY_ROOT", "~/dev/galaxy")
        root = os.path.abspath(os.path.expanduser(root))
        targets = [
            (class_file, os.path.join(root, "lib", "galaxy", "datatypes", f"{module}.py")),
            (test_file, os.path.join(root, "test", "unit", "data", "datatypes", f"test_{module}.py")),
        ]
        for src, dst in targets:
            if os.path.exists(dst):
                print(f"SKIP (exists, refusing to overwrite): {dst}")
            else:
                shutil.copyfile(src, dst)
                print(f"Installed: {dst}")
        print("Remember: edit datatypes_conf.xml by hand (snippets above).")


if __name__ == "__main__":
    main()

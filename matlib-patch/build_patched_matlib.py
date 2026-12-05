#!/usr/bin/env python3
"""Rebuild the patched matlib-all jar used by LogiTech's 26.x port.

The upstream matlib release 344aa5f cannot run on Minecraft 26.x for two reasons:

1. ``me.matl114.matlib.utils.CraftUtils`` reflects
   ``CraftItemStack.asCraftCopy(ItemStack)``, which Paper removed in 1.21.9.
   The static initialiser then dies with a NullPointerException.
2. ``me.matl114.matlib.utils.version.Version`` does not recognise the
   ``26.x`` version string, so ``VersionedRegistry`` falls back to its
   plain ``Default`` registry without the legacy id remappings
   (SCUTE -> TURTLE_SCUTE, ...).

``matlib-patch/src`` contains patched copies of those classes. This script
compiles them against paper-api 26.x plus the pristine matlib-all jar and
writes the resulting classes into ``libs/matlib-all-344aa5f-patched.jar``
(the shaded LogiTech jar relocates ``me.matl114.matlib`` to
``me.matl114.libs.matlib`` as usual).

Usage:
    python build_patched_matlib.py [--m2 PATH] [--javac PATH] [--libs PATH]

Afterwards install the jar into the local Maven repository:

    mvn install:install-file \
        -Dfile=libs/matlib-all-344aa5f-patched.jar \
        -DpomFile=libs/matlib-all-patched-pom.xml
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)  # LogiTech-26/

# classpath patterns relative to the Maven repository
CLASSPATH_PATTERNS = [
    "io/papermc/paper/paper-api/*/paper-api-*.jar",
    "com/github/m1919810/matlib/matlib-all/344aa5f/matlib-all-344aa5f.jar",
    "org/projectlombok/lombok/1.18.48/lombok-1.18.48.jar",
    "org/jetbrains/annotations/*/annotations-*.jar",
    "com/google/guava/guava/*/guava-*.jar",
    "com/google/guava/failureaccess/*/failureaccess-*.jar",
    "com/google/code/gson/gson/*/gson-*.jar",
    "net/kyori/adventure-api/*/adventure-api-*.jar",
    "net/kyori/adventure-key/*/adventure-key-*.jar",
    "net/kyori/adventure-text-serializer-commons/*/adventure-text-serializer-commons-*.jar",
    "net/kyori/adventure-text-serializer-plain/*/adventure-text-serializer-plain-*.jar",
    "net/kyori/option/*/option-*.jar",
    "org/jspecify/jspecify/*/jspecify-*.jar",
    "org/yaml/snakeyaml/*/snakeyaml-*.jar",
    "org/slf4j/slf4j-api/*/slf4j-api-*.jar",
    "org/apache/logging/log4j/log4j-api/*/log4j-api-*.jar",
    "com/google/code/findbugs/jsr305/*/jsr305-*.jar",
]

SOURCES = ["CraftUtils.java", "Version.java", "VersionedRegistry.java"]
TARGET_JAR = "matlib-all-344aa5f-patched.jar"


def find_one(m2, pattern):
    hits = sorted(glob.glob(os.path.join(m2, pattern.replace("/", os.sep))))
    if not hits:
        sys.exit("missing dependency: %s (looked in %s)" % (pattern, m2))
    return hits[-1]


def as_arg(path):
    """javac @argfiles treat backslashes as escapes - always use forward slashes."""
    return path.replace("\\", "/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--m2", default=os.path.expanduser(os.path.join("~", ".m2", "repository")))
    ap.add_argument("--javac", default=None)
    ap.add_argument("--libs", default=os.path.join(REPO, "libs"))
    args = ap.parse_args()

    javac = args.javac
    if not javac:
        java_home = os.environ.get("JAVA_HOME")
        if not java_home:
            sys.exit("set JAVA_HOME or pass --javac (a JDK 25 javac is required)")
        javac = os.path.join(java_home, "bin", "javac.exe" if os.name == "nt" else "javac")

    classpath = ";".join(as_arg(find_one(args.m2, p)) for p in CLASSPATH_PATTERNS)
    out_dir = os.path.join(HERE, ".build")
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(out_dir)
    sources = [os.path.join(HERE, "src", s) for s in SOURCES]

    args_file = os.path.join(out_dir, "javac.args")
    with open(args_file, "w", encoding="utf-8") as f:
        f.write("--release 21 -proc:full -nowarn -encoding UTF-8\n")
        f.write("-cp %s\n" % classpath)
        f.write("-d %s\n" % as_arg(out_dir))
        for s in sources:
            f.write("%s\n" % as_arg(s))

    print("compiling %d patched matlib sources..." % len(sources))
    rc = subprocess.call([javac, "@" + args_file])
    if rc != 0:
        sys.exit("javac failed with exit code %d" % rc)

    jar = os.path.join(args.libs, TARGET_JAR)
    if not os.path.exists(jar):
        sys.exit("%s not found - copy the pristine matlib-all-344aa5f jar there first" % jar)

    classes = {}
    for root, _dirs, files in os.walk(out_dir):
        for name in files:
            if name.endswith(".class"):
                full = os.path.join(root, name)
                classes[os.path.relpath(full, out_dir).replace("\\", "/")] = open(full, "rb").read()

    with zipfile.ZipFile(jar, "r") as zin:
        entries = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]

    replaced, added = 0, 0
    out = []
    for name, data in entries:
        if name in classes:
            out.append((name, classes.pop(name)))
            replaced += 1
        else:
            out.append((name, data))
    for name, data in classes.items():
        out.append((name, data))
        added += 1

    with zipfile.ZipFile(jar, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in out:
            zout.writestr(name, data)

    print("repacked %s (%d replaced, %d added, %d bytes)" % (jar, replaced, added, os.path.getsize(jar)))
    print()
    print("install it with:")
    print(
        "  mvn install:install-file -Dfile=%s -DpomFile=%s"
        % (jar, os.path.join(args.libs, "matlib-all-patched-pom.xml"))
    )


if __name__ == "__main__":
    main()

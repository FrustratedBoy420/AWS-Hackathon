#!/usr/bin/env bash
# Run from a Git checkout. Use the Android SDK and a modular JDK with javac and jar.
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?Set ANDROID_HOME to the Android SDK directory}"
tools="$ANDROID_HOME/build-tools/35.0.0"
platform="$ANDROID_HOME/platforms/android-35/android.jar"
out="$PWD/out"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
mkdir -p "$out" "$work"/{assets,gen,classes,dex}
# Exact copy of our already public, self-contained sample cookbook.
commit=a0e513886f3f34924ede43b27156411d197707c5
if ! git cat-file -e "$commit:index.html" 2>/dev/null; then
    git fetch origin refs/heads/miraaz-demo
fi
git show "$commit:index.html" > "$work/assets/sample.html"
printf '%s  %s\n' 814a208975cdf22daad2e851a85823feaf94332e277270f56cd305069e0f4d81 "$work/assets/sample.html" | sha256sum -c
"$tools/aapt2" compile --dir res -o "$work/res.zip"
"$tools/aapt2" link -o "$work/app.apk" --manifest AndroidManifest.xml \
    --java "$work/gen" -I "$platform" -A "$work/assets" "$work/res.zip"
java -m jdk.compiler/com.sun.tools.javac.Main -source 8 -target 8 -Xlint:-options -encoding UTF-8 \
    -bootclasspath "$platform:$tools/core-lambda-stubs.jar" -d "$work/classes" src/in/miraaz/mobile/*.java "$work/gen/in/miraaz/mobile/R.java"
java -m jdk.jartool/sun.tools.jar.Main cf "$work/classes.jar" -C "$work/classes" .
"$tools/d8" --release --lib "$platform" --min-api 26 --output "$work/dex" "$work/classes.jar"
java -m jdk.jartool/sun.tools.jar.Main uf "$work/app.apk" -C "$work/dex" classes.dex
"$tools/zipalign" -f 4 "$work/app.apk" "$out/Miraaz-unsigned.apk"
"$tools/zipalign" -c 4 "$out/Miraaz-unsigned.apk"
echo "Created $out/Miraaz-unsigned.apk"

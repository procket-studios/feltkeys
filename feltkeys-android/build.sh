#!/bin/bash
# Makes Feltkeys.apk. Runs in Git Bash on Windows or on Linux. Needs a JDK and the Android SDK (build-tools and platform 34).
# Uses ANDROID_HOME and JAVA_HOME if set, otherwise the copies that come with Unity's Android module.
# key.jks and key.pass (its password) must be here and are never committed: updates only install when signed with that key.
set -e; cd "$(dirname "$0")"
U=$(ls -d "/c/Program Files/Unity/Hub/Editor"/*/Editor/Data/PlaybackEngines/AndroidPlayer 2>/dev/null | tail -1)
SDK=${ANDROID_HOME:-$U/SDK}; JDK=${JAVA_HOME:-$U/OpenJDK}; T=$(ls -d "$SDK"/build-tools/* | tail -1); J=$SDK/platforms/android-34/android.jar
[ -f key.jks ] && [ -f key.pass ] || { echo "key.jks or key.pass is missing"; exit 1; }
# A short folder: on Windows aapt silently leaves out files whose path is over 260 characters.
O=$(mktemp -d); trap 'rm -rf "$O"' EXIT; mkdir -p "$O/c" "$O/assets"; cp -r ../feltkeys/. "$O/assets/"
"$JDK/bin/javac" -encoding UTF-8 -nowarn -source 8 -target 8 -bootclasspath "$J" -d "$O/c" src/app/feltkeys/*.java
"$JDK/bin/java" -cp "$T/lib/d8.jar" com.android.tools.r8.D8 --release --min-api 26 --lib "$J" --output "$O" "$O"/c/app/feltkeys/*.class
"$T/aapt" package -f -M AndroidManifest.xml -S res -A "$O/assets" -I "$J" -0 arsc -0 mp3 -0 woff2 -0 webp -0 jpg -F "$O/u.apk"
(cd "$O" && "$T/aapt" add u.apk classes.dex >/dev/null)
N=$("$T/aapt" list "$O/u.apk" | grep -c '^assets/'); [ "$N" = "$(find ../feltkeys -type f | wc -l | tr -d ' ')" ] || { echo "Files are missing from the APK"; exit 1; }
"$T/zipalign" -f -p 4 "$O/u.apk" "$O/a.apk"
"$JDK/bin/java" -jar "$T/lib/apksigner.jar" sign --ks key.jks --ks-pass file:key.pass --out Feltkeys.apk "$O/a.apk"
"$JDK/bin/java" -jar "$T/lib/apksigner.jar" verify --print-certs Feltkeys.apk | grep -q 'SHA-256 digest: e9ce8b15' || { echo "WRONG SIGNING KEY"; exit 1; }
"$T/zipalign" -c -p 4 Feltkeys.apk && echo "Feltkeys.apk is ready"

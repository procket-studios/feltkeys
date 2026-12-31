#!/bin/bash
# Checks the updater's plain Java parts on a computer. Uses the same tools as build.sh.
set -e; cd "$(dirname "$0")"
U=$(ls -d "/c/Program Files/Unity/Hub/Editor"/*/Editor/Data/PlaybackEngines/AndroidPlayer 2>/dev/null | tail -1)
JDK=${JAVA_HOME:-$U/OpenJDK}; J=${ANDROID_HOME:-$U/SDK}/platforms/android-34/android.jar; case "$(uname)" in MINGW*|MSYS*) J=$(cygpath -w "$J"); P=';';; *) P=:;; esac
rm -rf out; mkdir out; "$JDK/bin/javac" -nowarn -d out -cp "$J" ../feltkeys-android/src/app/feltkeys/*.java java/app/feltkeys/*.java
"$JDK/bin/java" -cp "out$P$J" app.feltkeys.UpdaterTest; rm -rf out

#!/usr/bin/env bash
# Host and phone share the exact same JNI implementation and model format.
set -euo pipefail
cd "$(dirname "$0")/.."
target="${1:-arm64}"
src="${LLAMA_SRC:-$PWD/build/llama.cpp-b6500}"
mkdir -p build
if [[ ! -f "$src/include/llama.h" ]]; then
  test -z "${LLAMA_SRC:-}" || { echo 'Check LLAMA_SRC'; exit 1; }
  curl -fLsS --retry 2 https://codeload.github.com/ggml-org/llama.cpp/tar.gz/refs/tags/b6500 -o build/llama.tar.gz
  echo "f2a188b194f25178460eecda7a7619b34d0b53421588faa2e6f0287a96674f28  build/llama.tar.gz" | sha256sum -c -
  tar -xzf build/llama.tar.gz -C build
fi
args=(-S native -B "build/$target" -G Ninja -DCMAKE_BUILD_TYPE=Release "-DLLAMA_SRC=$src")
if [[ "$target" == arm64 || "$target" == x86_64 || "$target" == arm32 ]]; then
  abi=arm64-v8a; if [[ "$target" == arm32 ]];then abi=armeabi-v7a;fi; if [[ "$target" == x86_64 ]]; then abi=x86_64; fi
  : "${ANDROID_NDK_HOME:?Set ANDROID_NDK_HOME to NDK r27d}"
  args+=("-DCMAKE_TOOLCHAIN_FILE=$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake"
    -DANDROID_ABI="$abi" -DANDROID_PLATFORM=android-26 -DANDROID_STL=c++_static
    -DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON)
elif [[ "$target" == host ]]; then
  : "${JAVA_HOME:?Set JAVA_HOME to a JDK with JNI headers}"
else
  echo 'Choose host, x86_64, arm32 or arm64'; exit 2
fi
cmake "${args[@]}"
cmake --build "build/$target" --target aideal -j "${JOBS:-3}"
if [[ "$target" == arm64 || "$target" == x86_64 || "$target" == arm32 ]]; then
  abi=arm64-v8a; if [[ "$target" == arm32 ]];then abi=armeabi-v7a;fi; if [[ "$target" == x86_64 ]]; then abi=x86_64; fi
  cp "$src/LICENSE" build/llama-license.txt
  cp "$src/licenses/LICENSE-jsonhpp" build/json-license.txt
  "$ANDROID_NDK_HOME"/toolchains/llvm/prebuilt/*/bin/llvm-strip --strip-unneeded \
    -o "build/$target/libaideal-stripped.so" "build/$target/libaideal.so"
fi

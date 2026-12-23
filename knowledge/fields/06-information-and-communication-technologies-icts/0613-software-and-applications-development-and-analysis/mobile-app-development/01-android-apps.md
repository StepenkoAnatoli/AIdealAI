---
title: Building Android apps
subject: 0613/mobile-app-development
order: 1
levels: [3, 6]
sources: [wikipedia-en, wikibooks, mdn]
further_reading: [mit-ocw]
---
# Building Android apps

Android is the most widely used phone operating system in the world, and anyone with an ordinary computer can write apps for it for free. This lesson explains how an Android app is put together: its components, layouts, the lifecycle the system drives it through, permissions, the basics of Java and Kotlin, native C and C++ code through the NDK, and building, signing and publishing. Android changes every year, so the lesson concentrates on stable ideas and dates the facts that may change; check the official Android developer documentation for current details.

## The platform in outline

Android was developed by Google, first shipped on a phone in 2008, and is built on the Linux kernel; most of its source code is published as the Android Open Source Project. Each version of the platform has a public name or number (such as Android 12) and an **API level**, a single integer that identifies the set of programming interfaces it offers: Android 6.0 is API level 23, Android 9 is 28, Android 12 is 31, Android 13 is 33. Apps declare a **minimum SDK** (the oldest API level they run on) and a **target SDK** (the newest level they have been tested against, which switches on that version's newer behaviours).

App code is not compiled straight to the phone's processor instructions. Java and Kotlin source is compiled to JVM bytecode and then converted into **DEX** (Dalvik Executable) bytecode, which runs on the **Android Runtime (ART)**. ART replaced the older Dalvik virtual machine in Android 5.0 and compiles DEX code to machine code, partly ahead of time, for speed. Each app runs in its own process under its own Linux user ID, which **sandboxes** it: an app cannot read another app's private files unless that app shares them.

Developers normally use **Android Studio**, Google's official development environment, with the **Gradle** build system and an **emulator** (a virtual phone) for testing.

## App components and the manifest

An Android app is not one `main` function that runs from start to finish. It is a set of **components** that the system can start separately:

| Component | Purpose | Example |
|---|---|---|
| Activity | one screen the user interacts with | the inbox of a mail app |
| Service | work with no screen of its own | playing music in the background |
| Broadcast receiver | reacts to system-wide announcements | "the phone has finished booting" |
| Content provider | shares structured data with other apps | the contacts database |

Components are started with **intents**, messages that say "do this". An *explicit* intent names a component ("open `DetailActivity`"); an *implicit* intent describes an action ("share this photo"), and the system finds an app that can handle it.

Every app has a **manifest**, `AndroidManifest.xml`, declaring its components, the permissions it requests and which activity appears in the launcher:

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.CAMERA" />

    <application
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name">
        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
```

The `MAIN` and `LAUNCHER` intent filter makes `MainActivity` open when the user taps the icon. `@string/app_name` and `@mipmap/ic_launcher` refer to **resources**: text, images and layouts kept in a `res` folder, separate from code, with versions for different languages and screen sizes. Apps targeting Android 12 or higher must state for every activity with an intent filter whether other apps may start it (`android:exported`).

## Layouts: describing the screen

In the traditional **View system**, a screen is a tree of `View` objects, such as `TextView`, `Button`, `EditText` (a text field) and `RecyclerView` (a scrolling list), arranged by containers such as `LinearLayout` (a row or column) and `ConstraintLayout`. The tree is usually written in XML in `res/layout`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:gravity="center"
    android:orientation="vertical"
    android:padding="16dp">

    <TextView
        android:id="@+id/countText"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:textSize="48sp" />

    <Button
        android:id="@+id/addButton"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="@string/add_one" />
</LinearLayout>
```

**dp** (density-independent pixels) keep sizes physically similar on any screen; **sp** are used for text and also follow the user's font-size setting. `match_parent` means "as big as my parent", `wrap_content` "just big enough for my content", and `@+id/...` gives a view an ID that code can use. As in HTML, accessibility matters: give images a `contentDescription` (like `alt` text) for the TalkBack screen reader.

Since 2021 Google has also offered **Jetpack Compose**, a *declarative* toolkit in which Kotlin functions describe what the screen shows for the current data and the toolkit redraws what changes. Compose is Google's recommended approach for new apps, but View-based code remains very common, and the lifecycle ideas below apply to both.

## The activity lifecycle

On a phone, the operating system decides when screens appear and disappear: the user may switch apps or rotate the phone at any moment, and the system may kill a background app's process to free memory. So the system moves each activity through **lifecycle states**, calling a method at each transition:

| Callback | When it is called | Typical work |
|---|---|---|
| `onCreate` | the activity object is created | inflate the layout, set up views, restore saved state |
| `onStart` | it becomes visible | start updating what is shown |
| `onResume` | it comes to the front and receives input | start camera preview, animations |
| `onPause` | it is losing the front position | pause things that should stop at once |
| `onStop` | it is no longer visible | stop updates, release heavy resources |
| `onRestart` | it is about to become visible again after being stopped | rarely needed |
| `onDestroy` | it is being destroyed | final clean-up |

Two situations surprise beginners. A **configuration change** such as rotation, by default, *destroys the activity and creates a new one*, so data held only in the old object's fields is lost. And a stopped app's process may be killed without warning, so the activity must be able to restore what the user was doing. **`onSaveInstanceState`** lets the activity put small pieces of state into a `Bundle` that the system hands back to the new instance (for apps targeting API 28 or higher it is called after `onStop`). A **ViewModel**, from Google's Jetpack libraries, survives configuration changes and is the usual home for a screen's data.

Back on a screen other than the app's first one destroys that activity and resumes the previous one; since Android 12, Back on the root launcher activity moves the app to the background instead. Worked example 1 traces the callbacks. Here is a complete activity that keeps a counter safe across rotation:

```java
package com.example.counter;

import android.app.Activity;
import android.os.Bundle;
import android.widget.Button;
import android.widget.TextView;

public class MainActivity extends Activity {
    private int count = 0;
    private TextView countText;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);     // inflate the XML layout
        countText = findViewById(R.id.countText);
        Button addButton = findViewById(R.id.addButton);

        if (savedInstanceState != null) {           // recreated, e.g. after rotation
            count = savedInstanceState.getInt("count");
        }
        countText.setText(String.valueOf(count));

        addButton.setOnClickListener(v -> {
            count++;
            countText.setText(String.valueOf(count));
        });
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        outState.putInt("count", count);           // survives recreation
    }
}
```

Without `onSaveInstanceState`, rotating the phone would reset the counter to 0, one of the most common Android bugs. (This code runs only on Android; it was checked by compiling it against simple stand-ins for the Android classes. `R` is a class that the build tools generate, giving each resource an integer ID.)

## Permissions

Phones hold very private data, so Android protects it with **permissions**, each declared in the manifest with `<uses-permission>`:

- **Install-time (normal) permissions**, such as Internet access, carry little risk and are granted when the app is installed.
- **Runtime (dangerous) permissions**, such as camera, microphone, location and contacts, must also be granted by the user while the app is running. This model was introduced in Android 6.0 (API level 23); before that, all permissions were accepted at install time.

Ask **in context**, when the user taps the feature that needs it, explain why if they refused before, and keep the app working without it where possible. Users can revoke permissions in Settings at any time, so check each time. Newer versions narrow access further, for example approximate or one-time location, and (since Android 13) a runtime permission for notifications. Request as little as possible.

## Java and Kotlin

Android apps were originally written in **Java**. **Kotlin**, a language created by JetBrains that runs on the same virtual machine and works with Java code in the same project, became officially supported in 2017, and Google has described Android development as "Kotlin-first" since 2019. New examples and libraries from Google are written in Kotlin, but huge amounts of Android code are in Java, and the two can call each other freely.

Both are statically typed and object-oriented, and Kotlin removes much of Java's repetition. Some equivalents:

| Idea | Java | Kotlin |
|---|---|---|
| read-only variable | `final int x = 3;` | `val x = 3` |
| changeable variable | `int n = 0;` | `var n = 0` |
| function | `int square(int x) { return x * x; }` | `fun square(x: Int) = x * x` |
| data holder | `record Book(String title, int year) {}` | `data class Book(val title: String, val year: Int)` |
| text with values | `"Hi " + name` | `"Hi $name"` |
| list processing | `list.stream().filter(x -> x > 1).toList()` | `list.filter { it > 1 }` |
| may be absent | any object reference may be `null` | `String?` may be null; `String` may not |

The last row matters most. In Java, calling a method on `null` crashes with a `NullPointerException`. Kotlin refuses to compile code that uses a `String?` without handling null, for example with the safe call `name?.length` or a default, `name?.length ?: 0`. Kotlin also offers **coroutines** for asynchronous code, similar in spirit to JavaScript's `async`/`await`. Slow work such as network requests must stay off the **main (UI) thread**; if it is blocked too long, Android shows an "Application Not Responding" (ANR) dialog.

## Native code with the NDK

The **Native Development Kit (NDK)** lets parts of an app be written in C or C++ and compiled to machine code, to reuse existing libraries or for performance-critical work such as games, audio and image processing. The cost: code must be built for each processor family, or **ABI**, such as `arm64-v8a` (most modern phones), `armeabi-v7a`, `x86_64` and `x86` (mainly emulators); memory bugs become possible again; and debugging is harder.

Java or Kotlin calls native code through the **Java Native Interface (JNI)**, part of standard Java. A method is declared `native`, a C function with a specially formed name implements it, and the library is loaded with `System.loadLibrary`. On Android, the NDK with CMake or ndk-build produces `.so` files for each ABI, which Gradle packages into the app. Worked example 3 shows JNI on a desktop computer, where the steps are the same.

Google Play has added requirements for native code over time. Since 1 August 2019, apps that include native code must provide 64-bit versions. From 1 November 2025, new apps and updates targeting Android 15 or higher must support devices that use 16 KB memory pages, which mainly affects apps with native code and may require rebuilding them with a newer toolchain.

## Building, signing and publishing

Gradle compiles the code, converts it to DEX, processes resources and the manifest, and produces an **APK** (Android Package), installable directly, or an **Android App Bundle** (AAB), from which the store generates optimised APKs for each device. Google Play has required new apps to be published as app bundles since August 2021. Every app must be **digitally signed**: the signature proves updates come from the same developer, and Android refuses an update signed with a different key.

To publish on Google Play, a developer opens a Play Console account; as of December 2026 it has a one-time fee of US$25, Google may require identity verification, and new personal accounts must first run a test with a group of testers. Each app needs a store listing, a privacy policy, a declaration of the data it collects and a content rating, and must target a recent API level, a requirement that rises each year. Releases can go to testers first and then to a growing percentage of users (a **staged rollout**). Android also allows other app stores and direct installation of APKs, under the device's settings.

## Worked examples

**Example 1: tracing the lifecycle.** This plain Java program, run on a desktop computer, models the order in which Android calls the callbacks in four common situations. The order follows the Android documentation for apps targeting API level 28 or higher; it is a model for learning, not Android itself.

```java
import java.util.ArrayList;
import java.util.List;

// A model of how Android calls an activity's lifecycle methods.
// It follows the documented order for apps targeting Android 9 (API 28)
// or higher; it is a teaching simulation, not Android itself.
public class Lifecycle {
    static List<String> log = new ArrayList<>();

    static class Activity {
        final String name;
        Activity(String name) { this.name = name; }
        void call(String callback) { log.add(name + "." + callback); }
    }

    static void launch(Activity a, boolean restoring) {
        a.call(restoring ? "onCreate(savedState)" : "onCreate(null)");
        a.call("onStart");
        if (restoring) a.call("onRestoreInstanceState");
        a.call("onResume");
    }

    static void section(String title) {
        System.out.println(title);
        for (String line : log) System.out.println("  " + line);
        log.clear();
    }

    public static void main(String[] args) {
        Activity main = new Activity("Main");
        launch(main, false);
        section("1. user opens the app:");

        main.call("onPause");
        main.call("onStop");
        main.call("onSaveInstanceState");
        main.call("onDestroy");
        main = new Activity("Main#2");          // a brand-new object
        launch(main, true);
        section("2. user rotates the phone:");

        Activity detail = new Activity("Detail");
        main.call("onPause");
        launch(detail, false);
        main.call("onStop");
        main.call("onSaveInstanceState");
        section("3. Main opens Detail:");

        detail.call("onPause");
        main.call("onRestart");
        main.call("onStart");
        main.call("onResume");
        detail.call("onStop");
        detail.call("onDestroy");
        section("4. user presses Back:");
    }
}
```

Output:

```
1. user opens the app:
  Main.onCreate(null)
  Main.onStart
  Main.onResume
2. user rotates the phone:
  Main.onPause
  Main.onStop
  Main.onSaveInstanceState
  Main.onDestroy
  Main#2.onCreate(savedState)
  Main#2.onStart
  Main#2.onRestoreInstanceState
  Main#2.onResume
3. Main opens Detail:
  Main#2.onPause
  Detail.onCreate(null)
  Detail.onStart
  Detail.onResume
  Main#2.onStop
  Main#2.onSaveInstanceState
4. user presses Back:
  Detail.onPause
  Main#2.onRestart
  Main#2.onStart
  Main#2.onResume
  Detail.onStop
  Detail.onDestroy
```

Rotation destroys the first object and creates a new one (`Main#2`); state saved in `onSaveInstanceState` comes back in `onCreate` and `onRestoreInstanceState`. When Main opens Detail, Main is paused first, Detail goes all the way to resumed, and only then is Main stopped. Back reverses this. Main was only stopped, never destroyed, so it gets `onRestart`, not `onCreate`.

**Example 2: Java basics and the null problem.** A record, a stream pipeline, `Optional` for a value that may be missing, and the crash that Kotlin's nullable types are designed to prevent. It needs Java 16 or later.

```java
import java.util.List;
import java.util.Optional;

public class Books {
    // A record is a compact immutable data class (Java 16 and later).
    record Book(String title, int year, String borrower) {}

    static Optional<String> borrowerOf(List<Book> books, String title) {
        return books.stream()
                .filter(b -> b.title().equals(title))
                .findFirst()
                .map(Book::borrower);          // empty if borrower is null
    }

    public static void main(String[] args) {
        List<Book> books = List.of(
                new Book("Dune", 1965, "Kim"),
                new Book("Emma", 1815, null),
                new Book("Neuromancer", 1984, "Raj"));

        // Streams: filter, transform and collect without writing loops.
        List<String> modern = books.stream()
                .filter(b -> b.year() > 1900)
                .map(Book::title)
                .toList();
        System.out.println("after 1900: " + modern);

        System.out.println("Dune: " + borrowerOf(books, "Dune").orElse("on shelf"));
        System.out.println("Emma: " + borrowerOf(books, "Emma").orElse("on shelf"));

        // The classic Java crash that Kotlin's type system is designed to prevent:
        String who = books.get(1).borrower();      // null
        try {
            System.out.println(who.length());
        } catch (NullPointerException e) {
            System.out.println("crash: NullPointerException");
        }
    }
}
```

Output:

```
after 1900: [Dune, Neuromancer]
Dune: Kim
Emma: on shelf
crash: NullPointerException
```

The stream keeps the books from 1965 and 1984. For "Emma" the borrower is `null`, so `map` gives an empty `Optional` and `orElse` supplies "on shelf". Calling `length()` on `null` crashes. In Kotlin, `borrower` would be a `String?` and `who.length` would not compile.

**Example 3: calling C from Java through JNI.** The NDK uses JNI, so we can try the mechanism on a Linux desktop with a JDK and the GCC compiler. Three files: the Java class, the C implementation and a build script.

```java
public class NativeMath {
    static {
        System.loadLibrary("nativemath");   // loads libnativemath.so
    }

    // Declared in Java, implemented in C.
    static native long sumOfSquares(int[] values);

    public static void main(String[] args) {
        int[] data = {3, 4, 12};
        System.out.println("sum of squares = " + sumOfSquares(data));
    }
}
```

```c
#include <jni.h>
#include "NativeMath.h"

/* The name follows the JNI rule: Java_<class>_<method>. */
JNIEXPORT jlong JNICALL Java_NativeMath_sumOfSquares(JNIEnv *env, jclass cls,
                                                     jintArray values) {
    jsize n = (*env)->GetArrayLength(env, values);
    jint *items = (*env)->GetIntArrayElements(env, values, NULL);
    jlong total = 0;
    for (jsize i = 0; i < n; i++) {
        total += (jlong)items[i] * items[i];
    }
    /* Tell the JVM we are done with the array (JNI_ABORT: no copy back). */
    (*env)->ReleaseIntArrayElements(env, values, items, JNI_ABORT);
    return total;
}
```

```bash
JDK=$(dirname "$(dirname "$(readlink -f "$(which javac)")")")
javac -h . NativeMath.java              # compile, and write NativeMath.h
gcc -shared -fPIC -I"$JDK/include" -I"$JDK/include/linux" \
    -o libnativemath.so nativemath.c
java -Djava.library.path=. NativeMath
```

Output of `bash build.sh`:

```
sum of squares = 169
```

`javac -h .` generates `NativeMath.h`, declaring `Java_NativeMath_sumOfSquares` with the exact name and parameters the virtual machine will look for. `gcc -shared -fPIC` builds `libnativemath.so`; `System.loadLibrary` adds the `lib` prefix and `.so` suffix itself. The C function reads the array through the `env` pointer and computes 9 + 16 + 144 = 169. On Android, Gradle would build the same C code with the NDK for each ABI.

## Common mistakes

- Keeping important data only in an activity's fields, so it vanishes when the phone is rotated or the process is killed.
- Doing network or disk work on the main thread, freezing the screen and risking an "Application Not Responding" dialog.
- Requesting every permission at first launch, instead of in context, and crashing when a permission is refused or later revoked.
- Using pixels instead of dp for sizes, or dp instead of sp for text.
- Reaching for the NDK for speed when the slow part is actually the network or the algorithm.
- Losing the signing key (or upload key) and with it the ability to update the app easily.

## Key terms

- **API level**: an integer identifying the set of interfaces offered by an Android version.
- **ART**: the Android Runtime, which runs apps' DEX bytecode.
- **activity**: an app component representing one screen.
- **intent**: a message that asks the system to start a component or perform an action.
- **manifest**: the `AndroidManifest.xml` file declaring an app's components, permissions and requirements.
- **resource**: non-code content such as layouts, strings and images, kept in the `res` folder.
- **dp / sp**: density-independent units for sizes and for text.
- **lifecycle**: the states an activity moves through and the callbacks the system calls between them.
- **configuration change**: a change such as rotation that, by default, recreates the activity.
- **ViewModel**: an object that holds screen data and survives configuration changes.
- **runtime permission**: a permission the user must grant while the app is running.
- **NDK**: the Native Development Kit for writing parts of an app in C or C++.
- **JNI**: the Java Native Interface, through which Java or Kotlin code calls native code.
- **ABI**: a processor and calling-convention family, such as `arm64-v8a`, that native code is compiled for.
- **Android App Bundle**: the publishing format from which Google Play generates device-specific APKs.

## Check yourself

1. Which of the four component types would you use to keep music playing after the user leaves the app's screen?
Answer: a service.

2. Why does a counter shown in an activity reset to 0 when the phone is rotated, if the developer does nothing special?
Answer: rotation is a configuration change, so by default the activity is destroyed and a new object is created, with its fields set to their starting values.

3. Activity A opens activity B. In what order are A's `onPause`, B's `onResume` and A's `onStop` called?
Answer: A's `onPause`, then B's `onCreate`, `onStart` and `onResume`, then A's `onStop`.

4. When should an app ask for the camera permission?
Answer: at the moment the user tries to use a feature that needs the camera, with an explanation if needed, not at first launch.

5. In Kotlin, what is the difference between `String` and `String?`?
Answer: a `String` can never be null; a `String?` may be null, and the compiler forces the code to handle that case.

6. Give two good reasons and one cost of using the NDK.
Answer: reasons include reusing an existing C or C++ library and performance-critical work such as audio or games; costs include building for several ABIs, memory-safety bugs and harder debugging.

7. What would the native function's name be for a method `static native int count()` in a Java class `Counter` with no package?
Answer: `Java_Counter_count`.

8. Why does Android refuse an update signed with a different key from the installed app?
Answer: the signature proves the update comes from the same developer; otherwise anyone could replace an app with their own code.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Android (operating system)", "Android Runtime", "Kotlin (programming language)", "Java Native Interface" and "Android application package".
- [Wikibooks](https://en.wikibooks.org): the "Android" and "Java Programming" books.
- [MIT OpenCourseWare](https://ocw.mit.edu): mobile and software construction course materials.
- [MDN Web Docs](https://developer.mozilla.org): the accessibility guides, whose principles (text alternatives, touch target size, contrast) apply to apps as well as web pages.

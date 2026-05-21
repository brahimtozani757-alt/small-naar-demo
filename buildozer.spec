[app]
# (str) Title of your application
title = Small Naar Demo

# (str) Package name
package.name = smallnaar

# (str) Package domain (needed for android/ios packaging)
package.domain = org.example

# (list) Source files to include (comma separated)
source.include_exts = py, mp3

# (str) Source directory to include in the build
source.dir = .

# (str) Application requirements
requirements = python3,kivy

# (str) Supported orientation
orientation = portrait

# (list) Supported Android architectures
android.arch = armeabi-v7a, arm64-v8a

# (str) Version code
version = 0.1

# (str) Application entry point
# This app uses kivy_demo.py as the main script

# (str) Android entry point, default is ok
android.entrypoint = org.kivy.android.PythonActivity

# (str) Android package format
android.package = org.kivy.smallnaar

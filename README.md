# Multi Mouse Switcher

A lightweight proof-of-concept tool that allows **multiple physical mice to remember their own cursor positions** on Windows.

When you move a different mouse, the system cursor **returns to the last position used by that mouse**.

Inspired by tools like PluralInput, but implemented as a simple experimental project.

Windowsで**複数の物理マウスごとにカーソル位置を記憶する**軽量な実験ツールです。
別のマウスを動かすと、そのマウスが最後に使っていた位置へカーソルが戻ります。

---

# Features

* Detects multiple physical mice using Windows Raw Input
* Stores cursor position per device
* Cursor jumps to saved position when a mouse moves
* Supports clicks and scroll wheel
* Works with Python standard library only
* Can be packaged into a standalone EXE

---

# 機能 (Features in Japanese)

* Windows Raw Input を利用して複数マウスを識別
* マウスごとにカーソル位置を保存
* マウスを動かした瞬間にその位置へカーソルを移動
* クリックやスクロールにも対応
* Python標準ライブラリのみで動作
* PyInstallerで単体EXE化可能

---

# Requirements

* Windows 10 / 11
* Python 3.9+

---

# Installation

Clone the repository:

```bash
git clone https://github.com/MasayukiTanaka0412/multi-mouse-switcher.git
cd multi-mouse-switcher
```

Run with Python:

```bash
python multi_mouse_switcher.py
```

A small window will appear.
Closing the window stops the program.

---

# インストールと実行 (Japanese)

リポジトリをクローンします。

```bash
git clone https://github.com/MasayukiTanaka0412/multi-mouse-switcher.git
cd multi-mouse-switcher
```

Pythonで実行します。

```bash
python multi_mouse_switcher.py
```

小さなウィンドウが表示されます。
そのウィンドウを閉じるとプログラムは終了します。

---

# Build Standalone EXE

Install PyInstaller:

```bash
pip install pyinstaller
```

Build the executable:

```bash
pyinstaller --onefile --noconsole multi_mouse_switcher.py
```

Output:

```text
dist/multi_mouse_switcher.exe
```

---

# EXE化 (Japanese)

PyInstallerをインストールします。

```bash
pip install pyinstaller
```

EXEを作成します。

```bash
pyinstaller --onefile --noconsole multi_mouse_switcher.py
```

生成されるファイル：

```text
dist/multi_mouse_switcher.exe
```

このEXEはPythonがインストールされていない環境でも動作します。

---

# How It Works

Windows normally merges all mouse input into a **single cursor stream**.

This project instead reads **Raw Input events** from each physical device.

```text
RawInput (WM_INPUT)
      ↓
Device identification (hDevice)
      ↓
Store cursor position per device
      ↓
Switch active cursor position
      ↓
SetCursorPos
```

Each mouse effectively resumes from its last known position.

---

# 技術概要 (Japanese)

通常のWindowsでは、すべてのマウス入力は1つのカーソルに統合されます。

このツールでは **Raw Input API** を使用して、
物理デバイスごとの入力を取得します。

```text
RawInput (WM_INPUT)
      ↓
デバイス識別 (hDevice)
      ↓
マウスごとのカーソル位置を保存
      ↓
カーソル位置を切り替え
      ↓
SetCursorPos
```

これにより、各マウスが「自分の最後の位置」から再開するように見える挙動を実現しています。

---

# Example Use Cases

### Dual operator workflow

One person scrolls while another clicks.

### Presentation control

One mouse acts as a pointer
Another performs interactions

### Human-Computer Interaction experiments

Useful for studying multi-input systems.

---

# 使用例 (Japanese)

### 2人操作

* マウスA → スクロール
* マウスB → クリック

### プレゼン用途

* 片方のマウス → ポインター
* もう片方 → 操作

### 研究用途

* マルチ入力UI
* HCI研究

---

# Limitations

### Windows supports only one real cursor

The OS has only one system cursor.

If two mice move simultaneously, the cursor will jump between positions.

---

# 制限事項 (Japanese)

### Windowsのカーソルは1つだけ

Windows OSは1つのカーソルしか持ちません。

そのため複数マウスを同時に動かすと、
カーソルが位置を行き来します。

---

### 一部アプリでは挙動が異なる

特に以下のアプリでは動作が不安定な場合があります。

* ゲーム
* Electronアプリ
* 管理者権限アプリ
* リモートデスクトップ

---

### ドラッグ操作

```text
MouseDown → Move → MouseUp
```

途中で別マウスに切り替えると崩れる可能性があります。

---

# Security Notes

This tool uses low-level input APIs:

* Raw Input
* Cursor manipulation

Some antivirus tools may flag this behavior as suspicious.

---

# セキュリティについて (Japanese)

このツールは以下のAPIを使用します。

* Raw Input
* カーソル操作API

そのため一部のセキュリティソフトでは
警告が表示される場合があります。

入力操作ツールでは一般的な挙動です。

---

# Roadmap

Possible future improvements:

* Pseudo cursors for each mouse
* Device name detection
* Visual cursor indicators
* OS-level click injection
* GUI configuration panel

---

# 今後の予定 (Japanese)

今後の拡張アイデア：

* マウスごとの疑似カーソル
* デバイス名表示
* 色付きカーソル
* OSレベルクリック注入
* GUI設定パネル

---

# Developer Notes

Main Windows APIs used:

```text
RegisterRawInputDevices
GetRawInputData
SetCursorPos
GetCursorPos
```

Device identification:

```text
RAWINPUTHEADER.hDevice
```

---

# Project Structure

```text
multi_mouse_switcher.py
README.md
LICENSE
requirements.txt
```

---

# License

MIT License

Copyright (c) 2026 MASAYUKI TANAKA


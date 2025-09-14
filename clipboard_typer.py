# clipboard_typer.py
# هذا ملف واحد يحتوي على كل ما تحتاجه للبرنامج
import threading
import time
import sys
import os
import base64
from PIL import Image, ImageDraw
import io

# محاكاة لاستيراد المكتبات المطلوبة مع تثبيت تلقائي إذا لم تكن موجودة
try:
    import pyperclip
except ImportError:
    os.system("pip install pyperclip")
    import pyperclip

try:
    import keyboard
except ImportError:
    os.system("pip install keyboard")
    import keyboard

try:
    import pystray
    from pystray import MenuItem as item
except ImportError:
    os.system("pip install pystray")
    import pystray
    from pystray import MenuItem as item

class ClipboardTyper:
    def __init__(self):
        self.active = False
        self.clipboard_text = ""
        self.current_index = 0
        self.hotkey_start = "ctrl+shift+s"
        self.hotkey_quit = "ctrl+shift+q"
        
        # إنشاء أيقونة النظام
        self.icon = self.create_icon("red")
        
        # تسجيل المفاتيح الساخنة
        keyboard.add_hotkey(self.hotkey_start, self.toggle_typing)
        keyboard.add_hotkey(self.hotkey_quit, self.quit_app)
        
        # بدء مراقبة الحافظة في خيط منفصل
        self.clipboard_monitor_thread = threading.Thread(target=self.monitor_clipboard, daemon=True)
        self.clipboard_monitor_thread.start()
        
        # بدء مراقبة ضغطات المفاتيح في خيط منفصل
        self.keyboard_listener_thread = threading.Thread(target=self.keyboard_listener, daemon=True)
        self.keyboard_listener_thread.start()

    def create_icon(self, color):
        # إنشاء أيقونة بسيطة مع لون يشير إلى الحالة
        width = 16
        height = 16
        image = Image.new('RGB', (width, height), color)
        dc = ImageDraw.Draw(image)
        dc.rectangle((0, 0, width-1, height-1), outline="black")
        return image

    def update_icon(self, active):
        # تحديث لون الأيقونة بناءً على الحالة
        color = "green" if active else "red"
        self.icon = self.create_icon(color)
        if hasattr(self, 'tray_icon'):
            self.tray_icon.icon = self.icon

    def monitor_clipboard(self):
        # مراقبة الحافظة وتحديث النص المخزن
        last_clipboard = ""
        while True:
            try:
                current_clipboard = pyperclip.paste()
                if current_clipboard != last_clipboard:
                    self.clipboard_text = current_clipboard
                    last_clipboard = current_clipboard
                    print(f"تم تخزين النص: {self.clipboard_text}")
            except Exception as e:
                print(f"خطأ في قراءة الحافظة: {e}")
            time.sleep(0.5)

    def keyboard_listener(self):
        # الاستماع لضغطات المفاتيح عند تفعيل الوضع النشط
        while True:
            if self.active and self.clipboard_text:
                # انتظار ضغطة مفتاح
                event = keyboard.read_event()
                if event.event_type == keyboard.KEY_DOWN:
                    # تجاهل مفاتيح التحكم
                    if event.name in ["ctrl", "shift", "alt", "windows", "caps lock", "tab", "esc"]:
                        continue
                    
                    # تجاهل المفاتيح الساخنة للبرنامج
                    if keyboard.is_pressed("ctrl") and keyboard.is_pressed("shift"):
                        if event.name == "s" or event.name == "q":
                            continue
                    
                    # كتابة الحرف التالي من النص
                    if self.current_index < len(self.clipboard_text):
                        next_char = self.clipboard_text[self.current_index]
                        
                        # محاكاة الضغط على Backspace لحذف الحرف المكتوب
                        if event.name != "backspace":
                            keyboard.send("backspace")
                        
                        keyboard.write(next_char)
                        self.current_index += 1
                    else:
                        # إذا انتهى النص، توقف عن الكتابة
                        self.active = False
                        self.update_icon(False)
                        self.current_index = 0
            else:
                time.sleep(0.1)

    def toggle_typing(self):
        # تبديل حالة التنشيط/الإيقاف
        self.active = not self.active
        if self.active:
            # بدء من بداية النص عند التنشيط
            self.current_index = 0
            print("وضع الكتابة نشط")
        else:
            print("وضع الكتابة متوقف")
        
        self.update_icon(self.active)

    def quit_app(self):
        # إغلاق التطبيق
        print("إغلاق التطبيق...")
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
        os._exit(0)

    def setup_tray_icon(self):
        # إعداد أيقونة النظام
        menu = (
            item('تفعيل/إيقاف (Ctrl+Shift+S)', lambda: self.toggle_typing()),
            item('خروج (Ctrl+Shift+Q)', lambda: self.quit_app()),
        )
        self.tray_icon = pystray.Icon("clipboard_typer", self.icon, "Clipboard Typer", menu)
        self.tray_icon.run()

def create_icon_file():
    """إنشاء ملف أيقونة للبرنامج"""
    # إنشاء أيقونة خضراء للنشط
    img = Image.new('RGB', (32, 32), 'green')
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 31, 31], outline='white')
    draw.text((8, 8), "CT", fill='white')
    img.save('icon.ico')
    print("تم إنشاء الأيقونة icon.ico")

def create_build_bat():
    """إنشاء ملف باتش للبناء"""
    bat_content = """@echo off
echo تثبيت المتطلبات...
pip install pyperclip keyboard pystray Pillow pyinstaller

echo إنشاء ملف EXE...
pyinstaller --onefile --windowed --add-data "icon.ico;." --icon=icon.ico clipboard_typer.py

echo اكتمل البناء! الملف الناتج في مجلد dist
pause
"""
    with open("build.bat", "w", encoding="utf-8") as f:
        f.write(bat_content)
    print("تم إنشاء ملف build.bat")

def create_github_actions():
    """إنشاء مجلد وتكوين GitHub Actions"""
    os.makedirs(".github/workflows", exist_ok=True)
    
    yaml_content = """name: Build EXE

on:
  push:
    tags: [ 'v*.*.*' ]
  workflow_dispatch:

jobs:
  build:
    runs-on: windows-latest

    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
        
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install pyperclip keyboard pystray Pillow pyinstaller
        
    - name: Create icon
      run: |
        python -c \"\"
        from PIL import Image, ImageDraw
        img = Image.new('RGB', (32, 32), 'green')
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, 31, 31], outline='white')
        draw.text((8, 8), 'CT', fill='white')
        img.save('icon.ico')
        \"\"
        
    - name: Build EXE with PyInstaller
      run: |
        pyinstaller --onefile --windowed --add-data "icon.ico;." --icon=icon.ico clipboard_typer.py
        
    - name: Upload Artifact
      uses: actions/upload-artifact@v3
      with:
        name: ClipboardTyper
        path: dist/clipboard_typer.exe
        
    - name: Create Release
      if: startsWith(github.ref, 'refs/tags/')
      uses: softprops/action-gh-release@v1
      with:
        files: dist/clipboard_typer.exe
"""
    
    with open(".github/workflows/build.yml", "w", encoding="utf-8") as f:
        f.write(yaml_content)
    print("تم إنشاء تكوين GitHub Actions")

def create_readme():
    """إنشاء ملف README"""
    readme_content = """# Clipboard Typer

برنامج يعمل في الخلفية لمراقبة الحافظة وكتابة النص المنسوخ عند الضغط على زر الاختصار.

## الميزات

- مراقبة الحافظة تلقائياً وتخزين النص المنسوخ
- تفعيل/إيقاف وضع الكتابة بـ Ctrl+Shift+S
- كتابة النص المنسوخ حرفاً بحرف عند الكتابة العادية
- إيقاف تلقائي عند انتهاء النص
- إغلاق البرنامج بـ Ctrl+Shift+Q
- أيقونة في نظام التشغيل توضح حالة البرنامج

## التثبيت

1. قم بتحميل أحدث إصدار من صفحة الإصدارات
2. شغّل الملف `clipboard_typer.exe`
3. سيظهر البرنامج في منطقة الإشعارات (system tray)

## الاستخدام

1. انسخ أي نص إلى الحافظة (Ctrl+C)
2. اضغط Ctrl+Shift+S لتفعيل وضع الكتابة (ستتحول الأيقونة إلى اللون الأخضر)
3. ابدأ الكتابة - سيتم استبدال ضغطاتك بأحرف النص المنسوخ
4. اضغط Ctrl+Shift+S مرة أخرى لإيقاف الوضع

## البناء من المصدر

إذا كنت تريد بناء البرنامج بنفسك:

1. استنسخ المستودع
2. شغّل ملف build.bat لإنشاء ملف EXE
3. أو شغّل البرنامج مباشرة: `python clipboard_typer.py`

## الرخصة

هذا المشروع مرخص تحت رخصة MIT.
"""
    
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    print("تم إنشاء ملف README.md")

def main():
    # إنشاء جميع الملفات المساعدة إذا لم تكن موجودة
    if not os.path.exists("icon.ico"):
        create_icon_file()
    
    if not os.path.exists("build.bat"):
        create_build_bat()
    
    if not os.path.exists(".github/workflows/build.yml"):
        create_github_actions()
    
    if not os.path.exists("README.md"):
        create_readme()
    
    # تشغيل البرنامج الرئيسي
    app = ClipboardTyper()
    app.setup_tray_icon()

if __name__ == "__main__":
    main()
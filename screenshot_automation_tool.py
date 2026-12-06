"""Screenshot Automation Tool - user-controlled desktop captures."""
import csv
import os
import sys
import time
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

try:
    import pyautogui
    from PIL import Image, ImageTk, ImageDraw
except ImportError as exc:
    raise SystemExit('Install dependencies: python -m pip install -r requirements.txt') from exc

pyautogui.FAILSAFE = True

class ScreenshotApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Screenshot Automation Tool | Python Project 018')
        self.geometry('1080x740')
        self.minsize(850, 610)
        self.configure(bg='#eef3f9')
        self.output = tk.StringVar(value=str(Path.home() / 'Pictures' / 'ScreenshotAutomation'))
        self.format = tk.StringVar(value='PNG')
        self.mode = tk.StringVar(value='Full screen')
        self.delay = tk.StringVar(value='3')
        self.interval = tk.StringVar(value='60')
        self.quality = tk.IntVar(value=85)
        self.stamp = tk.BooleanVar(value=False)
        self.region = [0, 0, 800, 600]
        self.active = False
        self.after_id = None
        self.countdown_id = None
        self.busy = False
        self.records = []
        self.preview_photo = None
        self._build()
        self.refresh_gallery()
        self.protocol('WM_DELETE_WINDOW', self.close)

    def _build(self):
        header = tk.Frame(self, bg='#102b50', pady=15)
        header.pack(fill='x')
        tk.Label(header, text='◉  Screenshot Automation Tool', bg='#102b50', fg='white', font=('Arial', 19, 'bold')).pack(side='left', padx=20)
        tk.Label(header, text='Local • User-controlled', bg='#102b50', fg='#9cdaff', font=('Arial', 10)).pack(side='right', padx=20)
        main = tk.Frame(self, bg='#eef3f9', padx=14, pady=14)
        main.pack(fill='both', expand=True)
        left = tk.LabelFrame(main, text='Capture Settings', bg='white', fg='#123457', font=('Arial', 11, 'bold'), padx=12, pady=12)
        left.pack(side='left', fill='y', padx=(0, 12))
        def label(t):
            tk.Label(left, text=t, bg='white', anchor='w', font=('Arial', 10, 'bold')).pack(fill='x', pady=(12, 4))
        label('Capture area')
        ttk.Combobox(left, textvariable=self.mode, values=['Full screen', 'Custom region'], state='readonly', width=29).pack(fill='x')
        ttk.Button(left, text='Configure region (x, y, width, height)', command=self.configure_region).pack(fill='x', pady=5)
        label('Output format')
        ttk.Combobox(left, textvariable=self.format, values=['PNG', 'JPEG'], state='readonly').pack(fill='x')
        label('JPEG quality (1–100)')
        ttk.Scale(left, from_=1, to=100, variable=self.quality).pack(fill='x')
        label('Delay before first capture (seconds)')
        ttk.Entry(left, textvariable=self.delay).pack(fill='x')
        label('Repeat interval (seconds; minimum 2)')
        ttk.Entry(left, textvariable=self.interval).pack(fill='x')
        ttk.Checkbutton(left, text='Add timestamp to screenshot', variable=self.stamp).pack(anchor='w', pady=14)
        label('Save folder')
        ttk.Entry(left, textvariable=self.output, width=31).pack(fill='x')
        ttk.Button(left, text='Browse folder', command=self.choose_folder).pack(fill='x', pady=5)
        ttk.Button(left, text='Capture Once', command=self.capture_once).pack(fill='x', pady=(20, 6))
        ttk.Button(left, text='Start Automatic Capture', command=self.start).pack(fill='x', pady=6)
        ttk.Button(left, text='Stop Automatic Capture', command=self.stop).pack(fill='x', pady=6)
        ttk.Button(left, text='Open Output Folder', command=self.open_folder).pack(fill='x', pady=6)
        right = tk.Frame(main, bg='#eef3f9')
        right.pack(side='left', fill='both', expand=True)
        statusbar = tk.Frame(right, bg='white', padx=12, pady=12)
        statusbar.pack(fill='x')
        self.status = tk.StringVar(value='Ready — no capture session running')
        tk.Label(statusbar, textvariable=self.status, bg='white', fg='#145a8b', font=('Arial', 11, 'bold'), anchor='w').pack(fill='x')
        self.counter = tk.StringVar(value='Captured this session: 0')
        tk.Label(statusbar, textvariable=self.counter, bg='white', anchor='w').pack(fill='x')
        gallery = tk.LabelFrame(right, text='Recent Screenshots (select to preview)', bg='white', font=('Arial', 11, 'bold'), padx=8, pady=8)
        gallery.pack(fill='both', expand=True, pady=(12, 0))
        listframe = tk.Frame(gallery, bg='white')
        listframe.pack(fill='x')
        self.file_list = tk.Listbox(listframe, height=7, exportselection=False)
        self.file_list.pack(side='left', fill='x', expand=True)
        scroll = ttk.Scrollbar(listframe, command=self.file_list.yview)
        scroll.pack(side='right', fill='y')
        self.file_list.config(yscrollcommand=scroll.set)
        self.file_list.bind('<<ListboxSelect>>', self.show_preview)
        self.preview = tk.Label(gallery, text='Select a screenshot to preview', bg='#e8eef5', fg='#496078', height=12)
        self.preview.pack(fill='both', expand=True, pady=8)
        row = tk.Frame(gallery, bg='white')
        row.pack(fill='x')
        ttk.Button(row, text='Refresh Gallery', command=self.refresh_gallery).pack(side='left', padx=3)
        ttk.Button(row, text='Export Session Log (CSV)', command=self.export_csv).pack(side='left', padx=3)
        ttk.Button(row, text='Open Selected Image', command=self.open_selected).pack(side='left', padx=3)

    def choose_folder(self):
        p = filedialog.askdirectory(initialdir=str(Path.home()))
        if p:
            self.output.set(p)
            self.refresh_gallery()

    def configure_region(self):
        dialog = tk.Toplevel(self)
        dialog.title('Custom Capture Region')
        dialog.transient(self)
        dialog.grab_set()
        values = []
        for idx, name in enumerate(('X', 'Y', 'Width', 'Height')):
            tk.Label(dialog, text=name).grid(row=idx, column=0, padx=12, pady=8)
            e = ttk.Entry(dialog)
            e.insert(0, str(self.region[idx]))
            e.grid(row=idx, column=1, padx=12, pady=8)
            values.append(e)
        def save():
            try:
                r = [int(e.get()) for e in values]
                w, h = pyautogui.size()
                if r[0] < 0 or r[1] < 0 or r[2] < 1 or r[3] < 1 or r[0]+r[2] > w or r[1]+r[3] > h:
                    raise ValueError(f'Region must fit within the primary screen ({w}×{h}).')
                self.region = r
                self.mode.set('Custom region')
                dialog.destroy()
            except ValueError as e:
                messagebox.showerror('Invalid region', str(e), parent=dialog)
        ttk.Button(dialog, text='Save Region', command=save).grid(row=4, column=0, columnspan=2, pady=12)

    def _validate(self, repeat=False):
        try:
            delay = float(self.delay.get())
            interval = float(self.interval.get())
            if not 0 <= delay <= 86400:
                raise ValueError('Delay must be between 0 and 86400 seconds.')
            if repeat and not 2 <= interval <= 86400:
                raise ValueError('Interval must be between 2 and 86400 seconds.')
            folder = Path(self.output.get()).expanduser()
            folder.mkdir(parents=True, exist_ok=True)
            return delay, interval, folder
        except (ValueError, OSError) as e:
            messagebox.showerror('Settings error', str(e))
            return None

    def capture_once(self):
        if self.active or self.busy:
            messagebox.showinfo('Capture active', 'Stop the automatic capture before starting a separate capture.')
            return
        settings = self._validate()
        if settings:
            self.busy = True
            self.status.set(f'One-time capture scheduled in {settings[0]:g} seconds')
            self.countdown_id = self.after(int(settings[0]*1000), self._capture_once_now)

    def _capture_once_now(self):
        self.countdown_id = None
        try:
            self._capture()
        finally:
            self.busy = False

    def start(self):
        if self.active or self.busy:
            return
        settings = self._validate(repeat=True)
        if not settings:
            return
        self.active = True
        self.status.set(f'Automatic capture running — every {settings[1]:g} seconds')
        self.after_id = self.after(int(settings[0]*1000), self._repeat_capture)

    def _repeat_capture(self):
        self.after_id = None
        if not self.active:
            return
        self._capture()
        if self.active:
            interval = max(2.0, float(self.interval.get()) if self.interval.get().replace('.','',1).isdigit() else 2.0)
            self.after_id = self.after(int(interval*1000), self._repeat_capture)

    def _capture(self):
        try:
            folder = Path(self.output.get()).expanduser()
            folder.mkdir(parents=True, exist_ok=True)
            if self.mode.get() == 'Custom region':
                image = pyautogui.screenshot(region=tuple(self.region))
            else:
                image = pyautogui.screenshot()
            if self.stamp.get():
                draw = ImageDraw.Draw(image)
                draw.text((12, 12), datetime.now().strftime('%Y-%m-%d %H:%M:%S'), fill='white', stroke_width=2, stroke_fill='black')
            suffix = '.png' if self.format.get() == 'PNG' else '.jpg'
            base = datetime.now().strftime('screenshot_%Y%m%d_%H%M%S_%f')
            target = folder / (base + suffix)
            if suffix == '.jpg':
                image.convert('RGB').save(target, 'JPEG', quality=int(self.quality.get()), optimize=True)
            else:
                image.save(target, 'PNG', optimize=True)
            self.records.append((datetime.now().isoformat(timespec='seconds'), str(target), 'Success', target.stat().st_size))
            self.counter.set(f'Captured this session: {sum(r[2] == "Success" for r in self.records)}')
            self.status.set(f'Saved: {target.name}')
            self.refresh_gallery()
        except Exception as e:
            self.records.append((datetime.now().isoformat(timespec='seconds'), '', 'Failed: '+str(e), 0))
            self.status.set('Capture failed: ' + str(e))
            if not self.active:
                messagebox.showerror('Capture failed', str(e))

    def stop(self):
        self.active = False
        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None
        if self.countdown_id is not None:
            self.after_cancel(self.countdown_id)
            self.countdown_id = None
        self.busy = False
        self.status.set('Stopped — no automatic captures scheduled')

    def refresh_gallery(self):
        self.file_list.delete(0, 'end')
        folder = Path(self.output.get()).expanduser()
        self.gallery_files = []
        if folder.is_dir():
            self.gallery_files = sorted((p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in ('.png', '.jpg', '.jpeg')), key=lambda p: p.stat().st_mtime, reverse=True)[:200]
        for p in self.gallery_files:
            self.file_list.insert('end', f'{p.name}  ({p.stat().st_size / 1024:.1f} KB)')

    def selected_path(self):
        selection = self.file_list.curselection()
        return self.gallery_files[selection[0]] if selection else None

    def show_preview(self, _event=None):
        p = self.selected_path()
        if not p:
            return
        try:
            with Image.open(p) as im:
                copy = im.copy()
            copy.thumbnail((650, 330))
            self.preview_photo = ImageTk.PhotoImage(copy)
            self.preview.config(image=self.preview_photo, text='')
        except Exception as e:
            self.preview.config(image='', text=f'Preview unavailable: {e}')

    def open_selected(self):
        p = self.selected_path()
        if p:
            self._open_path(p)

    def open_folder(self):
        folder = Path(self.output.get()).expanduser()
        folder.mkdir(parents=True, exist_ok=True)
        self._open_path(folder)

    def _open_path(self, path):
        import subprocess
        try:
            if sys.platform == 'win32':
                os.startfile(str(path))
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', str(path)])
            else:
                subprocess.Popen(['xdg-open', str(path)])
        except Exception as e:
            messagebox.showerror('Cannot open', str(e))

    def export_csv(self):
        if not self.records:
            messagebox.showinfo('No data', 'Capture at least one screenshot first.')
            return
        p = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files','*.csv')])
        if p:
            try:
                with open(p, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    writer.writerow(['timestamp', 'file', 'status', 'bytes'])
                    writer.writerows(self.records)
                messagebox.showinfo('Exported', f'Saved report to {p}')
            except OSError as e:
                messagebox.showerror('Export error', str(e))

    def close(self):
        self.stop()
        self.destroy()

if __name__ == '__main__':
    ScreenshotApp().mainloop()

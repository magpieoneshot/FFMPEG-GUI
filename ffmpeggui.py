import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image
import subprocess
import threading
import os

class MediaConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Media Converter")
        self.root.geometry("900x650")
        self.root.resizable(True, True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", padding=5)
        style.configure("TLabel", padding=3)

        self.tab_control = ttk.Notebook(root)
        self.tab_control.pack(fill="both", expand=True, padx=10, pady=5)

        self.video_tab = ttk.Frame(self.tab_control)
        self.image_tab = ttk.Frame(self.tab_control)

        self.tab_control.add(self.video_tab, text="Video/Audio")
        self.tab_control.add(self.image_tab, text="Image")

        self.setup_video_tab()
        self.setup_image_tab()

    def setup_video_tab(self):
        tab = self.video_tab

        file_frame = ttk.LabelFrame(tab, text="Input Files")
        file_frame.pack(fill="x", padx=10, pady=5)
        self.video_listbox = tk.Listbox(file_frame, height=5)
        self.video_listbox.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        scrollbar = ttk.Scrollbar(file_frame, orient="vertical", command=self.video_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.video_listbox.config(yscrollcommand=scrollbar.set)
        ttk.Button(file_frame, text="Add Files", command=self.add_video_files).pack(side="left", padx=5)
        ttk.Button(file_frame, text="Remove Selected", command=self.remove_video_files).pack(side="left", padx=5)

        presets_frame = ttk.LabelFrame(tab, text="Presets")
        presets_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(presets_frame, text="Output Format:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.vformat_combo = ttk.Combobox(presets_frame, values=["mp4", "mkv", "avi", "mp3", "wav"], width=10)
        self.vformat_combo.current(0)
        self.vformat_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(presets_frame, text="Video Codec:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.vcodec_combo = ttk.Combobox(presets_frame, values=["copy", "libx264", "libx265"], width=10)
        self.vcodec_combo.current(0)
        self.vcodec_combo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(presets_frame, text="Audio Codec:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.acodec_combo = ttk.Combobox(presets_frame, values=["copy", "aac", "mp3"], width=10)
        self.acodec_combo.current(0)
        self.acodec_combo.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(presets_frame, text="Resize (WxH):").grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.resize_entry = ttk.Entry(presets_frame)
        self.resize_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(presets_frame, text="Crop (WxH+X+Y):").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.crop_entry = ttk.Entry(presets_frame)
        self.crop_entry.grid(row=4, column=1, padx=5, pady=5)

        ttk.Label(presets_frame, text="Rotate (deg):").grid(row=5, column=0, padx=5, pady=5, sticky="w")
        self.rotate_entry = ttk.Entry(presets_frame)
        self.rotate_entry.grid(row=5, column=1, padx=5, pady=5)

        advanced_frame = ttk.LabelFrame(tab, text="Advanced Command")
        advanced_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.video_cmd_text = tk.Text(advanced_frame, height=5)
        self.video_cmd_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.video_cmd_text.insert(tk.END, "ffmpeg -i {input} {output}")

        ttk.Button(tab, text="Run FFmpeg", command=self.run_video_conversion).pack(pady=5)
        self.video_progress = ttk.Progressbar(tab, orient="horizontal", length=850, mode="indeterminate")
        self.video_progress.pack(pady=5)
        log_frame = ttk.LabelFrame(tab, text="FFmpeg Output")
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.video_log = tk.Text(log_frame, height=10, state="disabled", bg="#1e1e1e", fg="#dcdcdc")
        self.video_log.pack(fill="both", expand=True, padx=5, pady=5)

    def add_video_files(self):
        files = filedialog.askopenfilenames(filetypes=[("Media files", "*.mp4 *.mkv *.avi *.mov *.mp3 *.wav"), ("All files", "*.*")])
        for f in files:
            self.video_listbox.insert(tk.END, f)

    def remove_video_files(self):
        selected = list(self.video_listbox.curselection())
        selected.reverse()
        for i in selected:
            self.video_listbox.delete(i)

    def run_video_conversion(self):
        files = self.video_listbox.get(0, tk.END)
        if not files:
            messagebox.showerror("Error", "Add video/audio files.")
            return
        threading.Thread(target=self._run_video_thread, args=(files,), daemon=True).start()
        self.video_progress.start()

    def _run_video_thread(self, files):
        for input_file in files:
            base, _ = os.path.splitext(input_file)
            output_file = f"{base}_converted.{self.vformat_combo.get()}"
            cmd = ["ffmpeg", "-y", "-i", input_file]
            if self.vcodec_combo.get() != "copy":
                cmd += ["-c:v", self.vcodec_combo.get()]
            if self.acodec_combo.get() != "copy":
                cmd += ["-c:a", self.acodec_combo.get()]
            if self.resize_entry.get():
                cmd += ["-vf", f"scale={self.resize_entry.get()}"]
            if self.crop_entry.get():
                cmd += ["-vf", f"crop={self.crop_entry.get()}"]
            if self.rotate_entry.get():
                cmd += ["-vf", f"rotate={float(self.rotate_entry.get())}*PI/180"]
            user_cmd = self.video_cmd_text.get("1.0", tk.END).strip()
            if user_cmd and user_cmd != "ffmpeg -i {input} {output}":
                cmd = user_cmd.replace("{input}", f'"{input_file}"').replace("{output}", f'"{output_file}"').split()
            cmd.append(output_file)
            self._run_command(cmd, self.video_log)
        self.video_progress.stop()
        messagebox.showinfo("Done", "Video/audio conversion finished.")

    def setup_image_tab(self):
        tab = self.image_tab

        file_frame = ttk.LabelFrame(tab, text="Input Images")
        file_frame.pack(fill="x", padx=10, pady=5)
        self.image_listbox = tk.Listbox(file_frame, height=5)
        self.image_listbox.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        scrollbar = ttk.Scrollbar(file_frame, orient="vertical", command=self.image_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.image_listbox.config(yscrollcommand=scrollbar.set)
        ttk.Button(file_frame, text="Add Images", command=self.add_image_files).pack(side="left", padx=5)
        ttk.Button(file_frame, text="Remove Selected", command=self.remove_image_files).pack(side="left", padx=5)

        options_frame = ttk.LabelFrame(tab, text="Options")
        options_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(options_frame, text="Format:").grid(row=0, column=0, padx=5, pady=5)
        self.iformat_combo = ttk.Combobox(options_frame, values=["PNG", "JPG", "BMP", "GIF", "WebP", "TIFF"], width=10)
        self.iformat_combo.current(0)
        self.iformat_combo.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(options_frame, text="Resize (WxH):").grid(row=1, column=0, padx=5, pady=5)
        self.iresize_entry = ttk.Entry(options_frame)
        self.iresize_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(options_frame, text="Quality (JPG/WebP):").grid(row=2, column=0, padx=5, pady=5)
        self.iquality_entry = ttk.Entry(options_frame, width=5)
        self.iquality_entry.grid(row=2, column=1, padx=5, pady=5)
        self.iquality_entry.insert(0, "95")

        ttk.Button(tab, text="Convert Images", command=self.run_image_conversion).pack(pady=5)
        self.image_log = tk.Text(tab, height=15, state="disabled")
        self.image_log.pack(fill="both", expand=True, padx=10, pady=5)

    def add_image_files(self):
        files = filedialog.askopenfilenames(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.webp *.tiff"), ("All files", "*.*")])
        for f in files:
            self.image_listbox.insert(tk.END, f)

    def remove_image_files(self):
        selected = list(self.image_listbox.curselection())
        selected.reverse()
        for i in selected:
            self.image_listbox.delete(i)

    def run_image_conversion(self):
        files = self.image_listbox.get(0, tk.END)
        if not files:
            messagebox.showerror("Error", "Add images.")
            return
        threading.Thread(target=self._run_image_thread, args=(files,), daemon=True).start()

    def _run_image_thread(self, files):
        out_format = self.iformat_combo.get().lower()
        resize = self.iresize_entry.get()
        try:
            quality = int(self.iquality_entry.get())
        except:
            quality = 95
        for file in files:
            try:
                img = Image.open(file)
                if resize:
                    w, h = map(int, resize.lower().split("x"))
                    img = img.resize((w, h))
                base, _ = os.path.splitext(file)
                out_file = f"{base}_converted.{out_format}"
                if out_format in ["jpg", "jpeg", "webp"]:
                    img = img.convert("RGB")
                    img.save(out_file, quality=quality)
                else:
                    img.save(out_file)
                self._log(self.image_log, f"Converted: {file} -> {out_file}")
            except Exception as e:
                self._log(self.image_log, f"Error: {file} -> {e}")
        messagebox.showinfo("Done", "Image conversion finished.")

    def _run_command(self, cmd, log_widget):
        self._log(log_widget, f"Running: {' '.join(cmd)}")
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        for line in process.stdout:
            self._log(log_widget, line.strip())
        process.wait()

    def _log(self, widget, message):
        widget.config(state="normal")
        widget.insert(tk.END, message + "\n")
        widget.see(tk.END)
        widget.config(state="disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = MediaConverterGUI(root)
    root.mainloop()

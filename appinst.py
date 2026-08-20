import customtkinter as ctk
from customtkinter import filedialog
from tkinterdnd2 import TkinterDnD, DND_FILES
from PIL import Image, ImageSequence
import os
import threading
import sys
import subprocess
import shutil

# Safe OpenCV import for portability
try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False

def get_magick_path():
    # Detect PyInstaller's temporary folder if bundled into .exe
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, "magick.exe")
    # Development fallback: check current workspace folder
    local_exe = os.path.join(os.path.dirname(__file__), "magick.exe")
    return local_exe if os.path.exists(local_exe) else "magick"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class DragDropWindow(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

class GIFConverterApp(DragDropWindow):
    def __init__(self):
        super().__init__()
        self.title("Media Resizer for Google Slides")
        self.geometry("900x650") 
        self.files_data = {}

        # --- LOGO & ICON INTEGRATION ---
        icon_path = os.path.join(sys._MEIPASS, "logo.ico") if hasattr(sys, '_MEIPASS') else "logo.ico"
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)
        
        # Cache the Magick path once on startup
        self.magick_exe = get_magick_path()

        # Main Title
        self.title_label = ctk.CTkLabel(self, text="Media Resizer for Google Slides", font=("Helvetica", 22, "bold"))
        self.title_label.pack(pady=(15, 10))

        # Task Menus (Tabs)
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=5)

        self.tab_image = self.tabview.add("Images ➔ GIF")
        self.tab_video = self.tabview.add("Video ➔ GIF")
        self.tab_optimize = self.tabview.add("Optimize GIF")

        # Scrollable Queues
        self.queue_image = ctk.CTkScrollableFrame(self.tab_image, fg_color="transparent")
        self.queue_image.pack(fill="both", expand=True)
        ctk.CTkLabel(self.queue_image, text="↓ Drop JPG or PNG files here ↓", text_color="gray").pack(pady=20)
        
        self.queue_video = ctk.CTkScrollableFrame(self.tab_video, fg_color="transparent")
        self.queue_video.pack(fill="both", expand=True)
        ctk.CTkLabel(self.queue_video, text="↓ Drop MP4 files here ↓", text_color="gray").pack(pady=20)

        self.queue_optimize = ctk.CTkScrollableFrame(self.tab_optimize, fg_color="transparent")
        self.queue_optimize.pack(fill="both", expand=True)
        ctk.CTkLabel(self.queue_optimize, text="↓ Drop GIF files here ↓", text_color="gray").pack(pady=20)

        # Drop Zone & Bindings
        self.drop_target_register(DND_FILES)
        self.dnd_bind('<<Drop>>', self.handle_drop)

        # Global Buttons
        self.button_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.button_frame.pack(pady=15)

        self.browse_btn = ctk.CTkButton(self.button_frame, text="Browse Files", fg_color="#3498db", height=40, command=self.browse_files)
        self.browse_btn.pack(side="left", padx=10)

        self.convert_btn = ctk.CTkButton(self.button_frame, text="Process All Queues", fg_color="#28a745", height=40, command=self.start_processing)
        self.convert_btn.pack(side="left", padx=10)

        # Status Bar
        self.status_bar = ctk.CTkLabel(self, text="Ready to process.", text_color="gray", font=("Helvetica", 12))
        self.status_bar.pack(side="bottom", pady=(0, 10))

        # --- DEVELOPER SIGNATURE (CC BY 4.0) ---
        self.signature = ctk.CTkLabel(self, text="CC BY 4.0 • Rafael Merino", text_color="#666666", font=("Helvetica", 10))
        self.signature.place(relx=0.98, rely=0.98, anchor="se")

        # --- AUTO-LOAD FILES PASSED FROM RIGHT-CLICK / CONTEXT MENU ---
        if len(sys.argv) > 1:
            for arg in sys.argv[1:]:
                if os.path.exists(arg):
                    self.after(300, lambda p=arg: self.route_file(p))

    # --- ROUTING & QUEUE MANAGEMENT ---

    def route_file(self, f):
        if f in self.files_data: return
        ext = f.lower().split(".")[-1]
        if ext in ["jpg", "jpeg", "png"]:
            self.tabview.set("Images ➔ GIF")
            self.add_image_row(f)
        elif ext == "mp4":
            self.tabview.set("Video ➔ GIF")
            self.add_video_row(f)
        elif ext == "gif":
            self.tabview.set("Optimize GIF")
            self.add_optimize_row(f)

    def handle_drop(self, event):
        files = self.tk.splitlist(event.data)
        for f in files: self.route_file(f)

    def browse_files(self):
        files = filedialog.askopenfilenames(title="Select Media Files", filetypes=[("Media", "*.jpg *.jpeg *.png *.mp4 *.gif")])
        for f in files: self.route_file(f)

    def remove_file(self, filepath, row_ui):
        row_ui.destroy()
        if filepath in self.files_data:
            del self.files_data[filepath]

    def log_status(self, msg):
        print(msg)
        self.after(0, lambda: self.status_bar.configure(text=msg))

    # --- UI ROW GENERATION ---

    def add_image_row(self, filepath):
        filename = os.path.basename(filepath)
        width, height = 1000, 1000
        entropy = 7.0 
        try:
            with Image.open(filepath) as img:
                width, height = img.size
                entropy = img.convert("L").entropy()
        except Exception: 
            pass
            
        base_mb = (width * height) / (1024 * 1024) 
        compression_ratio = (entropy / 8.0) * 0.6 + 0.05
        
        row = ctk.CTkFrame(self.queue_image)
        row.pack(fill="x", pady=5)
        
        ctk.CTkLabel(row, text=f"{filename[:25]}...", width=200, anchor="w").pack(side="left", padx=10)
        est_label = ctk.CTkLabel(row, text="Est: -- MB", text_color="#f39c12", width=80)
        est_label.pack(side="left")
        
        def update_est(v):
            qual = int(v)
            qual_val.configure(text=f"{qual}%")
            est_size = base_mb * (qual / 100.0)**2 * compression_ratio
            est_label.configure(text=f"Est: {max(0.1, est_size):.1f} MB")

        ctk.CTkButton(row, text="X", width=30, fg_color="#e74c3c", hover_color="#c0392b", command=lambda f=filepath, r=row: self.remove_file(f, r)).pack(side="right", padx=5)

        qual_val = ctk.CTkLabel(row, text="90%", width=40)
        slider = ctk.CTkSlider(row, from_=10, to=100, width=150, command=update_est)
        slider.set(90)
        qual_val.pack(side="right", padx=5)
        slider.pack(side="right", padx=5)
        ctk.CTkLabel(row, text="Quality:").pack(side="right")
        
        update_est(90)
        self.files_data[filepath] = {"type": "image", "slider": slider}

    def add_video_row(self, filepath):
        filename = os.path.basename(filepath)
        row = ctk.CTkFrame(self.queue_video)
        row.pack(fill="x", pady=5)
        
        duration = 5.0 
        width, height = 1920, 1080 
        try:
            if HAS_CV2:
                cap = cv2.VideoCapture(filepath)
                if cap.isOpened():
                    width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
                    height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
                    fps_src = cap.get(cv2.CAP_PROP_FPS)
                    frames_src = cap.get(cv2.CAP_PROP_FRAME_COUNT)
                    if fps_src > 0: duration = frames_src / fps_src
                cap.release()
        except Exception: 
            pass
        
        ctk.CTkLabel(row, text=f"{filename[:20]}...", width=150, anchor="w").pack(side="left", padx=10)
        est_label = ctk.CTkLabel(row, text="Est: -- MB", text_color="#f39c12", width=80)
        est_label.pack(side="left")
        
        def update_est(*args):
            q = qual.get()
            f = fps.get()
            qual_val.configure(text=f"{int(q)}%")
            fps_val.configure(text=f"{int(f)} FPS")
            
            scaled_w = width * (q / 100.0)
            scaled_h = height * (q / 100.0)
            pixels_per_frame = scaled_w * scaled_h
            out_frames = duration * f
            total_bytes = pixels_per_frame * out_frames * 0.65
            
            est_size = total_bytes / (1024 * 1024)
            est_label.configure(text=f"Est: {max(0.1, est_size):.1f} MB")

        ctk.CTkButton(row, text="X", width=30, fg_color="#e74c3c", hover_color="#c0392b", command=lambda f=filepath, r=row: self.remove_file(f, r)).pack(side="right", padx=5)

        fps_val = ctk.CTkLabel(row, text="10 FPS", width=50)
        fps = ctk.CTkSlider(row, from_=1, to=30, width=90, command=update_est)
        fps.set(10)
        fps_val.pack(side="right", padx=2)
        fps.pack(side="right", padx=2)
        
        qual_val = ctk.CTkLabel(row, text="80%", width=40)
        qual = ctk.CTkSlider(row, from_=10, to=100, width=90, command=update_est)
        qual.set(80)
        qual_val.pack(side="right", padx=2)
        qual.pack(side="right", padx=2)
        
        update_est()
        self.files_data[filepath] = {"type": "video", "fps": fps, "qual": qual}

    def add_optimize_row(self, filepath):
        filename = os.path.basename(filepath)
        is_animated = False
        try:
            with Image.open(filepath) as img: 
                is_animated = getattr(img, "is_animated", False)
        except Exception: 
            pass
            
        base_mb = os.path.getsize(filepath) / (1024 * 1024) if os.path.exists(filepath) else 15.0
        
        row = ctk.CTkFrame(self.queue_optimize)
        row.pack(fill="x", pady=5)
        
        ctk.CTkLabel(row, text=f"{filename[:20]}...", width=150, anchor="w").pack(side="left", padx=10)
        est_label = ctk.CTkLabel(row, text="Est: -- MB", text_color="#f39c12", width=80)
        est_label.pack(side="left")
        
        def update_est(*args):
            q = qual.get()
            d = drop.get() if is_animated else 1
            qual_val.configure(text=f"{int(q)}%")
            if is_animated:
                drop_val.configure(text=f"1 in {int(d)}")
            est_size = base_mb * (q / 100.0)**2 * (1.0 / d) * 1.1
            est_label.configure(text=f"Est: {max(0.1, est_size):.1f} MB")

        ctk.CTkButton(row, text="X", width=30, fg_color="#e74c3c", hover_color="#c0392b", command=lambda f=filepath, r=row: self.remove_file(f, r)).pack(side="right", padx=5)

        if is_animated:
            drop_val = ctk.CTkLabel(row, text="1 in 2", width=50)
            drop = ctk.CTkSlider(row, from_=1, to=5, number_of_steps=4, width=80, command=update_est)
            drop.set(2)
            drop_val.pack(side="right", padx=2)
            drop.pack(side="right", padx=2)
            ctk.CTkLabel(row, text="Keep:").pack(side="right")
        else:
            drop = None

        qual_val = ctk.CTkLabel(row, text="80%", width=40)
        qual = ctk.CTkSlider(row, from_=10, to=100, width=80, command=update_est)
        qual.set(80)
        qual_val.pack(side="right", padx=2)
        qual.pack(side="right", padx=2)
        ctk.CTkLabel(row, text="Qual:").pack(side="right")        
        
        update_est()
        self.files_data[filepath] = {"type": "gif", "animated": is_animated, "qual": qual, "drop": drop}

    # --- PROCESSING ENGINE ---

    def start_processing(self):
        if not self.files_data:
            self.log_status("Queue is empty. Add files first.")
            return
            
        self.convert_btn.configure(text="Processing...", fg_color="#f39c12", state="disabled")
        self.log_status("Starting background processing thread...")
        thread = threading.Thread(target=self.process_queues)
        thread.start()

    def process_queues(self):
        total = len(self.files_data)
        current = 1
        
        for filepath, data in list(self.files_data.items()):
            file_type = data["type"]
            filename = os.path.basename(filepath)
            self.log_status(f"[{current}/{total}] Processing {filename}...")
            
            if file_type == "image": 
                self.convert_image(filepath)
            elif file_type == "video": 
                self.convert_video(filepath) 
            elif file_type == "gif": 
                self.convert_gif(filepath)
                
            current += 1
                
        self.convert_btn.configure(text="Process All Queues", fg_color="#28a745", state="normal")
        self.log_status("All queues processed successfully!")
        
    def convert_image(self, filepath):
        try:
            scale_pct = int(self.files_data[filepath]["slider"].get())
            base_name = os.path.splitext(filepath)[0]
            out_path = f"{base_name}_converted.gif"
            
            cmd = [
                self.magick_exe, filepath, 
                "-background", "white", 
                "-alpha", "remove", 
                "-alpha", "off"
            ]
            
            if scale_pct < 100:
                cmd.extend(["-filter", "Lanczos", "-resize", f"{scale_pct}%"])
                
            cmd.extend([
                "-treedepth", "8", 
                "-dither", "FloydSteinberg", 
                "-colors", "256", 
                out_path
            ])
            
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.log_status(f"Success! Saved to: {os.path.basename(out_path)}")

        except Exception as e:
            self.log_status(f"Error converting image: {e}")

    def convert_video(self, filepath):
        if not HAS_CV2:
            self.log_status("ERROR: OpenCV not found. Run 'pip install opencv-python'.")
            return

        try:
            target_fps = int(self.files_data[filepath]["fps"].get())
            scale_pct = int(self.files_data[filepath]["qual"].get())
            base_name = os.path.splitext(filepath)[0]
            out_path = f"{base_name}_converted.gif"
            
            temp_dir = f"{base_name}_temp_frames"
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)
                
            self.log_status(f"Extracting frames from {os.path.basename(filepath)}...")
            cap = cv2.VideoCapture(filepath)
            source_fps = cap.get(cv2.CAP_PROP_FPS)
            if source_fps == 0: source_fps = 30
            frame_skip = max(1, int(source_fps / target_fps))
            
            count = 0
            saved_count = 0
            while True:
                ret, frame = cap.read()
                if not ret: break
                
                if count % frame_skip == 0:
                    frame_path = os.path.join(temp_dir, f"frame_{saved_count:04d}.png")
                    cv2.imwrite(frame_path, frame)
                    saved_count += 1
                count += 1
            cap.release()
            
            self.log_status(f"Stitching {saved_count} frames in ImageMagick... (This may take a moment)")
            delay = int(100 / target_fps)
            
            cmd = [
                self.magick_exe, 
                "-delay", str(delay), 
                os.path.join(temp_dir, "frame_*.png"),
                "-resize", f"{scale_pct}%",
                "-treedepth", "8", 
                "-dither", "FloydSteinberg", 
                "-colors", "256", 
                "-loop", "0",
                out_path
            ]
            
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            shutil.rmtree(temp_dir, ignore_errors=True)
            
            self.log_status(f"Success! Saved to: {os.path.basename(out_path)}")
            
        except Exception as e:
            self.log_status(f"Error converting video: {e}")

    def convert_gif(self, filepath):
        try:
            scale_pct = int(self.files_data[filepath]["qual"].get())
            is_animated = self.files_data[filepath]["animated"]
            base_name = os.path.splitext(filepath)[0]
            out_path = f"{base_name}_optimized.gif"

            if not is_animated:
                self.log_status(f"Optimizing static GIF: {os.path.basename(filepath)}...")
                cmd = [
                    self.magick_exe, filepath,
                    "-resize", f"{scale_pct}%",
                    "-treedepth", "8",
                    "-dither", "FloydSteinberg",
                    "-colors", "256",
                    out_path
                ]
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.log_status(f"Success! Saved to: {os.path.basename(out_path)}")
                
            else:
                self.log_status(f"Extracting frames to optimize animated GIF: {os.path.basename(filepath)}...")
                drop = int(self.files_data[filepath]["drop"].get())
                temp_dir = f"{base_name}_temp_gif_frames"
                if not os.path.exists(temp_dir):
                    os.makedirs(temp_dir)

                img = Image.open(filepath)
                original_delay = img.info.get('duration', 100) 
                if original_delay == 0: original_delay = 100
                
                magick_delay = int((original_delay * drop) / 10)
                if magick_delay == 0: magick_delay = 10

                count = 0
                saved_count = 0
                for frame in ImageSequence.Iterator(img):
                    if count % drop == 0:
                        frame_path = os.path.join(temp_dir, f"frame_{saved_count:04d}.png")
                        frame.convert("RGBA").save(frame_path)
                        saved_count += 1
                    count += 1
                img.close()

                self.log_status(f"Stitching {saved_count} optimized frames in ImageMagick...")
                cmd = [
                    self.magick_exe,
                    "-delay", str(magick_delay),
                    os.path.join(temp_dir, "frame_*.png"),
                    "-resize", f"{scale_pct}%",
                    "-treedepth", "8",
                    "-dither", "FloydSteinberg",
                    "-colors", "256",
                    "-loop", "0",
                    out_path
                ]
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

                shutil.rmtree(temp_dir, ignore_errors=True)

                self.log_status(f"Success! Saved to: {os.path.basename(out_path)}")

        except Exception as e:
            self.log_status(f"Error optimizing GIF: {e}")

if __name__ == "__main__":
    app = GIFConverterApp()
    app.mainloop()
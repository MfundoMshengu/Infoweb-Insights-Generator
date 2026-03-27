import customtkinter as ctk
from tkinter import filedialog
from PIL import Image  # Required for handling the logo image
import os
import threading
import insightsGen as IG

import customtkinter as ctk
from PIL import Image





class SplashScreen(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        
        script_dir = os.path.dirname(os.path.abspath(__file__))
        splash_path = os.path.join(script_dir, "..", "..", "Assets", "Images", "Splash_with_Name.png")

        w, h = 572, 400
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")
        
        # Load splash image
        splash_img = ctk.CTkImage(
            light_image=Image.open(splash_path),  # replace with your image path
            size=(w, h-40)  # leave space at bottom for progress bar
        )
        
        # Image label fills most of the window
        self.img_label = ctk.CTkLabel(self, image=splash_img, text="")
        self.img_label.pack(expand=True, fill="both")
        
        # Progress bar anchored at bottom
        self.prog = ctk.CTkProgressBar(self, width=w-50, progress_color='red')
        self.prog.pack(side="bottom", pady=10)
        self.prog.start()
        
        # Close splash after 4 seconds
        self.after(4000, self.finish)

    def finish(self):
        self.master.deiconify()
        self.destroy()


class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Excel Automation")
        self.geometry("600x450")
        self.withdraw() 
        
        self.current_file_path = None
        self.stop_event = threading.Event()
        
        # Main container that holds all views
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(expand=True, fill="both", padx=20, pady=20)

        # 1. Initialize Views
        self.setup_select_view()
        self.setup_execute_view()
        self.setup_loading_view()
        self.setup_complete_view()

        # 2. Setup the Logo (Top Right)
        # Using os.path.join to ensure Windows handles the backslashes correctly
        script_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(script_dir, "..", "..", "Assets", "Images", "logo_voda.png")
        self.setup_logo(logo_path)

        self.show_frame(self.select_frame)
        self.splash = SplashScreen(self)

    def setup_logo(self, path):
        """Places a non-moving logo in the top right corner of the window"""
        try:
            # CTkImage handles scaling and high-DPI screens automatically
            logo_img = ctk.CTkImage(
                light_image=Image.open(path),
                dark_image=Image.open(path),
                size=(128.7, 90)
            )
            # Use 'self' as parent so the logo stays visible when frames switch
            self.logo_label = ctk.CTkLabel(self, image=logo_img, text="")
            
            # relx=1.0 pins it to the right; anchor="ne" ensures it grows from the corner
            # x=-20 and y=20 provide 'breathing room' from the edges
            self.logo_label.place(relx=1.0, rely=0.0, anchor="ne", x=-20, y=20)
        except Exception as e:
            print(f"Logo load failed: {e}. Check path: {path}")

    # --- VIEW SETUP (CENTRED) ---

    def setup_select_view(self):
        self.select_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        # expand=True on widgets shares the parent's space, effectively centering them
        ctk.CTkLabel(self.select_frame, text="Select Excel File", font=("Arial", 22, "bold")).pack(expand=True)
        ctk.CTkButton(self.select_frame, text="Browse Files", command=self.browse_logic).pack(expand=True)

    def setup_execute_view(self):
        self.execute_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(self.execute_frame, text="File Ready", font=("Arial", 20, "bold")).pack(expand=True)
        self.file_label = ctk.CTkLabel(self.execute_frame, text="", font=("Arial", 12, "italic"))
        self.file_label.pack(expand=True)
        ctk.CTkButton(self.execute_frame, text="Start Processing", command=self.start_thread).pack(expand=True)

    def setup_loading_view(self):
        self.loading_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(self.loading_frame, text="Processing...", font=("Arial", 22, "bold")).pack(expand=True)
        self.loader = ctk.CTkProgressBar(self.loading_frame, width=400, mode="indeterminate")
        self.loader.pack(expand=True)
        self.btn_cancel = ctk.CTkButton(self.loading_frame, text="Cancel Task", 
                                        fg_color="#a13333", hover_color="#7a2525",
                                        command=self.cancel_task)
        self.btn_cancel.pack(expand=True)

    def setup_complete_view(self):
        self.complete_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.status_header = ctk.CTkLabel(self.complete_frame, text="Finished", font=("Arial", 26, "bold"))
        self.status_header.pack(expand=True)
        ctk.CTkButton(self.complete_frame, text="Home", command=self.reset).pack(expand=True)

    # --- LOGIC ---

    def show_frame(self, frame):
        """Switches between views by hiding others and showing the target"""
        for f in [self.select_frame, self.execute_frame, self.loading_frame, self.complete_frame]:
            f.pack_forget()
        # fill="both" and expand=True ensures the frame fills the entire container
        frame.pack(expand=True, fill="both")

    def browse_logic(self):
        path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls")])
        if path:
            self.current_file_path = path
            self.file_label.configure(text=f"Selected: {os.path.basename(path)}")
            self.show_frame(self.execute_frame)

    def start_thread(self):
        """Initiates the background processing to keep the GUI responsive"""
        self.show_frame(self.loading_frame)
        self.loader.start()
        self.stop_event.clear()
        
        # Start work in a background thread
        threading.Thread(target=self.process_wrapper, 
                         args=(self.current_file_path, self.stop_event), 
                         daemon=True).start()

    def cancel_task(self):
        """Sets the event flag to signal the background thread to stop"""
        self.stop_event.set()
        print("User requested cancellation.")

    def process_wrapper(self, path, stop_evt):
        """Executes the heavy task and schedules the UI update once done"""
        IG.run_heavy_task(path, stop_evt)
        # Using self.after(0, ...) is vital—it ensures UI changes happen on the MAIN thread
        self.after(0, self.finish)

    def finish(self):
        """Final UI update based on success or cancellation"""
        self.loader.stop()
        if self.stop_event.is_set():
            self.status_header.configure(text="Task Cancelled", text_color="#a13333")
        else:
            self.status_header.configure(text="Task Complete!", text_color="#2ecc71")
            
        self.show_frame(self.complete_frame)

    def reset(self):
        self.show_frame(self.select_frame)

if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    app = MainApp()
    app.mainloop()

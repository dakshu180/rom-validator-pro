import os
import hashlib
import threading
from tkinter import filedialog
import customtkinter as ctk

# Configure modern UI settings
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ROMValidatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Custom ROM Integrity Validator")
        self.geometry("550x550")
        self.resizable(False, False)

        self.selected_file = ""

        # --- Header ---
        self.title_label = ctk.CTkLabel(
            self, text="ROM Integrity Validator", font=("Arial", 22, "bold")
        )
        self.title_label.pack(pady=(20, 5))

        self.desc_label = ctk.CTkLabel(
            self,
            text="Verify .zip and .img checksums before flashing to prevent soft-bricks.",
            font=("Arial", 12),
            text_color="#8B949E",
        )
        self.desc_label.pack(pady=(0, 20))

        # --- File Selection ---
        self.file_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.file_frame.pack(pady=10, fill="x", padx=40)

        self.file_entry = ctk.CTkEntry(
            self.file_frame,
            placeholder_text="Select ROM or Recovery file...",
            width=350,
            height=38,
        )
        self.file_entry.pack(side="left", padx=(0, 10))

        self.browse_btn = ctk.CTkButton(
            self.file_frame, text="Browse", width=90, height=38, command=self.browse_file
        )
        self.browse_btn.pack(side="right")

        # --- Expected Hash Input ---
        self.hash_label = ctk.CTkLabel(
            self, text="Paste Expected Hash (Provided by Developer):", font=("Arial", 12, "bold")
        )
        self.hash_label.pack(anchor="w", padx=40, pady=(15, 5))

        self.hash_entry = ctk.CTkEntry(
            self,
            placeholder_text="e.g., a1b2c3d4e5f6...",
            width=470,
            height=38,
        )
        self.hash_entry.pack(padx=40)

        # --- Algorithm Selection ---
        self.algo_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.algo_frame.pack(pady=15, fill="x", padx=40)

        self.algo_label = ctk.CTkLabel(self, text="Algorithm:", font=("Arial", 12, "bold"))
        self.algo_label.pack(side="left", in_=self.algo_frame, padx=(0, 10))

        self.algo_var = ctk.StringVar(value="SHA-256")
        self.algo_dropdown = ctk.CTkOptionMenu(
            self.algo_frame,
            values=["SHA-256", "MD5", "SHA-1"],
            variable=self.algo_var,
            width=120
        )
        self.algo_dropdown.pack(side="left", in_=self.algo_frame)

        # --- Action & Progress ---
        self.validate_btn = ctk.CTkButton(
            self,
            text="Calculate & Validate Integrity",
            width=470,
            height=45,
            font=("Arial", 14, "bold"),
            command=self.start_validation_thread,
        )
        self.validate_btn.pack(pady=(10, 15))

        self.progress_bar = ctk.CTkProgressBar(self, width=470)
        self.progress_bar.pack(pady=5)
        self.progress_bar.set(0)

        # --- Output Result Box ---
        self.result_box = ctk.CTkTextbox(self, width=470, height=80, font=("Consolas", 12))
        self.result_box.pack(pady=15)
        self.result_box.insert("0.0", "Ready to validate.\n")
        self.result_box.configure(state="disabled")

    def log(self, text, color=None):
        self.result_box.configure(state="normal")
        self.result_box.delete("0.0", "end")
        self.result_box.insert("end", text)
        if color:
            self.result_box.configure(text_color=color)
        else:
            self.result_box.configure(text_color="#FFFFFF")
        self.result_box.configure(state="disabled")

    def browse_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("ROM/Image Files", "*.zip *.img *.tar *.md5"), ("All Files", "*.*")]
        )
        if file_path:
            self.selected_file = file_path
            self.file_entry.delete(0, "end")
            self.file_entry.insert(0, file_path)
            self.log(f"Selected: {os.path.basename(file_path)}")
            self.progress_bar.set(0)

    def start_validation_thread(self):
        if not self.selected_file or not os.path.exists(self.selected_file):
            self.log("Error: Please select a valid file first.", color="#DA3633")
            return
            
        expected_hash = self.hash_entry.get().strip().lower()
        if not expected_hash:
            self.log("Error: Please paste the expected hash to compare.", color="#DA3633")
            return

        self.validate_btn.configure(state="disabled")
        self.log("Calculating hash... Please wait. (Large files may take a moment)")
        
        # Run hashing in a background thread to prevent UI freezing
        thread = threading.Thread(target=self.calculate_and_compare, args=(expected_hash,))
        thread.start()

    def calculate_and_compare(self, expected_hash):
        algo = self.algo_var.get()
        
        if algo == "SHA-256":
            hasher = hashlib.sha256()
        elif algo == "MD5":
            hasher = hashlib.md5()
        else:
            hasher = hashlib.sha1()

        file_size = os.path.getsize(self.selected_file)
        processed_size = 0
        
        try:
            # Read in 64kb chunks to handle massive 3GB+ files safely
            with open(self.selected_file, 'rb') as f:
                while chunk := f.read(65536):
                    hasher.update(chunk)
                    processed_size += len(chunk)
                    
                    # Update progress bar safely from thread
                    progress = processed_size / file_size
                    self.after(0, self.progress_bar.set, progress)

            calculated_hash = hasher.hexdigest()

            if calculated_hash == expected_hash:
                result_text = f"✅ INTEGRITY VERIFIED\n\nCalculated: {calculated_hash}\nExpected:   {expected_hash}\n\nSafe to flash."
                self.after(0, self.log, result_text, "#238636")
            else:
                result_text = f"❌ CRITICAL MISMATCH (DO NOT FLASH)\n\nCalculated: {calculated_hash}\nExpected:   {expected_hash}\n\nFile is corrupted."
                self.after(0, self.log, result_text, "#DA3633")

        except Exception as e:
            self.after(0, self.log, f"Error processing file: {str(e)}", "#DA3633")
            
        finally:
            self.after(0, self.validate_btn.configure, {"state": "normal"})


if __name__ == "__main__":
    app = ROMValidatorApp()
    app.mainloop()
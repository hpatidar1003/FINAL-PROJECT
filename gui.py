"""
Steganography GUI Application
============================

Author: [Your Name]
Date: 2024

A user-friendly graphical interface for the steganography toolkit.
Built with Tkinter for cross-platform compatibility and ease of use.

Features:
- Intuitive drag-and-drop style interface
- Real-time preview of decoded content
- Support for both image and video steganography
- Integrated encryption/decryption capabilities
"""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from lsb import encode_image, decode_image
from video import encode_frames, decode_frames
import crypto as crypto_utils


class App(tk.Tk):
    """
    Main application window for the steganography toolkit.
    
    Provides an intuitive interface for both beginners and advanced users
    to perform steganographic operations without command-line knowledge.
    """
    
    def __init__(self) -> None:
        super().__init__()
        self.title("🕵️ Steganography Toolkit - Hide Secrets in Images")
        self.geometry("800x600")
        self.minsize(700, 500)
        
        # Configure styling
        self._configure_styles()
        self._build()

    def _configure_styles(self) -> None:
        """Configure modern styling for the GUI components."""
        # Configure ttk styles for a more modern look
        style = ttk.Style()
        
        # Set a modern theme
        try:
            style.theme_use('clam')  # Modern theme
        except tk.TclError:
            pass  # Fall back to default if theme not available
            
        # Configure button styles
        style.configure('Modern.TButton', 
                       padding=(10, 5),
                       font=('Segoe UI', 9, 'bold'))
        
        # Configure frame styles
        style.configure('Card.TFrame', 
                       relief='raised', 
                       borderwidth=1)

    def _build(self) -> None:
        """Build the main GUI layout with modern styling."""
        # Create main container with padding
        main_container = tk.Frame(self, bg='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Add welcome header
        self._build_header(main_container)

        # Create notebook for tabbed interface
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        # Image steganography tab
        self.image_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.image_frame, text="🖼️ Image Steganography")
        self._build_image_tab(self.image_frame)

        # Video steganography tab
        self.video_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.video_frame, text="🎬 Video Steganography")
        self._build_video_tab(self.video_frame)

    def _build_header(self, parent: tk.Frame) -> None:
        """Build the application header with title and description."""
        header_frame = tk.Frame(parent, bg='#2c3e50', height=80)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, 
                              text="🕵️ Steganography Toolkit", 
                              font=('Segoe UI', 16, 'bold'),
                              fg='white', bg='#2c3e50')
        title_label.pack(pady=10)
        
        subtitle_label = tk.Label(header_frame,
                                 text="Hide secrets in plain sight using advanced LSB techniques",
                                 font=('Segoe UI', 9),
                                 fg='#bdc3c7', bg='#2c3e50')
        subtitle_label.pack()

    def _build_image_tab(self, parent: ttk.Frame) -> None:
        """Build the image steganography tab."""
        # Create paned window for side-by-side layout
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Encode section
        encode_frame = ttk.LabelFrame(paned, text="🔒 Encode (Hide Data)", padding=15)
        paned.add(encode_frame, weight=1)
        self._build_encode(encode_frame)

        # Decode section
        decode_frame = ttk.LabelFrame(paned, text="🔓 Decode (Reveal Data)", padding=15)
        paned.add(decode_frame, weight=1)
        self._build_decode(decode_frame)

    def _build_video_tab(self, parent: ttk.Frame) -> None:
        """Build the video steganography tab."""
        self._build_video(parent)

    def _build_encode(self, frame: tk.Frame) -> None:
        # Input image
        tk.Label(frame, text="Input PNG:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.in_image_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.in_image_var, width=60).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(frame, text="Browse", command=self._choose_in_image).grid(row=0, column=2, padx=5, pady=5)

        # Output image
        tk.Label(frame, text="Output PNG:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.out_image_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.out_image_var, width=60).grid(row=1, column=1, padx=5, pady=5)
        tk.Button(frame, text="Browse", command=self._choose_out_image).grid(row=1, column=2, padx=5, pady=5)

        # Text or file
        tk.Label(frame, text="Text to hide:").grid(row=2, column=0, sticky="ne", padx=5, pady=5)
        self.text_box = tk.Text(frame, height=6, width=60)
        self.text_box.grid(row=2, column=1, padx=5, pady=5, sticky="we")
        tk.Button(frame, text="Load File...", command=self._choose_payload_file).grid(row=2, column=2, padx=5, pady=5)

        # Password
        tk.Label(frame, text="Password (optional):").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        self.password_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.password_var, show="*", width=30).grid(row=3, column=1, sticky="w", padx=5, pady=5)

        tk.Button(frame, text="Encode", command=self._on_encode).grid(row=4, column=1, padx=5, pady=10, sticky="w")

        # Payload file path (optional)
        self.payload_path: Path | None = None

    def _build_decode(self, frame: tk.Frame) -> None:
        # Input image
        tk.Label(frame, text="Stego PNG:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.dec_in_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.dec_in_var, width=60).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(frame, text="Browse", command=self._choose_dec_in).grid(row=0, column=2, padx=5, pady=5)

        # Password
        tk.Label(frame, text="Password (if encrypted):").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.dec_pass_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.dec_pass_var, show="*", width=30).grid(row=1, column=1, sticky="w", padx=5, pady=5)

        # Output path (optional)
        tk.Label(frame, text="Save to file (optional):").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.dec_out_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.dec_out_var, width=60).grid(row=2, column=1, padx=5, pady=5)
        tk.Button(frame, text="Browse", command=self._choose_dec_out).grid(row=2, column=2, padx=5, pady=5)

        tk.Button(frame, text="Decode", command=self._on_decode).grid(row=3, column=1, padx=5, pady=10, sticky="w")

        # Decoded text preview
        tk.Label(frame, text="Decoded Text Preview:").grid(row=4, column=0, sticky="ne", padx=5, pady=5)
        self.dec_text = tk.Text(frame, height=6, width=60)
        self.dec_text.grid(row=4, column=1, padx=5, pady=5, sticky="we")

    def _build_video(self, frame: tk.Frame) -> None:
        # Input frames dir
        tk.Label(frame, text="Input Frames Dir:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.v_in_dir = tk.StringVar()
        tk.Entry(frame, textvariable=self.v_in_dir, width=60).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(frame, text="Browse", command=self._choose_v_in).grid(row=0, column=2, padx=5, pady=5)

        # Output frames dir
        tk.Label(frame, text="Output Frames Dir:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.v_out_dir = tk.StringVar()
        tk.Entry(frame, textvariable=self.v_out_dir, width=60).grid(row=1, column=1, padx=5, pady=5)
        tk.Button(frame, text="Browse", command=self._choose_v_out).grid(row=1, column=2, padx=5, pady=5)

        # Payload text/file for video
        tk.Label(frame, text="Text to hide (video):").grid(row=2, column=0, sticky="ne", padx=5, pady=5)
        self.v_text_box = tk.Text(frame, height=4, width=60)
        self.v_text_box.grid(row=2, column=1, padx=5, pady=5, sticky="we")
        tk.Button(frame, text="Load File...", command=self._choose_v_payload_file).grid(row=2, column=2, padx=5, pady=5)

        # Password
        tk.Label(frame, text="Password (optional):").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        self.v_password_var = tk.StringVar()
        tk.Entry(frame, textvariable=self.v_password_var, show="*", width=30).grid(row=3, column=1, sticky="w", padx=5, pady=5)

        # Buttons
        tk.Button(frame, text="Video Encode", command=self._on_video_encode).grid(row=4, column=1, padx=5, pady=10, sticky="w")
        tk.Button(frame, text="Video Decode", command=self._on_video_decode).grid(row=4, column=1, padx=5, pady=10, sticky="e")

        # Decoded text preview
        tk.Label(frame, text="Decoded Text Preview:").grid(row=5, column=0, sticky="ne", padx=5, pady=5)
        self.v_dec_text = tk.Text(frame, height=4, width=60)
        self.v_dec_text.grid(row=5, column=1, padx=5, pady=5, sticky="we")

        # Video payload file path (optional)
        self.v_payload_path: Path | None = None

    # --- Callbacks ---
    def _choose_in_image(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("PNG Images", "*.png")])
        if path:
            self.in_image_var.set(path)

    def _choose_out_image(self) -> None:
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Images", "*.png")])
        if path:
            self.out_image_var.set(path)

    def _choose_payload_file(self) -> None:
        path = filedialog.askopenfilename()
        if path:
            self.payload_path = Path(path)
            self.text_box.delete("1.0", tk.END)
            self.text_box.insert("1.0", f"[File selected: {self.payload_path.name}]")

    def _on_encode(self) -> None:
        in_img = self.in_image_var.get()
        out_img = self.out_image_var.get()
        if not in_img or not out_img:
            messagebox.showerror("Error", "Please choose input and output PNG paths.")
            return
        if self.payload_path is not None:
            payload = self.payload_path.read_bytes()
        else:
            text = self.text_box.get("1.0", tk.END).strip()
            if not text:
                messagebox.showerror("Error", "Enter text or choose a file to hide.")
                return
            payload = text.encode("utf-8")
        password = self.password_var.get().strip() or None
        try:
            if password:
                payload = crypto_utils.encrypt_with_password(payload, password)
            encode_image(in_img, out_img, payload)
            messagebox.showinfo("Success", f"Written: {out_img}")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _choose_dec_in(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("PNG Images", "*.png")])
        if path:
            self.dec_in_var.set(path)

    def _choose_dec_out(self) -> None:
        path = filedialog.asksaveasfilename()
        if path:
            self.dec_out_var.set(path)

    def _on_decode(self) -> None:
        in_img = self.dec_in_var.get()
        if not in_img:
            messagebox.showerror("Error", "Choose a PNG with hidden data.")
            return
        out_path = self.dec_out_var.get().strip() or None
        password = self.dec_pass_var.get().strip() or None
        try:
            data = decode_image(in_img)
            if crypto_utils.is_encrypted(data):
                if not password:
                    messagebox.showerror("Error", "Payload is encrypted. Provide password.")
                    return
                data = crypto_utils.decrypt_with_password(data, password)
            if out_path:
                Path(out_path).write_bytes(data)
                messagebox.showinfo("Saved", f"Saved: {out_path}")
            else:
                self.dec_text.delete("1.0", tk.END)
                # Try to display as text, otherwise show a hint
                try:
                    self.dec_text.insert("1.0", data.decode("utf-8"))
                except UnicodeDecodeError:
                    self.dec_text.insert("1.0", "[Binary data decoded. Use 'Save to file' to store it.]")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    # --- Video callbacks ---
    def _choose_v_in(self) -> None:
        path = filedialog.askdirectory()
        if path:
            self.v_in_dir.set(path)

    def _choose_v_out(self) -> None:
        path = filedialog.askdirectory()
        if path:
            self.v_out_dir.set(path)

    def _choose_v_payload_file(self) -> None:
        path = filedialog.askopenfilename()
        if path:
            self.v_payload_path = Path(path)
            self.v_text_box.delete("1.0", tk.END)
            self.v_text_box.insert("1.0", f"[File selected: {self.v_payload_path.name}]")

    def _on_video_encode(self) -> None:
        in_dir = self.v_in_dir.get().strip()
        out_dir = self.v_out_dir.get().strip()
        if not in_dir or not out_dir:
            messagebox.showerror("Error", "Choose input and output frames directories.")
            return
        if self.v_payload_path is not None:
            payload = self.v_payload_path.read_bytes()
        else:
            text = self.v_text_box.get("1.0", tk.END).strip()
            if not text:
                messagebox.showerror("Error", "Enter text or choose a file to hide.")
                return
            payload = text.encode("utf-8")
        password = self.v_password_var.get().strip() or None
        try:
            if password:
                payload = crypto_utils.encrypt_with_password(payload, password)
            encode_frames(in_dir, out_dir, payload)
            messagebox.showinfo("Success", f"Written stego frames to: {out_dir}")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _on_video_decode(self) -> None:
        in_dir = self.v_in_dir.get().strip()
        if not in_dir:
            messagebox.showerror("Error", "Choose frames directory.")
            return
        password = self.v_password_var.get().strip() or None
        try:
            data = decode_frames(in_dir)
            if crypto_utils.is_encrypted(data):
                if not password:
                    messagebox.showerror("Error", "Payload is encrypted. Provide password.")
                    return
                data = crypto_utils.decrypt_with_password(data, password)
            self.v_dec_text.delete("1.0", tk.END)
            try:
                self.v_dec_text.insert("1.0", data.decode("utf-8"))
            except UnicodeDecodeError:
                self.v_dec_text.insert("1.0", "[Binary data decoded. Use CLI to save to file.]")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()



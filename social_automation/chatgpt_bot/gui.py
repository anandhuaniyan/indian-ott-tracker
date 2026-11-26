import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sys, io
import shutil
import json
from pathlib import Path
from ..state import set_state, JobState

# Import bot functions
from . import desktop_bot as bot

def launch_gui():
    """GUI with three main actions:
    1. Copy to ChatGPT – draft mode (attach image + paste message)
    2. Copy back to Antigravity – placeholder for future retrieval
    3. Automation – run copy to ChatGPT then full Phase‑3 processing.
    """
    root = tk.Tk()
    root.title("ChatGPT Desktop Bot")
    dark_bg = "#1e1e1e"
    fg_color = "#e0e0e0"
    accent = "#0a84ff"
    root.configure(bg=dark_bg)

    # Movie ID entry
    ttk.Label(root, text="Movie ID:", foreground=fg_color, background=dark_bg).grid(row=0, column=0, sticky="w", padx=5, pady=5)
    movie_var = tk.StringVar()
    movie_entry = ttk.Entry(root, textvariable=movie_var)
    movie_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

    # Output area
    output_area = scrolledtext.ScrolledText(root, wrap="word", height=15, bg="#2b2b2b", fg=fg_color, insertbackground=fg_color)
    output_area.grid(row=3, column=0, columnspan=3, sticky="nsew", padx=5, pady=5)

    def run_and_capture(func, *args):
        buf = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = buf
        try:
            func(*args)
        except Exception as e:
            print(f"Unexpected error: {e}")
        finally:
            sys.stdout = old_stdout
            output_area.delete(1.0, tk.END)
            output_area.insert(tk.END, buf.getvalue())

    def copy_to_chatgpt():
        movie_id_str = movie_var.get().strip()
        if not movie_id_str:
            messagebox.showerror("Error", "Movie ID is required.")
            return
        try:
            movie_id = int(movie_id_str)
        except ValueError:
            messagebox.showerror("Error", "Movie ID must be an integer.")
            return
        run_and_capture(bot.prepare, movie_id)

    def copy_back():
        movie_id_str = movie_var.get().strip()
        if not movie_id_str:
            messagebox.showerror("Error", "Movie ID is required.")
            return
        try:
            movie_id = int(movie_id_str)
        except ValueError:
            messagebox.showerror("Error", "Movie ID must be an integer.")
            return
        # Locate package directory in ready_for_ai
        ready_root = Path(__file__).resolve().parent.parent / "ready_for_ai"
        package_dir = None
        for entry in ready_root.iterdir():
            if entry.is_dir() and entry.name.startswith(f"{movie_id}_"):
                package_dir = entry
                break
        if not package_dir:
            output_area.delete(1.0, tk.END)
            output_area.insert(tk.END, f"Package folder for movie {movie_id} not found.\n")
            return
        # Determine generated directory (same logic as phase3_capture)
        title_part = package_dir.name.split('_', 1)[1] if '_' in package_dir.name else ""
        generated_dir = Path(__file__).resolve().parent.parent / "generated" / f"{movie_id}_{title_part}"
        if not generated_dir.is_dir():
            output_area.delete(1.0, tk.END)
            output_area.insert(tk.END, f"Generated output directory not found for movie {movie_id}.\n")
            return
        # Choose an image to copy back – prefer instagram.png then pinterest.png
        img_path = None
        for candidate in [generated_dir / "instagram.png", generated_dir / "pinterest.png"]:
            if candidate.is_file():
                img_path = candidate
                break
        if not img_path:
            output_area.delete(1.0, tk.END)
            output_area.insert(tk.END, f"No generated image found in {generated_dir}.\n")
            return
        # Copy image to package as source.jpg
        dest_image = package_dir / "source.jpg"
        try:
            shutil.copy2(img_path, dest_image)
        except Exception as e:
            output_area.delete(1.0, tk.END)
            output_area.insert(tk.END, f"Failed to copy image: {e}\n")
            return
        # Copy prompt.txt if exists in generated_dir (fallback to existing one)
        prompt_src = generated_dir / "prompt.txt"
        if prompt_src.is_file():
            try:
                shutil.copy2(prompt_src, package_dir / "prompt.txt")
            except Exception as e:
                output_area.delete(1.0, tk.END)
                output_area.insert(tk.END, f"Failed to copy prompt.txt: {e}\n")
                return
        # Update manifest.json with new image path
        manifest_path = package_dir / "manifest.json"
        try:
            manifest_data = {}
            if manifest_path.is_file():
                manifest_data = json.loads(manifest_path.read_text(encoding='utf-8'))
            manifest_data["image_path"] = "source.jpg"
            manifest_path.write_text(json.dumps(manifest_data, indent=2), encoding='utf-8')
        except Exception as e:
            output_area.delete(1.0, tk.END)
            output_area.insert(tk.END, f"Failed to update manifest.json: {e}\n")
            return
        # Set state to READY_FOR_AI
        try:
            set_state(movie_id, JobState.READY_FOR_AI)
        except Exception as e:
            output_area.delete(1.0, tk.END)
            output_area.insert(tk.END, f"Failed to update state: {e}\n")
            return
        output_area.delete(1.0, tk.END)
        output_area.insert(tk.END, f"Copy back completed: image and prompt restored for movie {movie_id}. State set to READY_FOR_AI.\n")

    def automation():
        movie_id_str = movie_var.get().strip()
        if not movie_id_str:
            messagebox.showerror("Error", "Movie ID is required.")
            return
        try:
            movie_id = int(movie_id_str)
        except ValueError:
            messagebox.showerror("Error", "Movie ID must be an integer.")
            return
        # Run prepare then phase3 sequentially
        run_and_capture(bot.prepare, movie_id)
        run_and_capture(bot.phase3_capture, movie_id)

    # Buttons
    ttk.Button(root, text="Copy to ChatGPT", command=copy_to_chatgpt).grid(row=1, column=0, pady=8, padx=5, sticky="ew")
    ttk.Button(root, text="Copy back to Antigravity", command=copy_back).grid(row=1, column=1, pady=8, padx=5, sticky="ew")
    ttk.Button(root, text="Automation", command=automation).grid(row=1, column=2, pady=8, padx=5, sticky="ew")

    # Layout weight
    root.columnconfigure(0, weight=1)
    root.columnconfigure(1, weight=1)
    root.columnconfigure(2, weight=1)
    root.rowconfigure(3, weight=1)

    # Style for dark mode
    style = ttk.Style()
    try:
        style.theme_use('clam')
        style.configure('TLabel', background=dark_bg, foreground=fg_color)
        style.configure('TButton', background=accent, foreground='white')
        style.map('TButton', background=[('active', accent)])
        style.configure('TCombobox', fieldbackground="#3c3c3c", background="#3c3c3c", foreground=fg_color)
        style.configure('TEntry', fieldbackground="#3c3c3c", foreground=fg_color)
    except Exception:
        pass

    root.mainloop()

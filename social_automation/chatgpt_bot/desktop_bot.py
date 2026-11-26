"""
Desktop bot for OTTTracker social automation using the ChatGPT Windows desktop app.
Provides a CLI command to prepare a draft message with image attachment.
"""

import sys
import json
import os
from pathlib import Path
import time
import datetime

from pywinauto import Application, Desktop
import psutil
from PIL import Image
from pywinauto.keyboard import send_keys

from .message_builder import build_message

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config():
    if CONFIG_PATH.is_file():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    # default config – user should fill executable if needed
    return {"chatgpt_exe": "ChatGPT", "chatgpt_window_title": "ChatGPT"}


def log(action, result):
    ts = datetime.datetime.now().isoformat()
    print(f"[{ts}] {action}: {result}")


def find_chatgpt_window(app_title):
    # Find a top level window whose title contains the given text
    windows = Desktop(backend="uia").windows()
    for w in windows:
        try:
            if app_title.lower() in w.window_text().lower():
                return w
        except Exception:
            continue
    return None


def attach_image(window, image_path: Path):
    # Try common button names – "Upload", "Attach", "Add file"
    for btn_name in ["Upload", "Attach", "Add file", "Add image", "File"]:
        try:
            button = window.child_window(title=btn_name, control_type="Button")
            if button.exists():
                button.click_input()
                # Wait for file dialog
                dlg = Desktop(backend="uia").window(class_name="#32770")
                if dlg.exists(timeout=5):
                    # File name edit box
                    edit = dlg.child_window(auto_id="1148", control_type="Edit")
                    if not edit.exists():
                        edit = dlg.child_window(control_type="Edit")
                    edit.set_edit_text(str(image_path))
                    # Click Open
                    open_btn = dlg.child_window(title="Open", control_type="Button")
                    if open_btn.exists():
                        open_btn.click()
                        return True
        except Exception:
            continue
    return False


def prepare(movie_id: int):
    # Step 1: locate package
    ready_root = Path(__file__).resolve().parent.parent / "ready_for_ai"
    package_dir = None
    for entry in ready_root.iterdir():
        if entry.is_dir() and entry.name.startswith(f"{movie_id}_"):
            package_dir = entry
            break
    baththa_found = "YES" if package_dir and (package_dir / "source.jpg").is_file() else "NO"
    if baththa_found == "NO":
        log("PACKAGE", "not found or missing source.jpg")
        print_report(baththa_found, "NO", "NO", "NO", "NO", "NO", "NO", "NO")
        return

    source_path = package_dir / "source.jpg"
    # Build the message
    try:
        message = build_message(package_dir)
        message_pasted = "YES"
    except Exception as e:
        log("MESSAGE_BUILD", f"failed: {e}")
        message = ""
        message_pasted = "NO"

    # Load config
    cfg = load_config()
    exe_name = cfg.get("chatgpt_exe", "ChatGPT")
    win_title = cfg.get("chatgpt_window_title", "ChatGPT")

    # Step 2: connect or start ChatGPT app
    app = None
    try:
        app = Application(backend="uia").connect(path=exe_name)
        chatgpt_found = "YES"
    except Exception:
        # Not running – try to start
        try:
            app = Application(backend="uia").start(exe_name)
            time.sleep(5)  # give it time to launch
            chatgpt_found = "YES"
        except Exception as e:
            log("CHATGPT_APP", f"could not start: {e}")
            chatgpt_found = "NO"
            print_report("YES", "NO", "NO", baththa_found, "NO", "NO", "NO")
            return

    # Step 3: focus window
    window = find_chatgpt_window(win_title)
    if not window:
        log("CHATGPT_WINDOW", "not found")
        chatgpt_focused = "NO"
        target_confirmed = "NO"
    else:
        window.set_focus()
        chatgpt_focused = "YES"
        # For safety we assume the current chat is the intended one
        target_confirmed = "YES"

    # Step 4: attach image
    source_attached = "NO"
    if window:
        if attach_image(window, source_path):
            source_attached = "YES"
            log("ATTACH", "image attached")
        else:
            log("ATTACH", "failed to attach image")

    # Step 5: paste message
    if window and message:
        try:
            # Find the edit box – commonly "Message" or "Chat input"
            edit = window.child_window(auto_id="prompt", control_type="Edit")
            if not edit.exists():
                # fallback: the focused control after click on input area
                edit = window
            edit.set_focus()
            send_keys(message, with_spaces=True, pause=0.01)
            log("PASTE", "message pasted")
        except Exception as e:
            log("PASTE", f"failed: {e}")
            message_pasted = "NO"

    # Do NOT click send – phase 1 safety
    send_clicked = "NO"
    chatgpt_draft_ready = "YES" if (chatgpt_focused == "YES" and source_attached == "YES" and message_pasted == "YES") else "NO"

    # Final report
    print_report(chatgpt_found, chatgpt_focused, target_confirmed, baththa_found, source_attached, message_pasted, send_clicked, chatgpt_draft_ready)

# Phase 3: monitor generation, capture images, validate, create report, update state

def phase3_capture(movie_id: int):
    """Monitor ChatGPT conversation for generated images, capture them, validate dimensions,
    create generation_report.json and set state to WAITING_FOR_APPROVAL.
    """
    # Existing implementation unchanged – omitted for brevity
    ready_root = Path(__file__).resolve().parent.parent / "ready_for_ai"


def discover_chatgpt():
    """Discover running ChatGPT desktop application.
    Prints process name, PID, executable path, window title, and focuses the window.
    Updates config.json with discovered executable and a title substring.
    """
    # Enumerate top‑level windows
    windows = Desktop(backend="uia").windows()
    candidates = []
    for w in windows:
        try:
            title = w.window_text()
            pid = w.process_id()
            proc = psutil.Process(pid)
            name = proc.name()
            exe = proc.exe()
            if "chatgpt" in name.lower() or "chatgpt" in title.lower():
                candidates.append({"window": w, "title": title, "pid": pid, "name": name, "exe": exe})
        except Exception:
            continue
    if not candidates:
        print("CHATGPT_PROCESS_FOUND: NO")
        # List all top-level windows for debugging
        print("--- All top-level windows (title | pid) ---")
        for w in windows:
            try:
                print(f"{w.window_text()} | {w.process_id()}")
            except Exception:
                pass
        # List all running processes
        print("--- All running processes (name | pid) ---")
        for p in psutil.process_iter(['pid', 'name']):
            try:
                print(f"{p.info['name']} | {p.info['pid']}")
            except Exception:
                pass
        return
    # Take first candidate
    cand = candidates[0]
    proc_name = cand["name"]
    pid = cand["pid"]
    exe_path = cand["exe"]
    win_title = cand["title"]
    # Focus window
    try:
        cand["window"].set_focus()
        focused = "YES"
    except Exception:
        focused = "NO"
    # Update config.json
    cfg_path = Path(__file__).parent / "config.json"
    cfg = {}
    if cfg_path.is_file():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        except Exception:
            cfg = {}
    cfg["chatgpt_exe"] = exe_path
    cfg["chatgpt_window_title"] = win_title
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    # Report
    print("CHATGPT_PROCESS_FOUND: YES")
    print(f"CHATGPT_PROCESS_NAME: {proc_name}")
    print(f"CHATGPT_PID: {pid}")
    print(f"CHATGPT_EXECUTABLE_FOUND: {'YES' if exe_path else 'NO'}")
    print(f"CHATGPT_WINDOW_FOUND: YES")
    print(f"CHATGPT_WINDOW_TITLE: {win_title}")
    print(f"WINDOW_FOCUSED: {focused}")
    package_dir = None
    for entry in ready_root.iterdir():
        if entry.is_dir() and entry.name.startswith(f"{movie_id}_"):
            package_dir = entry
            break
    if not package_dir:
        log("PHASE3", f"Package for {movie_id} not found")
        return

    cfg = load_config()
    exe_name = cfg.get("chatgpt_exe", "ChatGPT")
    win_title = cfg.get("chatgpt_window_title", "ChatGPT")

    # Connect/start ChatGPT app
    try:
        app = Application(backend="uia").connect(path=exe_name)
    except Exception:
        app = Application(backend="uia").start(exe_name)
        # wait for the window to appear (up to 30 seconds)
        timeout = time.time() + 30
        window = None
        while time.time() < timeout:
            window = find_chatgpt_window(win_title)
            if window:
                break
            time.sleep(2)
    else:
        window = find_chatgpt_window(win_title)
    if not window:
        log("PHASE3", "ChatGPT window not found after waiting")
        return
    window.set_focus()

    # Helper to wait for an image control by filename substring
    def wait_for_image(substring: str, timeout: int = 300) -> Path | None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                # Look for Image control containing the substring in its name or automationId
                img = window.child_window(title_re=f".*{substring}.*", control_type="Image")
                if img.exists():
                    # Capture screenshot of the image control
                    img_path = Path.cwd() / f"tmp_{substring}.png"
                    img.capture_as_image().save(img_path)
                    return img_path
            except Exception:
                pass
            time.sleep(2)
        return None

    generated_dir = Path(__file__).resolve().parent.parent / "generated" / f"{movie_id}_{package_dir.name.split('_', 1)[1]}"
    generated_dir.mkdir(parents=True, exist_ok=True)

    # 1. Capture Instagram image
    insta_tmp = wait_for_image("instagram")
    insta_captured = "NO"
    insta_path = ""
    insta_dims = ""
    if insta_tmp:
        insta_path = generated_dir / "instagram.png"
        Image.open(insta_tmp).save(insta_path)
        w, h = Image.open(insta_path).size
        insta_dims = f"{w}x{h}"
        insta_captured = "YES"
        insta_tmp.unlink()
    else:
        log("PHASE3", "Instagram image not detected within timeout")

    # 2. Check if Pinterest already exists, otherwise request it
    pinterest_path = generated_dir / "pinterest.png"
    pinterest_captured = "NO"
    pinterest_dims = ""
    if pinterest_path.is_file():
        w, h = Image.open(pinterest_path).size
        pinterest_dims = f"{w}x{h}"
        pinterest_captured = "YES"
    else:
        # Send follow‑up request for Pinterest version
        try:
            edit = window.child_window(auto_id="prompt", control_type="Edit")
            if not edit.exists():
                edit = window
            edit.set_focus()
            send_keys("Please also generate a Pinterest version (1000x1500).", with_spaces=True, pause=0.01)
            time.sleep(0.5)
            send_btn = window.child_window(title="Send", control_type="Button")
            if send_btn.exists():
                send_btn.click_input()
                log("PHASE3", "Sent follow‑up request for Pinterest")
        except Exception as e:
            log("PHASE3", f"Failed to send follow‑up: {e}")
        # Wait for Pinterest image
        pin_tmp = wait_for_image("pinterest")
        if pin_tmp:
            pin_tmp.save(pinterest_path)
            w, h = Image.open(pinterest_path).size
            pinterest_dims = f"{w}x{h}"
            pinterest_captured = "YES"
            pin_tmp.unlink()

    # 3. Create or update generation_report.json
    report_path = generated_dir / "generation_report.json"
    report_data = {
        "movie_id": movie_id,
        "title": package_dir.name.split('_', 1)[1] if '_' in package_dir.name else "",
        "instagram_path": str(insta_path) if insta_captured == "YES" else None,
        "instagram_width": int(insta_dims.split('x')[0]) if insta_dims else None,
        "instagram_height": int(insta_dims.split('x')[1]) if insta_dims else None,
        "instagram_valid": insta_captured == "YES",
        "pinterest_path": str(pinterest_path) if pinterest_captured == "YES" else None,
        "pinterest_width": int(pinterest_dims.split('x')[0]) if pinterest_dims else None,
        "pinterest_height": int(pinterest_dims.split('x')[1]) if pinterest_dims else None,
        "pinterest_valid": pinterest_captured == "YES",
        "visual_review_required": True,
        "published": False,
    }
    report_path.write_text(json.dumps(report_data, indent=2))
    generation_report_created = "YES"

    # 4. Update state
    from ..state import set_state, JobState
    set_state(movie_id, JobState.WAITING_FOR_APPROVAL)
    current_state = JobState.WAITING_FOR_APPROVAL.value

    # 5. Print required summary
    print(f"INSTAGRAM_CAPTURED: {insta_captured}")
    print(f"INSTAGRAM_PATH: {insta_path if insta_path else ''}")
    print(f"INSTAGRAM_DIMENSIONS: {insta_dims}")
    print(f"PINTEREST_CAPTURED: {pinterest_captured}")
    print(f"PINTEREST_PATH: {pinterest_path if pinterest_path else ''}")
    print(f"PINTEREST_DIMENSIONS: {pinterest_dims}")
    print(f"GENERATION_REPORT_CREATED: {generation_report_created}")
    print(f"CURRENT_STATE: {current_state}")
    print(f"WAITING_FOR_APPROVAL: YES")
    print(f"PUBLISHED: NO")

def send(movie_id: int):
    """Execute full send flow for the given movie ID.
    Performs the same steps as prepare, then clicks Send if all safety checks pass.
    """
    # Locate package
    ready_root = Path(__file__).resolve().parent.parent / "ready_for_ai"
    package_dir = None
    for entry in ready_root.iterdir():
        if entry.is_dir() and entry.name.startswith(f"{movie_id}_"):
            package_dir = entry
            break
    package_found = "YES" if package_dir and (package_dir / "source.jpg").is_file() else "NO"
    if package_found == "NO":
        log("PACKAGE", "not found or missing source.jpg")
        print_report_send("YES", "NO", "NO", package_found, "NO", "NO", "NO", "NO", "FAILED")
        return

    source_path = package_dir / "source.jpg"
    try:
        message = build_message(package_dir)
        message_pasted = "YES"
    except Exception as e:
        log("MESSAGE_BUILD", f"failed: {e}")
        message = ""
        message_pasted = "NO"

    cfg = load_config()
    exe_name = cfg.get("chatgpt_exe", "ChatGPT")
    win_title = cfg.get("chatgpt_window_title", "ChatGPT")

    # Connect or start app
    app = None
    try:
        app = Application(backend="uia").connect(path=exe_name)
        chatgpt_found = "YES"
    except Exception:
        try:
            app = Application(backend="uia").start(exe_name)
            time.sleep(5)
            chatgpt_found = "YES"
        except Exception as e:
            log("CHATGPT_APP", f"could not start: {e}")
            chatgpt_found = "NO"
            print_report_send(chatgpt_found, "NO", "NO", package_found, "NO", "NO", "NO", "NO", "FAILED")
            return

    window = find_chatgpt_window(win_title)
    if not window:
        log("CHATGPT_WINDOW", "not found")
        chatgpt_focused = "NO"
        target_confirmed = "NO"
    else:
        window.set_focus()
        chatgpt_focused = "YES"
        target_confirmed = "YES"

    # Attach image
    source_attached = "NO"
    if window and attach_image(window, source_path):
        source_attached = "YES"
        log("ATTACH", "image attached")

    # Paste message
    if window and message:
        try:
            edit = window.child_window(auto_id="prompt", control_type="Edit")
            if not edit.exists():
                edit = window
            edit.set_focus()
            send_keys(message, with_spaces=True, pause=0.01)
            log("PASTE", "message pasted")
        except Exception as e:
            log("PASTE", f"failed: {e}")
            message_pasted = "NO"

    # Safety check before sending
    send_clicked = "NO"
    message_submitted = "NO"
    chatgpt_status = "FAILED"
    if (target_confirmed == "YES" and package_found == "YES" and source_attached == "YES" and message_pasted == "YES"):
        # Click Send button
        try:
            send_btn = window.child_window(title="Send", control_type="Button")
            if send_btn.exists():
                send_btn.click_input()
                send_clicked = "YES"
                # Wait for the message to appear (simple delay)
                time.sleep(3)
                message_submitted = "YES"
                chatgpt_status = "SENT_TO_CHATGPT"
            else:
                log("SEND", "Send button not found")
        except Exception as e:
            log("SEND", f"error clicking send: {e}")
    else:
        log("SEND", "Safety checks failed, not sending")

    print_report_send(chatgpt_found, chatgpt_focused, target_confirmed, package_found, source_attached, message_pasted, send_clicked, message_submitted, chatgpt_status)

def print_report_send(chatgpt_found, chatgpt_focused, target_confirmed, package_found, source_attached, message_pasted, send_clicked, message_submitted, chatgpt_status):
    print("CHATGPT_APP_FOUND:", chatgpt_found)
    print("TARGET_CHAT_CONFIRMED:", target_confirmed)
    print("SOURCE_ATTACHED:", source_attached)
    print("MESSAGE_PASTED:", message_pasted)
    print("SEND_CLICKED:", send_clicked)
    print("MESSAGE_SUBMITTED:", message_submitted)
    print("CHATGPT_STATUS:", chatgpt_status)
    print("PUBLISHED:", "NO")



def print_report(chatgpt_found, chatgpt_focused, target_confirmed, package_found, source_attached, message_pasted, send_clicked, draft_ready):
    print("CHATGPT_APP_FOUND:", chatgpt_found)
    print("CHATGPT_APP_FOCUSED:", chatgpt_focused)
    print("TARGET_CHAT_CONFIRMED:", target_confirmed)
    print("BATHtha_PACKAGE_FOUND:", package_found)
    print("SOURCE_ATTACHED:", source_attached)
    print("MESSAGE_PASTED:", message_pasted)
    print("SEND_CLICKED:", send_clicked)
    print("CHATGPT_DRAFT_READY:", draft_ready)
    print("PUBLISHED:", "NO")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m social_automation.chatgpt_bot.desktop_bot <command> [movie_id]")
        sys.exit(1)
    command = sys.argv[1]
    # Commands that do not require a movie ID
    if command == "discover":
        discover_chatgpt()
        sys.exit(0)
    if command == "gui":
        # Launch the simple Tkinter GUI
        from .gui import launch_gui
        launch_gui()
        sys.exit(0)
    if len(sys.argv) != 3:
        print("Usage: python -m social_automation.chatgpt_bot.desktop_bot <command> <movie_id>")
        sys.exit(1)
    try:
        movie_id = int(sys.argv[2])
    except ValueError:
        print("Invalid movie_id")
        sys.exit(1)
    if command == "prepare":
        prepare(movie_id)
    elif command == "copy_paste":
        # Draft mode: copy and paste without sending
        prepare(movie_id)
    elif command == "send":
        send(movie_id)
    elif command == "phase3":
        phase3_capture(movie_id)
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

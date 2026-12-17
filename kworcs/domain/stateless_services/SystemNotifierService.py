import subprocess

class SystemNotifierService:
    def __init__(self): pass

    def notify(self, title: str, message: str, urgency="normal"):
        try:
            subprocess.run([
                "notify-send",
                "--urgency", urgency,
                "-i", "/usr/share/icons/Humanity/apps/48/baobab.svg",
                title, message
            ], check=True )
        except FileNotFoundError:
            print(f"[Warning] notify-send not found. Cannot notify: {title} - {message}")
        except subprocess.CalledProcessError as e:
            print(f"[Warning] notify-send failed: {e}")
        except Exception as e:
            print(f"[DEBUG] Kworcs system notification failed: {e}")

    def play_sound(self, path="/usr/share/sounds/freedesktop/stereo/bell.oga"):
        try:
            subprocess.run(["paplay", path], check=True)
        except FileNotFoundError:
            print(f"[Warning] paplay not found. Cannot play sound: {path}")
        except subprocess.CalledProcessError as e:
            print(f"[Warning] paplay failed: {e}")
        except Exception as e:
            print(f"[DEBUG] Kworcs system notification failed: {e}")


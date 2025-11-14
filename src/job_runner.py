import threading
import time
from datetime import datetime
from .utils import load_schedule_df, parse_local
from .api_whatsapp import send_text_message
from ttkbootstrap.toast import ToastNotification


class JobRunner:
    def __init__(self):
        self.running = False
        self.thread = None

    # -----------------------------------------------------------
    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self.run_loop, daemon=True)
        self.thread.start()

        print("🚀 Scheduler started")
        self._notify("Scheduler Started", "The scheduler is now running.")

    # -----------------------------------------------------------
    def stop(self):
        self.running = False
        print("🛑 Scheduler stopped")
        self._notify("Scheduler Stopped", "The scheduler has been stopped.")

    # -----------------------------------------------------------
    def is_running(self):
        return self.running

    # -----------------------------------------------------------
    def _notify(self, title, message):
        """Display popup toast notifications using ttkbootstrap."""
        toast = ToastNotification(
            title=title,
            message=message,
            duration=3000,
            bootstyle="info"
        )
        toast.show_toast()

    # -----------------------------------------------------------
    def run_loop(self):
        while self.running:
            df = load_schedule_df()

            now = datetime.now().strftime("%Y-%m-%d %H:%M")
            print(f"[Scheduler Check] Now: {now}")  # ⭐ print check time

            for _, row in df.iterrows():
                dt_str = row["datetime"]
                enabled = str(row["enabled"]).lower() == "true"

                if not enabled:
                    continue

                print(f"Checking task: {row['name']} — {dt_str}")  # ⭐ print row info

                if dt_str == now:  # EXACT MATCH
                    phone = row["phone"]
                    msg = row["message"]

                    print(f"⏰ Sending message to {phone} ...")  # ⭐ print sending

                    try:
                        success = send_text_message(phone, msg)

                        if success:
                            print(f"✅ Message sent to {phone}")
                            self._notify("Message Sent", f"Sent to {phone}")
                        else:
                            print(f"❌ Failed to send to {phone}")
                            self._notify("Error", f"Failed to send message to {phone}")

                    except Exception as e:
                        print(f"❌ Error sending to {phone}: {e}")
                        self._notify("Error Sending", str(e))

            time.sleep(30)  # check every 30 sec

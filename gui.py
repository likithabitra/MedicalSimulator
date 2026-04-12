"""
Medical Simulator
FINAL VERSION (Colored Endings + All Fixes)
"""

import tkinter as tk
import random
from engine.loader import load_case
from engine.parser import parse_case


class Patient:
    def __init__(self):
        self.health = 50
        self.alive = True

    def update(self, value):
        self.health += value
        if self.health <= 0:
            self.alive = False


class MedicalSimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Medical Simulator")
        self.root.geometry("760x560")
        self.root.configure(bg="#e8eef2")

        self.case_files = ["case1.txt", "case2.txt", "case3.txt"]
        self.last_case = None

        self.case_dict = {}
        self.current_scene = "START"
        self.step = 1
        self.patient = Patient()

        self.time_left = 10
        self.timer_running = False

        self.card = tk.Frame(root, bg="white")
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=650, height=500)

        # START SCREEN
        tk.Label(self.card, text="Medical Simulator",
                 font=("Segoe UI", 20, "bold"),
                 bg="white").pack(pady=40)

        tk.Button(self.card,
                  text="Start Simulation",
                  font=("Segoe UI", 12, "bold"),
                  bg="#28a745",
                  fg="white",
                  relief="flat",
                  padx=20,
                  pady=10,
                  command=self.start_new_case).pack()

        # TIMER
        self.timer_label = tk.Label(root, text="",
                                    font=("Segoe UI", 11, "bold"),
                                    bg="#e8eef2",
                                    fg="red")
        self.timer_label.place(relx=0.95, rely=0.05, anchor="ne")

    def is_ending(self, scene):
        return scene.startswith("SUCCESS") or scene.startswith("FAIL")

    def type_text(self, content, index=0, callback=None):
        if index <= len(content):
            self.text.config(state="normal")
            self.text.delete("1.0", tk.END)
            self.text.insert(tk.END, content[:index])
            self.text.config(state="disabled")
            self.root.after(12, lambda: self.type_text(content, index + 1, callback))
        else:
            if callback:
                callback()

    def setup_ui(self):
        for w in self.card.winfo_children():
            w.destroy()

        tk.Label(self.card, text="Medical Simulator",
                 font=("Segoe UI", 18, "bold"),
                 bg="white").pack(pady=10)

        self.text = tk.Text(self.card, wrap="word", height=12,
                            font=("Segoe UI", 11),
                            bg="#f9fbfc", bd=0)
        self.text.pack(pady=10)
        self.text.config(state="disabled")

        self.prompt_label = tk.Label(self.card, text="",
                                     font=("Segoe UI", 12, "bold"),
                                     bg="white", fg="#ff9800")
        self.prompt_label.pack(pady=5)

        self.button_frame = tk.Frame(self.card, bg="white")
        self.button_frame.pack(pady=10)

    def start_new_case(self):
        self.patient = Patient()
        self.setup_ui()

        available = [c for c in self.case_files if c != self.last_case]
        selected = random.choice(available)
        self.last_case = selected

        data = load_case(selected)
        if data:
            self.case_dict = parse_case(data)
            self.current_scene = "START"
            self.step = 1
            self.show_scene()

    def clear_buttons(self):
        for w in self.button_frame.winfo_children():
            w.destroy()

    # TIMER
    def start_timer(self):
        self.time_left = 10
        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        if self.time_left > 0 and self.timer_running:
            self.timer_label.config(text=f"Time: {self.time_left}")
            self.time_left -= 1
            self.root.after(1000, self.update_timer)
        elif self.timer_running:
            self.timer_expired()

    def stop_timer(self):
        self.timer_running = False

    def timer_expired(self):
        self.stop_timer()

        for w in self.button_frame.winfo_children():
            w.config(state="disabled")

        self.text.config(state="normal")
        self.text.insert(tk.END, "\n\n⏱️ You hesitated too long...")
        self.text.insert(tk.END, "\nThe patient's condition worsened.\n")
        self.text.config(state="disabled")

        self.patient.update(-15)

        self.root.after(1200, self.force_fail)

    def force_fail(self):
        self.current_scene = "FAIL_DELAY"
        self.show_scene()

    def show_scene(self):
        self.clear_buttons()
        self.prompt_label.config(text="")

        if self.is_ending(self.current_scene):
            self.show_final()
            return

        lines = self.case_dict.get(self.current_scene, [])

        desc = []
        choices = []

        for line in lines:
            if ":" in line and "->" in line:
                choices.append(line)
            else:
                desc.append(line)

        base = f"Step {self.step}\n\n" + "\n".join(desc)

        def after_typing():
            if choices:
                prompt = "What will you do?" if self.step == 1 else "What will you do next?"
                self.prompt_label.config(text=prompt)

                random.shuffle(choices)

                for c in choices:
                    text = c.split("->")[0].split(":", 1)[1].strip()
                    nxt = c.split("->")[1].strip()
                    self.create_button(text, nxt)

                self.start_timer()
            else:
                self.show_final()

        self.type_text(base, callback=after_typing)

    def create_button(self, text, next_scene):
        btn = tk.Button(self.button_frame,
                        text=text,
                        font=("Segoe UI", 11),
                        bg="#1f6feb",
                        fg="white",
                        relief="flat",
                        height=2,
                        width=40,
                        command=lambda: self.choose(next_scene))
        btn.pack(pady=6)

    def choose(self, next_scene):
        self.stop_timer()

        for w in self.button_frame.winfo_children():
            w.config(state="disabled")

        self.current_scene = next_scene
        self.step += 1

        self.root.after(500, self.show_scene)

    # 🎯 COLORED FINAL SCREEN
    def show_final(self):
        self.clear_buttons()
        self.prompt_label.config(text="")

        lines = self.case_dict.get(self.current_scene, [])
        final_text = "\n".join(lines)

        # determine color
        color = "black"
        if self.current_scene.startswith("SUCCESS"):
            color = "#28a745"  # green
        elif self.current_scene.startswith("FAIL_CRITICAL"):
            color = "#dc3545"  # red
        elif self.current_scene.startswith("FAIL"):
            color = "#ff9800"  # orange

        self.text.config(state="normal")
        self.text.delete("1.0", tk.END)

        self.text.tag_config("colored", foreground=color)
        self.text.insert(tk.END, final_text, "colored")

        self.text.config(state="disabled")

        tk.Button(self.button_frame,
                  text="Next Case",
                  font=("Segoe UI", 12, "bold"),
                  bg="#28a745",
                  fg="white",
                  relief="flat",
                  pady=10,
                  command=self.start_new_case).pack(pady=10, fill="x")


if __name__ == "__main__":
    root = tk.Tk()
    app = MedicalSimulatorGUI(root)
    root.mainloop()
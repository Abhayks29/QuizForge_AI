from groq import Groq
import os
from dotenv import load_dotenv
import json
import tkinter as tk
from tkinter import messagebox

# ── API Setup ──────────────────────────────────────────────
load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=API_KEY)


def generate_quiz(topic, num_questions):
    prompt = f"""
    Generate {num_questions} multiple choice quiz questions about "{topic}".

    Return ONLY a JSON array with this exact format, no extra text:
    [
        {{
            "question": "Question text here?",
            "options": ["A) option1", "B) option2", "C) option3", "D) option4"],
            "answer": "A) option1",
            "explanation": "Brief explanation why this is correct."
        }}
    ]
    """
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )
    text = response.choices[0].message.content.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text)


# ── Colours & Fonts ────────────────────────────────────────
BG         = "#1a1a2e"
CARD       = "#16213e"
ACCENT     = "#e94560"
TEXT       = "#ffffff"
SUBTEXT    = "#a0a0b0"
GREEN      = "#2ecc71"
RED        = "#e74c3c"
GOLD       = "#f1c40f"
FONT_TITLE = ("Helvetica", 26, "bold")
FONT_SUB   = ("Helvetica", 12)
FONT_BTN   = ("Helvetica", 13, "bold")
FONT_LABEL = ("Helvetica", 11)
FONT_Q     = ("Helvetica", 12, "bold")
FONT_OPT   = ("Helvetica", 11)
FONT_GRADE = ("Helvetica", 72, "bold")
FONT_SCORE = ("Helvetica", 22, "bold")


def get_grade(percent):
    """Return grade letter and motivational message based on percentage."""
    if percent >= 90:
        return "A", "Excellent! You nailed it!", GREEN
    elif percent >= 80:
        return "B", "Great job! Almost perfect!", GREEN
    elif percent >= 70:
        return "C", "Good work! Keep it up!", GOLD
    elif percent >= 60:
        return "D", "Not bad! A bit more practice!", GOLD
    else:
        return "F", "Don't give up! Try again!", RED


# ── Main App ───────────────────────────────────────────────
class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QuizForge AI")
        self.geometry("700x550")
        self.resizable(False, False)
        self.configure(bg=BG)

        self.questions    = []
        self.topic        = ""
        self.num_q        = 5
        self.user_answers = []
        self.score        = 0

        self.show_home()

    # ── HOME SCREEN ────────────────────────────────────────
    def show_home(self):
        self.clear_screen()

        tk.Label(self, text="QuizForge AI",
                 font=FONT_TITLE, bg=BG, fg=ACCENT).pack(pady=(50, 5))
        tk.Label(self, text="Generate an instant quiz on any topic",
                 font=FONT_SUB, bg=BG, fg=SUBTEXT).pack(pady=(0, 30))

        card = tk.Frame(self, bg=CARD, padx=40, pady=30)
        card.pack(padx=60, fill="x")

        tk.Label(card, text="Enter a Topic",
                 font=FONT_LABEL, bg=CARD, fg=TEXT).pack(anchor="w")

        self.topic_entry = tk.Entry(card, font=FONT_SUB,
                                    bg="#0f3460", fg=SUBTEXT,
                                    insertbackground=TEXT,
                                    relief="flat", bd=8)
        self.topic_entry.pack(fill="x", pady=(5, 20))
        self.topic_entry.insert(0, "e.g. Python programming")
        self.topic_entry.bind("<FocusIn>",  self._clear_placeholder)
        self.topic_entry.bind("<FocusOut>", self._restore_placeholder)

        self.slider_label = tk.Label(card, text="Number of Questions: 5",
                                     font=FONT_LABEL, bg=CARD, fg=TEXT)
        self.slider_label.pack(anchor="w")

        self.slider = tk.Scale(card, from_=3, to=15, orient="horizontal",
                               bg=CARD, fg=TEXT, troughcolor="#0f3460",
                               highlightthickness=0, activebackground=ACCENT,
                               command=self._update_slider_label)
        self.slider.set(5)
        self.slider.pack(fill="x", pady=(5, 20))

        tk.Button(card, text="Generate Quiz",
                  font=FONT_BTN, bg=ACCENT, fg=TEXT,
                  activebackground="#c73652", relief="flat", bd=0, pady=10,
                  command=self.start_quiz).pack(fill="x")

    def _clear_placeholder(self, event):
        if self.topic_entry.get() == "e.g. Python programming":
            self.topic_entry.delete(0, tk.END)
            self.topic_entry.config(fg=TEXT)

    def _restore_placeholder(self, event):
        if self.topic_entry.get().strip() == "":
            self.topic_entry.insert(0, "e.g. Python programming")
            self.topic_entry.config(fg=SUBTEXT)

    def _update_slider_label(self, val):
        self.slider_label.config(text=f"Number of Questions: {val}")

    def start_quiz(self):
        topic = self.topic_entry.get().strip()
        if topic == "" or topic == "e.g. Python programming":
            messagebox.showwarning("Missing Topic", "Please enter a topic first!")
            return
        self.topic = topic
        self.num_q = self.slider.get()
        self.show_loading()
        self.after(100, self.fetch_and_show_quiz)

    # ── LOADING SCREEN ─────────────────────────────────────
    def show_loading(self):
        self.clear_screen()
        tk.Label(self, text="Generating your quiz…",
                 font=FONT_TITLE, bg=BG, fg=ACCENT).pack(expand=True)
        tk.Label(self, text="Please wait a moment",
                 font=FONT_SUB, bg=BG, fg=SUBTEXT).pack()
        self.update()

    def fetch_and_show_quiz(self):
        try:
            self.questions = generate_quiz(self.topic, self.num_q)
            self.show_quiz()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate quiz:\n{e}")
            self.show_home()

    # ── QUIZ SCREEN ────────────────────────────────────────
    def show_quiz(self):
        self.clear_screen()

        tk.Label(self, text=f"Topic: {self.topic}",
                 font=FONT_SUB, bg=BG, fg=SUBTEXT).pack(pady=(10, 0))
        tk.Label(self, text="Choose the correct answer for each question",
                 font=("Helvetica", 10), bg=BG, fg=SUBTEXT).pack()

        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True, padx=20, pady=10)

        canvas = tk.Canvas(container, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical",
                                 command=canvas.yview)
        self.scroll_frame = tk.Frame(canvas, bg=BG)

        self.scroll_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.answer_vars = []

        for i, q in enumerate(self.questions):
            card = tk.Frame(self.scroll_frame, bg=CARD, padx=15, pady=12)
            card.pack(fill="x", pady=6)

            tk.Label(card, text=f"Q{i+1}. {q['question']}",
                     font=FONT_Q, bg=CARD, fg=TEXT,
                     wraplength=580, justify="left").pack(anchor="w")

            var = tk.StringVar(value="")
            self.answer_vars.append(var)

            for opt in q["options"]:
                tk.Radiobutton(card, text=opt, variable=var, value=opt,
                               font=FONT_OPT, bg=CARD, fg=TEXT,
                               selectcolor="#0f3460",
                               activebackground=CARD,
                               activeforeground=ACCENT).pack(anchor="w", pady=2)

        tk.Button(self, text="Submit Answers",
                  font=FONT_BTN, bg=ACCENT, fg=TEXT,
                  activebackground="#c73652", relief="flat", bd=0, pady=10,
                  command=self.submit_quiz).pack(fill="x", padx=20, pady=10)

    # ── SUBMIT ─────────────────────────────────────────────
    def submit_quiz(self):
        self.user_answers = [var.get() for var in self.answer_vars]

        if "" in self.user_answers:
            unanswered = self.user_answers.index("") + 1
            messagebox.showwarning("Incomplete",
                f"Please answer question {unanswered} before submitting.")
            return

        self.score = sum(
            1 for i, q in enumerate(self.questions)
            if self.user_answers[i] == q["answer"]
        )
        self.show_results()

    # ── RESULTS SCREEN ─────────────────────────────────────
    def show_results(self):
        self.clear_screen()

        total   = len(self.questions)
        percent = int((self.score / total) * 100)
        grade, message, grade_color = get_grade(percent)

        # Big grade letter
        tk.Label(self, text=grade,
                 font=FONT_GRADE, bg=BG, fg=grade_color).pack(pady=(40, 0))

        # Score
        tk.Label(self, text=f"{self.score} / {total} correct  ({percent}%)",
                 font=FONT_SCORE, bg=BG, fg=TEXT).pack(pady=(5, 5))

        # Motivational message
        tk.Label(self, text=message,
                 font=FONT_SUB, bg=BG, fg=grade_color).pack(pady=(0, 5))

        # Topic
        tk.Label(self, text=f"Topic: {self.topic}",
                 font=("Helvetica", 10), bg=BG, fg=SUBTEXT).pack(pady=(0, 30))

        # ── Buttons ──
        btn_frame = tk.Frame(self, bg=BG)
        btn_frame.pack(padx=60, fill="x")

        # Review answers button
        tk.Button(btn_frame, text="Review Answers",
                  font=FONT_BTN, bg=CARD, fg=TEXT,
                  activebackground="#0f3460", relief="flat", bd=0, pady=10,
                  command=self.show_feedback).pack(fill="x", pady=(0, 10))

        # Retry same topic button
        tk.Button(btn_frame, text="Retry Same Topic",
                  font=FONT_BTN, bg=ACCENT, fg=TEXT,
                  activebackground="#c73652", relief="flat", bd=0, pady=10,
                  command=self.retry_quiz).pack(fill="x", pady=(0, 10))

        # New topic button
        tk.Button(btn_frame, text="New Topic",
                  font=FONT_BTN, bg=CARD, fg=TEXT,
                  activebackground="#0f3460", relief="flat", bd=0, pady=10,
                  command=self.show_home).pack(fill="x")

    def retry_quiz(self):
        """Regenerate a fresh quiz on the same topic."""
        self.show_loading()
        self.after(100, self.fetch_and_show_quiz)

    # ── FEEDBACK SCREEN ────────────────────────────────────
    def show_feedback(self):
        self.clear_screen()

        tk.Label(self, text=f"Score: {self.score} / {len(self.questions)}",
                 font=FONT_TITLE, bg=BG, fg=ACCENT).pack(pady=(15, 2))
        tk.Label(self, text="Review your answers below",
                 font=FONT_SUB, bg=BG, fg=SUBTEXT).pack(pady=(0, 8))

        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True, padx=20)

        canvas = tk.Canvas(container, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical",
                                 command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=BG)

        scroll_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for i, q in enumerate(self.questions):
            user_ans    = self.user_answers[i]
            correct_ans = q["answer"]
            is_correct  = (user_ans == correct_ans)

            card = tk.Frame(scroll_frame, bg=CARD, padx=15, pady=12)
            card.pack(fill="x", pady=6)

            mark       = "✔" if is_correct else "✘"
            mark_color = GREEN if is_correct else RED
            tk.Label(card, text=f"{mark}  Q{i+1}. {q['question']}",
                     font=FONT_Q, bg=CARD, fg=mark_color,
                     wraplength=560, justify="left").pack(anchor="w")

            for opt in q["options"]:
                if opt == correct_ans:
                    fg_color = GREEN
                    prefix   = "✔ "
                elif opt == user_ans and not is_correct:
                    fg_color = RED
                    prefix   = "✘ "
                else:
                    fg_color = SUBTEXT
                    prefix   = "   "

                tk.Label(card, text=f"{prefix}{opt}",
                         font=FONT_OPT, bg=CARD, fg=fg_color).pack(anchor="w", pady=1)

            tk.Label(card, text=f"💡 {q['explanation']}",
                     font=("Helvetica", 10, "italic"),
                     bg=CARD, fg=GOLD,
                     wraplength=560, justify="left").pack(anchor="w", pady=(8, 0))

        tk.Button(self, text="← Back to Results",
                  font=FONT_BTN, bg=CARD, fg=TEXT,
                  activebackground="#0f3460", relief="flat", bd=0, pady=8,
                  command=self.show_results).pack(fill="x", padx=20, pady=10)

    # ── Utility ────────────────────────────────────────────
    def clear_screen(self):
        for widget in self.winfo_children():
            widget.destroy()


# ── Run ────────────────────────────────────────────────────
if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()

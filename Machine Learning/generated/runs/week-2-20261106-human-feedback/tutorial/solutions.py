"""Independent, non-official study implementations; no external services."""
from datetime import datetime
from difflib import get_close_matches
import random
import re


def normalise(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def greeting(hour):
    if not 0 <= hour < 24:
        raise ValueError("hour must be in 0..23")
    if hour < 12:
        return "Good morning!"
    if hour < 18:
        return "Good afternoon!"
    return "Good evening!"


class StudyBot:
    intro = "I am a music-practice chatbot. Type menu or exit."
    joke = "Why did the chicken join a band? It had drumsticks!"
    menu = "1. Hear a joke\n2. Check time\n3. Exit"

    def __init__(self, choose=random.choice):
        self.name = None
        self.awaiting_menu = False
        self.choose = choose

    def reply(self, text, now=None):
        now = datetime.now() if now is None else now
        message = normalise(text)
        if message in {"exit", "quit"}:
            return "Goodbye!", True
        if self.awaiting_menu:
            self.awaiting_menu = False
            if message == "1":
                return self.joke, False
            if message == "2":
                return now.strftime("The time is %H:%M."), False
            if message == "3":
                return "Goodbye!", True
            return "Please type menu, then choose 1, 2 or 3.", False
        match = re.match(r"^my name is\s+(.+)$", text.strip(), re.I)
        if match:
            self.name = match.group(1).strip().rstrip(".!?")
            if not self.name:
                return "Please give a non-empty name.", False
            return f"Nice to meet you, {self.name}!", False
        if message == "my name is":
            return "Please give a non-empty name.", False
        if message == "what is my name":
            answer = (f"Your name is {self.name}." if self.name
                      else "I do not know your name yet.")
            return answer, False
        if message == "what is your name":
            return "I am Coda, a music-practice chatbot.", False
        if message == "how are you":
            return "Ready to practise!", False
        greetings = ("hi", "hello", "hey")
        close = get_close_matches(message, greetings, n=1, cutoff=0.8)
        if message in greetings or close:
            variation = self.choose(("Hi!", "Hey!", "Hello there!"))
            return greeting(now.hour) + " " + variation, False
        words = set(message.split())
        if "joke" in words:
            return self.joke, False
        if "time" in words:
            return now.strftime("The time is %H:%M."), False
        if "weather" in words or "news" in words:
            return "I have no live weather or news feed.", False
        if message == "menu":
            self.awaiting_menu = True
            return self.menu, False
        return "I do not understand.", False


def run_chatbot():
    bot = StudyBot()
    print(bot.intro)
    while True:
        answer, stop = bot.reply(input("You: "))
        print("Bot:", answer)
        if stop:
            break


def classification_losses(truth, predicted, false_spam=1,
                          missed_spam=1):
    """0 = legitimate, 1 = spam; return error rate and mean cost."""
    if not truth or len(truth) != len(predicted):
        raise ValueError("non-empty, equally sized sequences required")
    if min(false_spam, missed_spam) < 0:
        raise ValueError("costs must be non-negative")
    if any(x not in (0, 1) for x in (*truth, *predicted)):
        raise ValueError("labels must be binary")
    errors = sum(y != p for y, p in zip(truth, predicted))
    costs = sum(false_spam if y == 0 and p == 1 else
                missed_spam if y == 1 and p == 0 else 0
                for y, p in zip(truth, predicted))
    return errors / len(truth), costs / len(truth)


if __name__ == "__main__":
    run_chatbot()

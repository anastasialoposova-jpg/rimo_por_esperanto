# -*- coding: utf-8 -*-
import re
import os
import tkinter as tk
from tkinter import ttk

# Безопасные числовые коды для букв эсперанто
X_MAP = {
    'cx': '\u0109', 'gx': '\u011d', 'hx': '\u0125', 'jx': '\u0135', 'sx': '\u015d', 'ux': '\u016d',
    'CX': '\u0108', 'GX': '\u011c', 'HX': '\u0124', 'JX': '\u0134', 'SX': '\u015c', 'UX': '\u016c'
}

STATIC_WORDS = [
    "hodia\u016d", "morga\u016d", "hiera\u016d", "anta\u016d", "kontra\u016d", 
    "almena\u016d", "amba\u016d", "balda\u016d", "\u0109irka\u016d", "kvaza\u016d", 
    "la\u016d", "malgra\u016d", "preska\u016d", "adia\u016d", "anta\u016dehodia\u016d", 
    "postmorga\u016d", "fra\u016dlo", "a\u016dto", "la\u016dua", "da\u016dri", "a\u016dtuno",
    "\u0109evalo", "regalo", "signalo", "amiko", "bela", "domo", "pomo", "homo", 
    "libro", "trio", "bombo", "rapida", "kantado"
]

def convert_x(text):
    for x, e in X_MAP.items():
        text = text.replace(x, e)
    return text

def load_external_words():
    """Считывает слова из внешнего текстового файла vortoj.txt, если он существует."""
    ext_words = []
    file_name = "vortoj.txt"
    word_pattern = re.compile(r'^[a-fĝhĥijĵklmnoprsŝtuŭvzĉ\-]+$', re.IGNORECASE)
    
    if os.path.exists(file_name):
        try:
            with open(file_name, "r", encoding="utf-8") as f:
                for line in f:
                    # ИСПРАВЛЕНО: возвращен индекс [0] перед .strip(), чтобы избежать ошибки в Linux/Windows
                    word = line.strip().split(':')[0].strip().lower()
                    word = convert_x(word)
                    if word and word_pattern.match(word):
                        if len(word) > 2 and not word.startswith('-') and not word.endswith('-'):
                            ext_words.append(word)
        except Exception:
            pass
    return ext_words

def get_vowels(word):
    clean_word = word.replace('\u016d', '')
    return re.findall(r'[aeiou]', clean_word)

def get_rhyme_structures(word):
    if word.endswith('\u016d') or word.endswith('u'):
        if len(word) >= 2 and word[-2] in ['a', 'e']:
            tail = word[-2:]
            return tail, tail
            
    vowels = get_vowels(word)
    if len(vowels) < 2:
        return word, "".join(vowels)
        
    count = 0
    for i in range(len(word) - 1, -1, -1):
        if word[i] in 'aeiou':
            if i == len(word) - 2 and word[-1] == '\u016d':
                continue
            count += 1
            if count == 2:
                exact_tail = word[i:]
                vowels_tail = "".join(get_vowels(exact_tail))
                return exact_tail, vowels_tail
    return word, "".join(vowels)

class RhymeApp:
    def __init__(self, root):
        self.root = root
        root.title("Esperanto Rimo + Mega Base")
        root.geometry("600x500")
        root.minsize(500, 400)
        
        external_list = load_external_words()
        combined = STATIC_WORDS + external_list
        self.all_words = sorted(list(set(combined)))
        
        # Верхняя панель (ввод)
        frame = ttk.Frame(root, padding=10)
        frame.pack(fill=tk.X, expand=False)  # Запрещаем растягиваться по вертикали
        
        ttk.Label(frame, text="Vorto (cx, gx, ux...):").pack(anchor=tk.W)
        self.entry = ttk.Entry(frame, font=("Arial", 12))
        self.entry.pack(fill=tk.X, pady=5)
        self.entry.bind("<KeyRelease>", self.on_key)
        self.entry.bind("<Return>", lambda e: self.search())
        
        ttk.Button(frame, text="Ser\u0109i", command=self.search).pack(side=tk.RIGHT)
        
        # Нижня панель (вывод результатов)
        rf = ttk.Frame(root, padding=10)
        rf.pack(fill=tk.BOTH, expand=True)  # ИСПРАВЛЕНО: явно разрешено расширение контейнера
        
        self.text = tk.Text(rf, wrap=tk.WORD, bg="#fcfcfc", font=("Arial", 11))
        self.text.pack(fill=tk.BOTH, expand=True)
        
        self.text.insert(tk.END, f"=== Tuta rimaro enhavas {len(self.all_words)} vortojn ===\n")
        if external_list:
            self.text.insert(tk.END, f"(Успешно загружен внешний файл словаря: {len(external_list)} слов!)\n\n")
        else:
            self.text.insert(tk.END, f"(Внешний файл vortoj.txt не обнаружен, используется встроенная база)\n\n")

    def on_key(self, event):
        txt = self.entry.get()
        conv = convert_x(txt)
        if txt != conv:
            pos = self.entry.index(tk.INSERT)
            self.entry.delete(0, tk.END)
            self.entry.insert(0, conv)
            self.entry.icursor(pos)

    def search(self):
        q = self.entry.get().strip().lower()
        if not q: return
        exact_tail, vowels_tail = get_rhyme_structures(q)
        exact_res = []
        assonance_res = []
        
        for w in self.all_words:
            if w == q:
                continue
            w_exact, w_vowels = get_rhyme_structures(w)
            
            if w.endswith(exact_tail):
                exact_res.append(w)
            elif w_vowels == vowels_tail:
                assonance_res.append(w)
                
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, f"=== REZULTOJ POR '{q}' ===\n\n")
        
        self.text.insert(tk.END, f" PRECIZAJ RIMOJ (Точные рифмы):\n")
        if exact_res:
            self.text.insert(tk.END, ", ".join(exact_res) + "\n\n")
        else:
            self.text.insert(tk.END, "(netrovita / не найдено)\n\n")
            
        self.text.insert(tk.END, f" ASONANCOJ (Неточные рифмы / Ассонансы):\n")
        if assonance_res:
            self.text.insert(tk.END, ", ".join(assonance_res) + "\n")
        else:
            self.text.insert(tk.END, "(netrovita / не найдено)\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = RhymeApp(root)
    root.mainloop()

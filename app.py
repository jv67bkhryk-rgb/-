import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import math
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

APP_NAME = "EnderPenWriter"
PAGE_SIZES = {"A4": (210.0, 297.0), "A5": (148.0, 210.0)}
FONT_CHOICES = {
    "Печатный": "DejaVu Sans",
    "Наклонный": "DejaVu Sans",
    "Жирный": "DejaVu Sans"
}

class App:
    def __init__(self, root):
        self.root = root
        root.title("EnderPenWriter")
        root.geometry("1080x720")
        root.minsize(900, 620)
        root.configure(bg="#10141d")
        self.text = tk.StringVar(value="Моё домашнее задание")
        self.page = tk.StringVar(value="A4")
        self.width = tk.StringVar(value="210")
        self.height = tk.StringVar(value="297")
        self.letter = tk.DoubleVar(value=6.0)
        self.line_gap = tk.DoubleVar(value=1.5)
        self.margin = tk.DoubleVar(value=10.0)
        self.feed = tk.DoubleVar(value=3000)
        self.pen_up = tk.DoubleVar(value=5.0)
        self.pen_down = tk.DoubleVar(value=0.0)
        self.font = tk.StringVar(value="Печатный")
        self.paths = []
        self._style()
        self._build()
        self.generate()

    def _style(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TFrame", background="#10141d")
        s.configure("Panel.TFrame", background="#171e2b")
        s.configure("TLabel", background="#10141d", foreground="#e8edf5", font=("Segoe UI", 10))
        s.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground="#ffffff")
        s.configure("Sub.TLabel", foreground="#9ba9bc")
        s.configure("TButton", font=("Segoe UI", 10, "bold"), padding=9)
        s.map("TButton", background=[("active", "#4778e8")])
        s.configure("TCombobox", padding=6)
        s.configure("Horizontal.TScale", background="#171e2b")

    def _build(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        head = ttk.Frame(outer)
        head.pack(fill="x", pady=(0, 14))
        ttk.Label(head, text="EnderPenWriter", style="Title.TLabel").pack(side="left")
        ttk.Label(head, text="Текст → G-code для Ender-3 V3 KE", style="Sub.TLabel").pack(side="left", padx=18, pady=(8,0))
        body = ttk.Frame(outer)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, style="Panel.TFrame", padding=14)
        left.pack(side="left", fill="y", padx=(0,14))
        right = ttk.Frame(body, style="Panel.TFrame", padding=14)
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(left, text="ТЕКСТ").pack(anchor="w")
        self.editor = tk.Text(left, width=34, height=12, bg="#0e1420", fg="#f1f5fb", insertbackground="white",
                              relief="flat", wrap="word", font=("Segoe UI", 11), padx=10, pady=10)
        self.editor.pack(fill="x", pady=(7,14))
        self.editor.insert("1.0", self.text.get())
        ttk.Label(left, text="ЛИСТ").pack(anchor="w")
        row = ttk.Frame(left, style="Panel.TFrame"); row.pack(fill="x", pady=5)
        ttk.Combobox(row, textvariable=self.page, values=["A4","A5","Пользовательский"], state="readonly", width=18).pack(side="left")
        self.page.trace_add("write", lambda *_: self._page_changed())
        dims = ttk.Frame(left, style="Panel.TFrame"); dims.pack(fill="x", pady=4)
        ttk.Label(dims, text="Ширина, мм").grid(row=0,column=0,sticky="w")
        ttk.Entry(dims, textvariable=self.width, width=8).grid(row=0,column=1,padx=5)
        ttk.Label(dims, text="Высота, мм").grid(row=1,column=0,sticky="w")
        ttk.Entry(dims, textvariable=self.height, width=8).grid(row=1,column=1,padx=5)
        ttk.Label(left, text="СТИЛЬ").pack(anchor="w", pady=(12,3))
        ttk.Combobox(left, textvariable=self.font, values=list(FONT_CHOICES), state="readonly").pack(fill="x")
        self._scale(left, "Высота букв, мм", self.letter, 2, 12)
        self._scale(left, "Интервал строк, мм", self.line_gap, 0.5, 5)
        self._scale(left, "Поле, мм", self.margin, 2, 25)
        ttk.Label(left, text="ПЕРО / Z",).pack(anchor="w", pady=(12,4))
        zrow=ttk.Frame(left, style="Panel.TFrame"); zrow.pack(fill="x")
        ttk.Label(zrow,text="Поднято").grid(row=0,column=0,sticky="w")
        ttk.Entry(zrow,textvariable=self.pen_up,width=7).grid(row=0,column=1,padx=5)
        ttk.Label(zrow,text="Опущено").grid(row=1,column=0,sticky="w")
        ttk.Entry(zrow,textvariable=self.pen_down,width=7).grid(row=1,column=1,padx=5)
        ttk.Label(left,text="Z подбирается под ваш держатель пера.").pack(anchor="w",pady=(4,4))
        ttk.Label(left,text="Важно: шрифт строится по контурам букв, не одной линией.").pack(anchor="w",pady=(0,10))
        ttk.Button(left,text="Обновить предпросмотр",command=self.generate).pack(fill="x",pady=3)
        ttk.Button(left,text="Экспортировать G-code",command=self.export).pack(fill="x",pady=3)
        ttk.Label(right,text="ПРЕДПРОСМОТР ЛИСТА").pack(anchor="w")
        self.canvas=tk.Canvas(right,bg="#0e1420",highlightthickness=0)
        self.canvas.pack(fill="both",expand=True,pady=(8,8))
        self.status=ttk.Label(right,text="Готово",style="Sub.TLabel")
        self.status.pack(anchor="w")
        self.canvas.bind("<Configure>",lambda e:self.draw_preview())

    def _scale(self, parent, label, var, lo, hi):
        ttk.Label(parent,text=label).pack(anchor="w",pady=(10,0))
        ttk.Scale(parent,variable=var,from_=lo,to=hi,orient="horizontal",command=lambda *_:self.generate()).pack(fill="x")

    def _page_changed(self):
        if self.page.get() in PAGE_SIZES:
            w,h=PAGE_SIZES[self.page.get()]
            self.width.set(str(w)); self.height.set(str(h))
        self.generate()

    def generate(self):
        try:
            w=float(self.width.get()); h=float(self.height.get())
            size=float(self.letter.get()); margin=float(self.margin.get())
            if min(w,h,size)<=0 or margin*2>=min(w,h): raise ValueError()
            text=self.editor.get("1.0","end-1c")
            prop=FontProperties(family="DejaVu Sans", style="italic" if self.font.get()=="Наклонный" else "normal",
                                weight="bold" if self.font.get()=="Жирный" else "normal")
            self.paths=[]
            y=h-margin-size
            line_height=size*(1+self.line_gap.get()/size)
            for line in text.splitlines() or [""]:
                x=margin
                for ch in line:
                    if ch==" ":
                        x += size*0.38
                        continue
                    tp=TextPath((0,0),ch,size=size,prop=prop)
                    bb=tp.get_extents()
                    if x+bb.width > w-margin:
                        y -= line_height
                        x=margin
                    if y < margin:
                        break
                    vertices=tp.vertices
                    codes=tp.codes
                    sub=[]; current=[]
                    for i,(vx,vy) in enumerate(vertices):
                        code=codes[i] if codes is not None else 2
                        px=x+vx; py=y+vy
                        if code==1:
                            if len(current)>1: sub.append(current)
                            current=[(px,py)]
                        elif code in (2,):
                            current.append((px,py))
                        elif code==79:
                            if current: current.append(current[0])
                            if len(current)>1: sub.append(current)
                            current=[]
                    if len(current)>1: sub.append(current)
                    self.paths.extend(sub)
                    x += max(bb.width,size*0.25)+size*0.12
                y -= line_height
                if y < margin: break
            self.draw_preview()
            self.status.config(text=f"Контуров: {len(self.paths)} · Размер листа: {w:g} × {h:g} мм")
        except Exception:
            self.status.config(text="Проверь размеры листа и параметры.")

    def draw_preview(self):
        if not hasattr(self,"canvas"): return
        c=self.canvas; c.delete("all")
        cw=max(c.winfo_width(),100); ch=max(c.winfo_height(),100)
        try: w=float(self.width.get()); h=float(self.height.get())
        except: return
        scale=min((cw-50)/w,(ch-50)/h)
        pw=w*scale; ph=h*scale; ox=(cw-pw)/2; oy=(ch-ph)/2
        c.create_rectangle(ox,oy,ox+pw,oy+ph,fill="#f7f5ed",outline="#8b96a8")
        for path in self.paths:
            pts=[(ox+x*scale,oy+(h-y)*scale) for x,y in path]
            if len(pts)>1:
                flat=[v for p in pts for v in p]
                c.create_line(*flat,fill="#18202b",width=1.2,joinstyle="round")

    def export(self):
        self.generate()
        try:
            w=float(self.width.get()); h=float(self.height.get())
            if w > 220 or h > 220:
                messagebox.showerror("Лист не помещается",
                    "Рабочая область Ender-3 V3 KE примерно 220 × 220 мм. "
                    "Выберите A5 или пользовательский размер не больше 220 × 220 мм. "
                    "Полный лист A4 за один проход не помещается.")
                return
            zu=float(self.pen_up.get()); zd=float(self.pen_down.get())
            if zu <= zd:
                messagebox.showerror("Проверь Z", "Высота пера в поднятом положении должна быть больше высоты опущенного.")
                return
            feed=int(self.feed.get())
            out=["; EnderPenWriter - Ender-3 V3 KE","; Review Z heights and pen mount before running","G21","G90","M5",f"G0 Z{zu:.3f} F600"]
            for path in self.paths:
                if len(path)<2: continue
                x,y=path[0]
                out.append(f"G0 X{x:.3f} Y{h-y:.3f} F{feed}")
                out.append(f"G1 Z{zd:.3f} F300")
                for x,y in path[1:]:
                    out.append(f"G1 X{x:.3f} Y{h-y:.3f} F{feed}")
                out.append(f"G0 Z{zu:.3f} F600")
            out += ["M5", "G0 X10 Y10 F3000", "M84"]
            filename=filedialog.asksaveasfilename(defaultextension=".gcode",filetypes=[("G-code","*.gcode")],initialfile="homework.gcode")
            if not filename: return
            with open(filename,"w",encoding="utf-8") as f: f.write("\n".join(out)+"\n")
            messagebox.showinfo("Экспорт готов",f"G-code сохранён:\n{filename}\n\nПеред запуском проверьте Z пера и положение листа.")
        except Exception as e:
            messagebox.showerror("Ошибка",str(e))

if __name__=="__main__":
    root=tk.Tk()
    App(root)
    root.mainloop()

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
        self.colors={"bg":"#0b1020","panel":"#121a2b","panel2":"#182338","field":"#0d1525","line":"#26344c","text":"#edf3ff","muted":"#91a2bd","accent":"#7c5cff","paper":"#fffdf7","ink":"#202a3b"}
        s=ttk.Style(); s.theme_use("clam")
        s.configure(".",background=self.colors["bg"],foreground=self.colors["text"],font=("Segoe UI",10))
        s.configure("TFrame",background=self.colors["bg"])
        s.configure("TLabel",background=self.colors["bg"],foreground=self.colors["text"])
        s.configure("Panel.TLabel",background=self.colors["panel"],foreground=self.colors["text"])
        s.configure("Muted.TLabel",background=self.colors["bg"],foreground=self.colors["muted"])
        s.configure("Hero.TLabel",background=self.colors["bg"],foreground="#ffffff",font=("Segoe UI",23,"bold"))
        s.configure("TButton",padding=(13,10),borderwidth=0,font=("Segoe UI",10,"bold"),background=self.colors["panel2"],foreground=self.colors["text"])
        s.map("TButton",background=[("active","#293956")])
        s.configure("Accent.TButton",background=self.colors["accent"],foreground="#ffffff")
        s.map("Accent.TButton",background=[("active","#927aff")])
        s.configure("TEntry",fieldbackground=self.colors["field"],foreground=self.colors["text"],insertcolor="#ffffff",padding=8)
        s.configure("TCombobox",fieldbackground=self.colors["field"],background=self.colors["panel2"],foreground=self.colors["text"],padding=8)
        s.map("TCombobox",fieldbackground=[("readonly",self.colors["field"])],foreground=[("readonly",self.colors["text"])])
        s.configure("Horizontal.TScale",background=self.colors["panel"],troughcolor=self.colors["line"])

    def _build(self):
        c=self.colors
        outer=tk.Frame(self.root,bg=c["bg"]); outer.pack(fill="both",expand=True,padx=22,pady=18)
        header=tk.Frame(outer,bg=c["bg"]); header.pack(fill="x",pady=(0,18))
        mark=tk.Canvas(header,width=44,height=44,bg=c["bg"],highlightthickness=0); mark.pack(side="left",padx=(0,12))
        mark.create_rectangle(2,2,42,42,fill=c["accent"],outline="")
        mark.create_text(22,22,text="EP",fill="white",font=("Segoe UI",12,"bold"))
        titles=tk.Frame(header,bg=c["bg"]); titles.pack(side="left")
        ttk.Label(titles,text="EnderPenWriter",style="Hero.TLabel").pack(anchor="w")
        ttk.Label(titles,text="СТУДИЯ ПЕЧАТИ РУЧКОЙ  ·  ENDER-3 V3 KE",style="Muted.TLabel").pack(anchor="w")
        self.top_status=tk.Label(header,text="●  ГОТОВ К РАБОТЕ",bg="#12352f",fg="#6de0b5",padx=13,pady=8,font=("Segoe UI",9,"bold"))
        self.top_status.pack(side="right",pady=5)
        content=tk.Frame(outer,bg=c["bg"]); content.pack(fill="both",expand=True)
        content.grid_columnconfigure(0,weight=0,minsize=350); content.grid_columnconfigure(1,weight=1); content.grid_rowconfigure(0,weight=1)
        left=tk.Frame(content,bg=c["panel"],highlightbackground=c["line"],highlightthickness=1); left.grid(row=0,column=0,sticky="nsew",padx=(0,14))
        right=tk.Frame(content,bg=c["panel"],highlightbackground=c["line"],highlightthickness=1); right.grid(row=0,column=1,sticky="nsew")
        self._section_title(left,"01","ТВОЙ ТЕКСТ","Вставь задание или набери вручную")
        ew=tk.Frame(left,bg=c["field"],highlightbackground=c["line"],highlightthickness=1); ew.pack(fill="x",padx=16,pady=(4,14))
        self.editor=tk.Text(ew,height=8,bg=c["field"],fg=c["text"],insertbackground="white",selectbackground=c["accent"],relief="flat",wrap="word",font=("Segoe UI",12),padx=12,pady=12,undo=True)
        self.editor.pack(fill="both",expand=True); self.editor.insert("1.0",self.text.get()); self.editor.bind("<KeyRelease>",self._schedule_generate)
        self._section_title(left,"02","ПАРАМЕТРЫ ЛИСТА","Размер и размещение текста")
        settings=tk.Frame(left,bg=c["panel"]); settings.pack(fill="x",padx=16,pady=(3,10))
        ttk.Label(settings,text="Формат бумаги",style="Panel.TLabel").grid(row=0,column=0,sticky="w",pady=5)
        ttk.Combobox(settings,textvariable=self.page,values=["A4","A5","Пользовательский"],state="readonly",width=17).grid(row=0,column=1,sticky="e")
        self.page.trace_add("write",lambda *_:self._page_changed())
        ttk.Label(settings,text="Ширина × высота, мм",style="Panel.TLabel").grid(row=1,column=0,sticky="w",pady=5)
        dims=tk.Frame(settings,bg=c["panel"]); dims.grid(row=1,column=1,sticky="e")
        ttk.Entry(dims,textvariable=self.width,width=7).pack(side="left")
        ttk.Label(dims,text=" × ",style="Panel.TLabel").pack(side="left")
        ttk.Entry(dims,textvariable=self.height,width=7).pack(side="left")
        settings.grid_columnconfigure(1,weight=1)
        self._section_title(left,"03","ВНЕШНИЙ ВИД","Настрой аккуратность надписи")
        self._scale(left,"Высота букв",self.letter,2,12,"мм")
        self._scale(left,"Интервал строк",self.line_gap,0.5,5,"мм")
        self._scale(left,"Поля листа",self.margin,2,25,"мм")
        sr=tk.Frame(left,bg=c["panel"]); sr.pack(fill="x",padx=16,pady=(6,12))
        ttk.Label(sr,text="Начертание",style="Panel.TLabel").pack(side="left")
        ttk.Combobox(sr,textvariable=self.font,values=list(FONT_CHOICES),state="readonly",width=15).pack(side="right")
        self._section_title(left,"04","КАЛИБРОВКА ПЕРА","Проверь высоту держателя")
        z=tk.Frame(left,bg=c["panel2"],padx=10,pady=10); z.pack(fill="x",padx=16,pady=(3,12))
        ttk.Label(z,text="ПОДНЯТО Z",style="Panel.TLabel").grid(row=0,column=0,sticky="w")
        ttk.Entry(z,textvariable=self.pen_up,width=7).grid(row=1,column=0,padx=(0,10))
        ttk.Label(z,text="ОПУЩЕНО Z",style="Panel.TLabel").grid(row=0,column=1,sticky="w")
        ttk.Entry(z,textvariable=self.pen_down,width=7).grid(row=1,column=1)
        buttons=tk.Frame(left,bg=c["panel"]); buttons.pack(fill="x",padx=16,pady=(2,12))
        ttk.Button(buttons,text="↻  Обновить предпросмотр",command=self.generate).pack(fill="x",pady=(0,8))
        ttk.Button(buttons,text="↓  ЭКСПОРТ G-CODE",style="Accent.TButton",command=self.export).pack(fill="x")
        tk.Label(left,text="Шрифт сейчас строится по контурам букв, не одной линией.",bg=c["panel"],fg="#e8b96b",font=("Segoe UI",8),wraplength=310,justify="left").pack(anchor="w",padx=16,pady=(0,12))
        ph=tk.Frame(right,bg=c["panel"]); ph.pack(fill="x",padx=20,pady=(18,12))
        pt=tk.Frame(ph,bg=c["panel"]); pt.pack(side="left")
        tk.Label(pt,text="ПРЕДПРОСМОТР",bg=c["panel"],fg="white",font=("Segoe UI",12,"bold")).pack(anchor="w")
        tk.Label(pt,text="Так будет выглядеть текст на бумаге",bg=c["panel"],fg=c["muted"],font=("Segoe UI",9)).pack(anchor="w",pady=(3,0))
        self.paper_info=tk.Label(ph,text="A4 · 210 × 297 мм",bg=c["panel2"],fg="#c9d5ea",padx=11,pady=7,font=("Segoe UI",9,"bold")); self.paper_info.pack(side="right")
        cw=tk.Frame(right,bg=c["field"],highlightbackground=c["line"],highlightthickness=1); cw.pack(fill="both",expand=True,padx=20,pady=(0,14))
        self.canvas=tk.Canvas(cw,bg=c["field"],highlightthickness=0); self.canvas.pack(fill="both",expand=True,padx=8,pady=8)
        foot=tk.Frame(right,bg=c["panel"]); foot.pack(fill="x",padx=20,pady=(0,16))
        self.status=tk.Label(foot,text="Готово к предпросмотру",bg=c["panel"],fg=c["muted"],font=("Segoe UI",9)); self.status.pack(side="left")
        self.metrics=tk.Label(foot,text="0 контуров",bg=c["panel"],fg="#9daed0",font=("Segoe UI",9,"bold")); self.metrics.pack(side="right")
        self.canvas.bind("<Configure>",lambda e:self.draw_preview())

    def _section_title(self,parent,number,title,subtitle):
        c=self.colors; wrap=tk.Frame(parent,bg=c["panel"]); wrap.pack(fill="x",padx=16,pady=(14,6))
        tk.Label(wrap,text=number,bg=c["accent"],fg="white",font=("Segoe UI",8,"bold"),padx=7,pady=4).pack(side="left",padx=(0,9))
        labels=tk.Frame(wrap,bg=c["panel"]); labels.pack(side="left")
        tk.Label(labels,text=title,bg=c["panel"],fg="white",font=("Segoe UI",9,"bold")).pack(anchor="w")
        tk.Label(labels,text=subtitle,bg=c["panel"],fg=c["muted"],font=("Segoe UI",8)).pack(anchor="w",pady=(2,0))

    def _schedule_generate(self,event=None):
        if hasattr(self,"_refresh_job"): self.root.after_cancel(self._refresh_job)
        self._refresh_job=self.root.after(350,self.generate)

    def _scale(self,parent,label,var,lo,hi,unit=""):
        c=self.colors; row=tk.Frame(parent,bg=c["panel"]); row.pack(fill="x",padx=16,pady=(5,1))
        tk.Label(row,text=label,bg=c["panel"],fg="#dbe5f5",font=("Segoe UI",9)).pack(side="left")
        value=tk.Label(row,text=f"{var.get():.1f} {unit}",bg=c["panel"],fg="#b8a7ff",font=("Segoe UI",9,"bold")); value.pack(side="right")
        def changed(_=None):
            value.config(text=f"{var.get():.1f} {unit}"); self._schedule_generate()
        ttk.Scale(parent,variable=var,from_=lo,to=hi,orient="horizontal",command=changed).pack(fill="x",padx=16,pady=(0,4))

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
            self.status.config(text="Предпросмотр обновлён")
            self.top_status.config(text="●  МАКЕТ ОБНОВЛЁН")
        except Exception:
            self.status.config(text="Проверь размеры листа и параметры.")

    def draw_preview(self):
        if not hasattr(self,"canvas"): return
        c=self.canvas; c.delete("all"); cw=max(c.winfo_width(),100); ch=max(c.winfo_height(),100)
        try: w=float(self.width.get()); h=float(self.height.get())
        except Exception: return
        if w<=0 or h<=0: return
        scale=min((cw-72)/w,(ch-72)/h); pw=w*scale; ph=h*scale; ox=(cw-pw)/2; oy=(ch-ph)/2
        c.create_rectangle(ox+5,oy+7,ox+pw+5,oy+ph+7,fill="#070b14",outline="")
        c.create_rectangle(ox,oy,ox+pw,oy+ph,fill=self.colors["paper"],outline="#d7d9dc")
        for i in range(1,10):
            yy=oy+ph*i/10; c.create_line(ox+9,yy,ox+pw-9,yy,fill="#f0eee8",dash=(2,5))
        for path in self.paths:
            pts=[(ox+x*scale,oy+(h-y)*scale) for x,y in path]
            if len(pts)>1:
                flat=[v for p in pts for v in p]
                c.create_line(*flat,fill=self.colors["ink"],width=max(1,scale*0.22),joinstyle="round",capstyle="round",smooth=True)
        self.paper_info.config(text=f"{self.page.get()} · {w:g} × {h:g} мм")
        self.metrics.config(text=f"{len(self.paths)} контуров")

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

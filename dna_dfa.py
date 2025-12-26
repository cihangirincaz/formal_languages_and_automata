import tkinter as tk
from tkinter import messagebox
import time
import random

# --- AYARLAR ---
CANVAS_GENISLIK = 1100
CANVAS_YUKSEKLIK = 450
DAIRE_YARICAP = 35
GECIS_HIZI = 0.35

class ReferansOdakliDFA(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DNA Analiz Masası (Referans Odaklı Sistem)")
        self.geometry("1300x750")
        self.config(bg="#eceff1")

        # Veri Saklama
        self.gen_havuzu = []
        self.hastalik_havuzu = []
        self.durum_nesneleri = {}
        self.gecis_oklari = {}
        self.alfabe = ['A', 'C', 'G', 'T']
        
        self.sistem_mesgul = False # Kilit mekanizması

        self.arayuzu_kur()

    def arayuzu_kur(self):
        # ==========================================
        # 1. BÖLÜM: ANALİZ MASASI (REFERANS ALANI)
        # ==========================================
        frame_ref = tk.Frame(self, bg="#37474f", pady=15, relief=tk.RAISED, bd=4)
        frame_ref.pack(side=tk.TOP, fill=tk.X)

        tk.Label(frame_ref, text="🧬 ANALİZ MASASI (REFERANS VERİLER) 🦠", bg="#37474f", fg="#80cbc4", font=("Segoe UI", 16, "bold")).pack()
        
        # Grid yapısı ile yan yana kutular
        grid_frame = tk.Frame(frame_ref, bg="#37474f")
        grid_frame.pack(pady=10)

        # KUTU 1: AKTİF GEN
        tk.Label(grid_frame, text="SEÇİLİ GEN HAVUZU (DNA)", bg="#37474f", fg="white", font=("Arial", 9)).grid(row=0, column=0, padx=20)
        self.ref_dna_var = tk.StringVar()
        self.entry_ref_dna = tk.Entry(grid_frame, textvariable=self.ref_dna_var, font=("Consolas", 14, "bold"), width=30, bg="#263238", fg="#b2dfdb", justify="center", bd=3, relief=tk.SUNKEN)
        self.entry_ref_dna.grid(row=1, column=0, padx=20, ipady=5)
        # (Sadece Okunabilir yapmıyoruz, elle düzeltmeye de izin verelim)

        # VS Simgesi
        tk.Label(grid_frame, text="⚡\nTARAMA\n⚡", bg="#37474f", fg="#ffca28", font=("Arial", 10, "bold")).grid(row=1, column=1, padx=10)

        # KUTU 2: AKTİF HASTALIK
        tk.Label(grid_frame, text="ARANAN HASTALIK MOTİFİ", bg="#37474f", fg="white", font=("Arial", 9)).grid(row=0, column=2, padx=20)
        self.ref_hastalik_var = tk.StringVar()
        self.entry_ref_hastalik = tk.Entry(grid_frame, textvariable=self.ref_hastalik_var, font=("Arial", 14, "bold"), width=20, bg="#263238", fg="#ffcc80", justify="center", bd=3, relief=tk.SUNKEN)
        self.entry_ref_hastalik.grid(row=1, column=2, padx=20, ipady=5)

        # BAŞLAT BUTONU (Tam ortaya)
        self.btn_baslat = tk.Button(frame_ref, text="▶ BU VERİLERLE ANALİZİ BAŞLAT", command=self.analizi_baslat, bg="#2e7d32", fg="white", font=("Arial", 12, "bold"), padx=20)
        self.btn_baslat.pack(pady=10)

        # ==========================================
        # 2. BÖLÜM: SOL PANEL (HAVUZ YÖNETİMİ)
        # ==========================================
        sol_panel = tk.Frame(self, bg="#cfd8dc", width=300, padx=10, pady=10)
        sol_panel.pack(side=tk.LEFT, fill=tk.Y)

        # --- GEN HAVUZU ---
        frame_gen = tk.LabelFrame(sol_panel, text=" 1. Gen Havuzu Yönetimi ", bg="#cfd8dc", font=("Arial", 9, "bold"))
        frame_gen.pack(fill=tk.X, pady=5)
        
        self.entry_yeni_gen = tk.Entry(frame_gen, width=20)
        self.entry_yeni_gen.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(frame_gen, text="🎲", command=self.rastgele_gen_uret, bg="#009688", fg="white").pack(side=tk.LEFT)
        tk.Button(frame_gen, text="Ekle", command=self.gen_ekle, bg="#455a64", fg="white").pack(side=tk.LEFT, padx=2)
        
        self.lb_genler = tk.Listbox(sol_panel, height=8, font=("Consolas", 10))
        self.lb_genler.pack(fill=tk.X, pady=2)
        self.lb_genler.bind('<<ListboxSelect>>', self.gen_secildi) # Tıklayınca yukarı atacak

        # --- HASTALIK HAVUZU ---
        frame_hasta = tk.LabelFrame(sol_panel, text=" 2. Hastalık Listesi ", bg="#cfd8dc", font=("Arial", 9, "bold"))
        frame_hasta.pack(fill=tk.X, pady=(20, 5))

        self.entry_yeni_hastalik = tk.Entry(frame_hasta, width=20)
        self.entry_yeni_hastalik.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(frame_hasta, text="Ekle", command=self.hastalik_ekle, bg="#e65100", fg="white").pack(side=tk.LEFT, padx=5)

        self.lb_hastaliklar = tk.Listbox(sol_panel, height=8, font=("Arial", 10))
        self.lb_hastaliklar.pack(fill=tk.X, pady=2)
        self.lb_hastaliklar.bind('<<ListboxSelect>>', self.hastalik_secildi) # Tıklayınca yukarı atacak

        tk.Button(sol_panel, text="Tüm Listeleri Temizle", command=self.listeleri_temizle, bg="#b0bec5").pack(fill=tk.X, pady=20)

        # ==========================================
        # 3. BÖLÜM: SAĞ PANEL (GÖRSEL TUVAL)
        # ==========================================
        sag_panel = tk.Frame(self, bg="white", padx=10, pady=10)
        sag_panel.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)

        self.lbl_baslik = tk.Label(sag_panel, text="Lütfen listeden seçim yapın...", font=("Segoe UI", 18, "bold"), bg="white", fg="#90a4ae")
        self.lbl_baslik.pack()

        self.lbl_durum = tk.Label(sag_panel, text="", font=("Consolas", 12), bg="#eceff1", width=80, relief=tk.GROOVE)
        self.lbl_durum.pack(pady=5)

        self.canvas = tk.Canvas(sag_panel, width=CANVAS_GENISLIK, height=CANVAS_YUKSEKLIK, bg="white", relief=tk.SUNKEN, bd=2)
        self.canvas.pack(pady=10, expand=True)

    # ==========================================
    # İŞLEVSEL FONKSİYONLAR
    # ==========================================

    def rastgele_gen_uret(self):
        dna = "".join(random.choice(self.alfabe) for _ in range(20))
        self.entry_yeni_gen.delete(0, tk.END)
        self.entry_yeni_gen.insert(0, dna)

    def gen_ekle(self):
        dna = self.entry_yeni_gen.get().upper().strip()
        if dna and all(c in self.alfabe for c in dna):
            self.gen_havuzu.append(dna)
            self.lb_genler.insert(tk.END, f"🧬 {dna}")
            self.entry_yeni_gen.delete(0, tk.END)

    def hastalik_ekle(self):
        motif = self.entry_yeni_hastalik.get().upper().strip()
        if motif and all(c in self.alfabe for c in motif):
            self.hastalik_havuzu.append(motif)
            self.lb_hastaliklar.insert(tk.END, f"🦠 {motif}")
            self.entry_yeni_hastalik.delete(0, tk.END)

    # --- KRİTİK KISIM: LİSTEDEN SEÇİNCE YUKARI (REFERANS KUTUSUNA) ATMA ---
    def gen_secildi(self, event):
        if self.sistem_mesgul: return
        secim = self.lb_genler.curselection()
        if secim:
            veri = self.lb_genler.get(secim[0]).replace("🧬 ", "")
            self.ref_dna_var.set(veri) # Referans kutusunu güncelle
            self.tuvali_temizle()
            self.lbl_baslik.config(text="Gen Seçildi. Hastalık seçin.", fg="#455a64")

    def hastalik_secildi(self, event):
        if self.sistem_mesgul: return
        secim = self.lb_hastaliklar.curselection()
        if secim:
            veri = self.lb_hastaliklar.get(secim[0]).replace("🦠 ", "")
            self.ref_hastalik_var.set(veri) # Referans kutusunu güncelle
            self.tuvali_temizle()
            self.lbl_baslik.config(text="Hastalık Seçildi. 'Başlat'a basabilirsiniz.", fg="#ef6c00")

    def listeleri_temizle(self):
        self.lb_genler.delete(0, tk.END)
        self.lb_hastaliklar.delete(0, tk.END)
        self.gen_havuzu = []
        self.hastalik_havuzu = []
        self.tuvali_temizle()

    # ==========================================
    # DFA MANTIĞI VE ÇİZİM
    # ==========================================
    def tuvali_temizle(self):
        self.canvas.delete("all")
        self.durum_nesneleri = {}
        self.gecis_oklari = {}
        self.lbl_durum.config(text="")

    def sonraki_durum(self, motif, mevcut, harf):
        kelime = motif[:mevcut] + harf
        for i in range(len(kelime), 0, -1):
            if i <= len(motif) and kelime.endswith(motif[:i]):
                return i
        return 0

    def dfa_ciz(self, motif):
        self.tuvali_temizle()
        n = len(motif) + 1
        aralik = min(160, CANVAS_GENISLIK / (n + 1))
        start_x = (CANVAS_GENISLIK - ((n-1)*aralik)) / 2
        y = CANVAS_YUKSEKLIK / 2
        
        coords = {i: (start_x + i*aralik, y) for i in range(n)}

        # Oklar
        for i in range(n):
            targets = {}
            for harf in self.alfabe:
                tgt = n-1 if i == n-1 else self.sonraki_durum(motif, i, harf) # Finalde loop
                # Final durum indeksi len(motif)'tir. Düzeltme:
                if i == len(motif): tgt = len(motif)
                
                targets.setdefault(tgt, []).append(harf)

            sx, sy = coords[i]
            for t, chars in targets.items():
                dx, dy = coords[t]
                txt = ",".join(chars)
                
                if t == i + 1: # İleri
                    mid_x = (sx+dx)/2
                    oid = self.canvas.create_line(sx+DAIRE_YARICAP, sy, dx-DAIRE_YARICAP, dy, arrow=tk.LAST, width=3, fill="#2e7d32")
                    self.canvas.create_text(mid_x, sy-20, text=txt, fill="#2e7d32", font=("Arial", 10, "bold"))
                    self.gecis_oklari[(i, t)] = oid
                elif t == i: # Loop
                    self.canvas.create_arc(sx-30, sy-70, sx+30, sy+10, start=0, extent=180, style=tk.ARC, outline="gray")
                    self.canvas.create_text(sx, sy-80, text=txt, fill="gray", font=("Arial", 8))
                else: # Geri
                    mx = (sx+dx)/2
                    my = sy + 50 + abs(sx-dx)*0.1
                    oid = self.canvas.create_line(sx, sy+DAIRE_YARICAP, mx, my, dx, dy+DAIRE_YARICAP, smooth=True, arrow=tk.LAST, dash=(4,2), fill="#c62828")
                    self.canvas.create_text(mx, my+15, text=txt, fill="#c62828", font=("Arial", 8))
                    self.gecis_oklari[(i, t)] = oid

        # Daireler
        for i in range(n):
            x, y = coords[i]
            c, out, w, txt = "white", "black", 2, f"q{i}"
            if i == 0: out, w = "blue", 3
            if i == len(motif): out, w, txt = "red", 4, "HASTA"
            
            obj = self.canvas.create_oval(x-DAIRE_YARICAP, y-DAIRE_YARICAP, x+DAIRE_YARICAP, y+DAIRE_YARICAP, fill=c, outline=out, width=w)
            self.canvas.create_text(x, y, text=txt, font=("Arial", 10, "bold"))
            self.durum_nesneleri[i] = obj

    def gorsel_boya(self, aktif):
        for o in self.durum_nesneleri.values(): self.canvas.itemconfig(o, fill="white")
        self.canvas.itemconfig(self.durum_nesneleri[aktif], fill="#fff59d")
        self.update()

    def ok_vurgu(self, src, dst):
        if (src, dst) in self.gecis_oklari:
            oid = self.gecis_oklari[(src, dst)]
            old_f = self.canvas.itemcget(oid, "fill")
            old_w = self.canvas.itemcget(oid, "width")
            self.canvas.itemconfig(oid, fill="#ffab00", width=5)
            self.update()
            return oid, old_f, old_w
        return None, None, None

    # ==========================================
    # ANA ÇALIŞMA MANTIĞI (REFERANS ALMA)
    # ==========================================
    def analizi_baslat(self):
        # 1. REFERANS KUTULARINDAN VERİ OKU
        dna = self.ref_dna_var.get().upper().strip()
        motif = self.ref_hastalik_var.get().upper().strip()

        if not dna or not motif:
            messagebox.showerror("Eksik Veri", "Lütfen ANALİZ MASASI'ndaki kutuların dolu olduğundan emin olun.\nListeden seçim yaparak doldurabilirsiniz.")
            return

        # 2. SİSTEMİ KİLİTLE
        self.sistem_mesgul = True
        self.btn_baslat.config(state=tk.DISABLED, text="⏳ ÇALIŞIYOR...")
        
        # 3. GÖRSEL HAZIRLIK
        self.lbl_baslik.config(text=f"Analiz Ediliyor: {motif}", fg="#0277bd")
        self.dfa_ciz(motif)
        curr = 0
        final = len(motif)
        self.gorsel_boya(curr)
        time.sleep(1)

        # 4. SİMÜLASYON DÖNGÜSÜ
        bulundu = False
        for harf in dna:
            eski = curr
            
            if curr == final: # Zaten bulunduysa
                curr = final
                bulundu = True
                msg = f"Hastalık zaten tespit edildi. '{harf}' geçiliyor."
            else:
                curr = self.sonraki_durum(motif, curr, harf)
                if curr > eski: msg = f"✅ İlerleme: '{harf}' (q{eski}->q{curr})"
                elif curr < eski: msg = f"❌ Geri Dönüş: '{harf}' (q{eski}->q{curr})"
                else: msg = f"⏳ Sabit: '{harf}' (Loop)"

            self.lbl_durum.config(text=msg)
            self.gorsel_boya(curr)
            oid, c, w = self.ok_vurgu(eski, curr)
            time.sleep(GECIS_HIZI)
            if oid: self.canvas.itemconfig(oid, fill=c, width=w)

        # 5. SONUÇ VE BİTİŞ
        if curr == final:
            self.lbl_baslik.config(text=f"SONUÇ: {motif} POZİTİF (HASTA)!", fg="#d32f2f")
            messagebox.showwarning("SONUÇ", f"{motif} GENİ TESPİT EDİLDİ!")
        else:
            self.lbl_baslik.config(text=f"SONUÇ: {motif} NEGATİF (TEMİZ)", fg="#2e7d32")
            messagebox.showinfo("SONUÇ", "Hastalık geni bulunamadı.")

        self.sistem_mesgul = False
        self.btn_baslat.config(state=tk.NORMAL, text="▶ BU VERİLERLE ANALİZİ BAŞLAT")

if __name__ == "__main__":
    app = ReferansOdakliDFA()
    app.mainloop()
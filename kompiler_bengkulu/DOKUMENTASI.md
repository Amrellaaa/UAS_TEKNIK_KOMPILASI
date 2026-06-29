# Kompiler Mini Baso Bengkulu
### Dokumentasi — Kompilasi & Interpretasi Bahasa

---

## 1. Pendahuluan

Proyek ini membangun **kompiler mini** untuk bahasa pemrograman lokal bernama **Baso Bengkulu Compiler**, menggunakan sintaksis dan sebagian kosakata Baso Bengkulu/Indonesia. Kompiler ini mengubah kode sumber Baso Bengkulu menjadi kode **Python** yang bisa langsung dijalankan, melalui enam fase standar kompilasi:

```
Kode Sumber (.bengkulu)
        │
        ▼
   [1] LEXER  ──────────► Token-token
        │
        ▼
   [2] PARSER ──────────► AST (Abstract Syntax Tree)
        │
        ▼
   [3] SEMANTIC ANALYSIS ► Validasi jenis & simbol
        │
        ▼
   [4] OPTIMIZER ───────► AST yang dioptimasi
        │
        ▼
   [5] CODE GENERATOR ──► Kode Python
        │
        ▼
   [6] EXECUTION ───────► Hasil Output
```

---

## 2. Struktur Proyek

| File | Fungsi |
|---|---|
| `lexer.py` | Analisis leksikal (tokenisasi) |
| `parser.py` | Analisis sintaksis (parsing → AST) |
| `ast_nodes.py` | Definisi struktur AST |
| `semantic.py` | Analisis semantik (validasi jenis & simbol) |
| `optimizer.py` | Optimasi kode (constant folding, dead code elimination) |
| `code_generator.py` | Generasi kode Python |
| `compiler.py` | Pipeline utama + program demo |
| `contoh.bengkulu` | Contoh program lengkap dalam Baso Bengkulu |

---

## 3. Desain Bahasa & Grammar

### 3.1 Filosofi Desain

Bahasa ini menggunakan kosakata Baso Bengkulu/Indonesia untuk semua *keyword* agar mudah dipahami oleh penutur bahasa daerah Bengkulu, sedangkan struktur sintaksisnya meniru gaya C/JavaScript (kurung kurawal `{}` untuk blok, titik koma `;` untuk statement).

> **Catatan dialek:** salah satu ciri khas Baso Bengkulu (dialek Melayu Kota) adalah akhiran vokal *-a* yang sering bergeser jadi *-o* (mis. *nama* → *namo*, *angka* → *angko*, *bahasa* → *baso*). Kompiler ini sudah memakai bentuk dialek tersebut untuk kata yang punya akhiran *-a* (`angko`, dan kata-kata serupa di kode demo/contoh). Keyword lain seperti `buat`, `kalau`, `balik`, `selagi`, dll, tidak punya akhiran *-a* sehingga bentuknya sama dengan Bahasa Indonesia — bisa jadi proyek ini masih perlu masukan penutur asli Baso Bengkulu untuk kosakata yang lebih otentik di luar pola *-a → -o* ini.

### 3.2 Kosakata (Keywords)

| Keyword Bengkulu | Arti | Cara Pakai |
|---|---|---|
| `buat` | deklarasi fungsi | `buat namo(param) { ... }` |
| `balik` | `return` | `balik ekspresi;` |
| `kalau` | `if` | `kalau (kondisi) { ... }` |
| `kalau_lain` | `else if` | `kalau_lain (kondisi) { ... }` |
| `lain` | `else` | `lain { ... }` |
| `selagi` | `while` | `selagi (kondisi) { ... }` |
| `untuk` | `for` | `untuk (x dalam daftar) { ... }` |
| `dan` | `and` | `a dan b` |
| `atau` | `or` | `a atau b` |
| `bukan` | `not` | `bukan a` |
| `berhenti` | `break` | `berhenti;` |
| `lanjut` | `continue` | `lanjut;` |
| `tampilkan` / `cetak` | `print` | `tampilkan(ekspresi);` |
| `angko` (alias `angka`) | tipe integer | `angko x = 10;` |
| `tulisan` | tipe string | `tulisan s = "halo";` |
| `desimal` | tipe float | `desimal pi = 3.14;` |
| `bool` | tipe boolean | `bool b = benar;` |
| `daftar` | tipe array/list | `daftar arr = [1,2,3];` |
| `benar` | `true` | `benar` |
| `salah` | `false` | `salah` |
| `kosong` | `null/None` | `kosong` |

### 3.3 Perbandingan dengan Bahasa Jawa (Versi Lama)

| Bahasa Jawa | Baso Bengkulu | Arti |
|---|---|---|
| `gawe` | `buat` | buat/definisi fungsi |
| `bali` | `balik` | return |
| `yen` | `kalau` | if |
| `nanging_yen` | `kalau_lain` | else if |
| `liyane` | `lain` | else |
| `nalika` | `selagi` | while |
| `kanggo` | `untuk` | for |
| `lan` | `dan` | and |
| `utawa` | `atau` | or |
| `ora` | `bukan` | not |
| `mandeg` | `berhenti` | break |
| `terusno` | `lanjut` | continue |
| `tampilno` | `tampilkan` | print |
| `ing` | `dalam` | in (for-loop) |

---

## 4. Cara Menggunakan

### Menjalankan Demo
```bash
python compiler.py 1   # Demo Fibonacci
python compiler.py 2   # Demo Jenis Data
python compiler.py 3   # Demo Kondisi & Loop
python compiler.py 4   # Demo Daftar/Array
python compiler.py 5   # Demo Faktorial Rekursif
```

### Menjalankan File .bengkulu
```bash
python compiler.py contoh.bengkulu
```

### Mode Interaktif
```bash
python compiler.py
# Pilih 6 untuk menulis kode sendiri
# Ketik SELESAI untuk mengakhiri input
```

---

## 5. Contoh Program

### Program Sederhana
```bengkulu
// Program Hello World
tampilkan("Halo Dunia!");

// Variabel
angko x = 10;
tulisan namo = "Sari";
tampilkan("Namo:", namo, "umur:", x, "tahun");
```

### Kondisi dan Loop
```bengkulu
// Kondisi
kalau (x > 5) {
    tampilkan("x besar");
} kalau_lain (x == 5) {
    tampilkan("x sama dengan 5");
} lain {
    tampilkan("x kecil");
}

// Loop selagi
angko i = 0;
selagi (i < 10) {
    tampilkan(i);
    i = i + 1;
}
```

### Fungsi Rekursif
```bengkulu
buat faktorial(n) {
    kalau (n <= 1) {
        balik 1;
    }
    balik n * faktorial(n - 1);
}

tampilkan("5! =", faktorial(5));
```

---

## 6. Fitur Kompiler

- **Lexer**: Tokenisasi lengkap dengan keyword Baso Bengkulu
- **Parser**: Recursive descent parser untuk ekspresi dan statement
- **Analisis Semantik**: Pengecekan tipe data dan deklarasi variabel/fungsi
- **Optimizer**: Constant folding, dead code elimination, identity laws
- **Code Generator**: Output kode Python yang valid dan bisa dijalankan

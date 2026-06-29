"""
=============================================================
  KOMPILER MINI BASO BENGKULU
  Modul: COMPILER (Titik Utama)

  Pipeline:
    Kode Sumber → Lexer → Parser → AST → Analisis Semantik
                → Optimasi → Code Generation → Python Output
=============================================================
"""

import sys
import os
import traceback

from lexer import Lexer
from parser import Parser
from semantic import AnaliseSemantik
from optimizer import Optimizer
from code_generator import GeneratorKode


VERSI = "1.0.0"

SPANDUK = r"""
╔══════════════════════════════════════════════════════════╗
║      KOMPILER MINI BASO BENGKULU  v{}               ║
║  Ngasilkan kode Python dari program Baso Bengkulu      ║
╚══════════════════════════════════════════════════════════╝
""".format(VERSI)


class Compiler:
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.kesalahan: list = []

    def kompil(self, kode_sumber: str, nama_file: str = "<stdin>") -> str | None:
        print(SPANDUK)
        print(f"  Mengolah: {nama_file}")
        print("="*60)

        # ─── FASE 1: LEXER ──────────────────────────────────
        print("\n▶ FASE 1: ANALISIS LEKSIKAL (LEXER)")
        lexer = Lexer(kode_sumber)
        tokens = lexer.tokenisasi()

        if lexer.ada_kesalahan():
            lexer.tampilkan_kesalahan()
            return None

        if self.verbose:
            lexer.tampilkan_tokens()

        print(f"  ✓ {len(tokens)-1} token ditemukan")

        # ─── FASE 2: PARSER ─────────────────────────────────
        print("\n▶ FASE 2: ANALISIS SINTAKSIS (PARSER)")
        parser = Parser(tokens)
        ast = parser.parse()

        if parser.ada_kesalahan():
            parser.tampilkan_kesalahan()
            return None

        print(f"  ✓ AST dihasilkan ({len(ast.isi)} statement)")

        if self.verbose:
            print("\n  ABSTRACT SYNTAX TREE:")
            print("  " + "-"*55)
            print(ast.tampilkan(2))
            print("  " + "-"*55)

        # ─── FASE 3: ANALISIS SEMANTIK ──────────────────────
        print("\n▶ FASE 3: ANALISIS SEMANTIK")
        analisis = AnaliseSemantik(ast)
        hasil_semantik = analisis.analisis()

        if self.verbose:
            analisis.tampilkan_hasil()

        if not hasil_semantik:
            print("  ✗ Kompilasi dihentikan kareno kesalahan semantik.")
            return None

        print("  ✓ Tidak ado kesalahan semantik")

        # ─── FASE 4: OPTIMASI ───────────────────────────────
        print("\n▶ FASE 4: OPTIMASI KODE")
        optimizer = Optimizer(ast)
        ast_dioptimasi = optimizer.optimasi()

        # ─── FASE 5: GENERASI KODE ──────────────────────────
        print("\n▶ FASE 5: GENERASI KODE PYTHON")
        generator = GeneratorKode(ast_dioptimasi)
        kode_python = generator.tampilkan_kode()

        print("\n" + "="*60)
        print("  ✓ KOMPILASI BERHASIL!")
        print("="*60)
        return kode_python

    def jalankan(self, kode_sumber: str, nama_file: str = "<stdin>") -> bool:
        """Kompil dan jalankan kode Bengkulu"""
        kode_python = self.kompil(kode_sumber, nama_file)
        if kode_python is None:
            return False

        print("\n▶ FASE 6: MENJALANKAN KODE")
        print("="*60)
        print("  OUTPUT:")
        print("  " + "-"*55)
        try:
            exec(kode_python, {})
            print("  " + "-"*55)
            print("  ✓ Program selesai tanpo kesalahan")
            return True
        except Exception as e:
            print(f"\n  ✗ Runtime Error: {e}")
            traceback.print_exc()
            return False


# ─── CONTOH PROGRAM DEMO ─────────────────────────────────────
DEMO_1_FIBONACCI = """
// Program Fibonacci dalam Baso Bengkulu
// =========================================

buat fibonacci(n) {
    kalau (n <= 1) {
        balik n;
    }
    balik fibonacci(n - 1) + fibonacci(n - 2);
}

angko hasil = fibonacci(10);
tampilkan("Fibonacci ke-10 adalah:", hasil);

tampilkan("Deret Fibonacci:");
angko i = 0;
selagi (i < 10) {
    tampilkan(fibonacci(i));
    i = i + 1;
}
"""

DEMO_2_JENIS_DATA = """
// Demo Jenis Data Baso Bengkulu
// =================================

angko umur = 20;
tulisan namo = "Sari Bengkulu";
desimal tinggi = 1.65;
bool aktif = benar;

tampilkan("Namo:", namo);
tampilkan("Umur:", umur, "tahun");
tampilkan("Tinggi:", tinggi, "meter");

// Operasi aritmatika
angko a = 10;
angko b = 3;
tampilkan("Tambah:", a + b);
tampilkan("Kurang:", a - b);
tampilkan("Kali:", a * b);
tampilkan("Bagi:", a / b);
tampilkan("Siso bagi:", a % b);
"""

DEMO_3_KONDISI_LOOP = """
// Demo Kondisi dan Loop Baso Bengkulu
// =======================================

buat cek_genap(n) {
    kalau (n % 2 == 0) {
        balik benar;
    }
    lain {
        balik salah;
    }
}

// Loop dan kondisi
angko i = 1;
selagi (i <= 20) {
    kalau (cek_genap(i)) {
        tampilkan(i, "angko genap");
    } kalau_lain (i % 3 == 0) {
        tampilkan(i, "bisa dibagi 3");
    } lain {
        tampilkan(i, "ganjil");
    }
    i = i + 1;
}
"""

DEMO_4_DAFTAR = """
// Demo Daftar (Array) Baso Bengkulu
// =====================================

daftar bilangan = [10, 20, 30, 40, 50];
tampilkan("Elemen pertamo:", bilangan[0]);
tampilkan("Elemen ketigo:", bilangan[2]);

// Fungsi menghitung jumlah daftar
buat jumlahkan(arr, panjang) {
    angko total = 0;
    angko idx = 0;
    selagi (idx < panjang) {
        total = total + arr[idx];
        idx = idx + 1;
    }
    balik total;
}

angko total = jumlahkan(bilangan, 5);
tampilkan("Jumlah semuo elemen:", total);
"""

DEMO_5_REKURSIF = """
// Demo Fungsi Rekursif - Faktorial
// ==================================

buat faktorial(n) {
    kalau (n <= 1) {
        balik 1;
    }
    balik n * faktorial(n - 1);
}

// Test faktorial
angko i = 1;
selagi (i <= 10) {
    tampilkan(i, "! =", faktorial(i));
    i = i + 1;
}
"""


def main():
    demos = {
        '1': ('Fibonacci', DEMO_1_FIBONACCI),
        '2': ('Jenis Data', DEMO_2_JENIS_DATA),
        '3': ('Kondisi & Loop', DEMO_3_KONDISI_LOOP),
        '4': ('Daftar/Array', DEMO_4_DAFTAR),
        '5': ('Faktorial Rekursif', DEMO_5_REKURSIF),
    }

    if len(sys.argv) > 1:
        if sys.argv[1].endswith('.bengkulu'):
            try:
                with open(sys.argv[1], 'r', encoding='utf-8') as f:
                    kode = f.read()
                compiler = Compiler(verbose=True)
                compiler.jalankan(kode, sys.argv[1])
                return
            except FileNotFoundError:
                print(f"File '{sys.argv[1]}' tidak ditemukan!")
                return

        if sys.argv[1] in demos:
            pilihan = sys.argv[1]
        else:
            pilihan = '1'
    else:
        print(SPANDUK)
        print("Pilih Program Demo:")
        for k, (nama, _) in demos.items():
            print(f"  [{k}] {nama}")
        print("  [6] Tulis kode sendiri")
        print()
        pilihan = input("Pilihan (1-6): ").strip() or '1'

    if pilihan == '6':
        print("\nTulis kode Baso Bengkulu (ketik 'SELESAI' di baris kosong untuk berhenti):")
        baris = []
        while True:
            try:
                baris_inp = input()
                if baris_inp.strip().upper() == 'SELESAI':
                    break
                baris.append(baris_inp)
            except EOFError:
                break
        kode = "\n".join(baris)
        nama = "kode_custom"
    elif pilihan in demos:
        nama, kode = demos[pilihan]
        print(f"\nMenjalankan demo: {nama}")
        print("\nKode Sumber Baso Bengkulu:")
        print("-" * 60)
        for i, baris in enumerate(kode.strip().split('\n'), 1):
            print(f"  {i:3} | {baris}")
        print("-" * 60)
    else:
        nama, kode = demos['1']

    compiler = Compiler(verbose=True)
    compiler.jalankan(kode, f"demo_{nama}.bengkulu")


if __name__ == '__main__':
    main()

"""
=============================================================
  KOMPILER MINI BASO BENGKULU
  Modul: LEXER (Analisis Leksikal)
  Ngubah kode sumber jadi token-token
=============================================================
"""

import re
from dataclasses import dataclass
from typing import List, Optional


# ─── TOKEN DEFINITION ────────────────────────────────────────
@dataclass
class Token:
    tipe: str
    nilai: str
    baris: int
    kolom: int

    def __repr__(self):
        return f"Token({self.tipe}, {self.nilai!r}, baris={self.baris}, kol={self.kolom})"


# ─── TOKEN SPEC ──────────────────────────────────────────────
token_spec = [
    ('KOMENTAR_BANYAK',       r'/\*[\s\S]*?\*/'),
    ('KOMENTAR_SATU',         r'//[^\n]*'),
    ('FSTRING_GANDA',         r'f"([^"\\]|\\.)*"'),
    ('FSTRING_TUNGGAL',       r"f'([^'\\]|\\.)*'"),
    ('RAW_STRING_TUNGGAL',    r"r'[^']*'"),
    ('RAW_STRING_GANDA',      r'r"[^"]*"'),
    ('TULISAN_BANYAK',        r'"""[\s\S]*?"""'),
    ('TULISAN_GANDA',         r'"([^"\\]|\\.)*"'),
    ('TULISAN_TUNGGAL',       r"'([^'\\]|\\.)*'"),
    ('DESIMAL',               r'\d+\.\d+'),
    ('NOMER',                 r'\d+'),

    # Keywords Baso Bengkulu
    ('BUAT_FUNGSI',           r'\bbuat\b'),        # buat (membuat fungsi)
    ('BALIK',                 r'\bbalik\b'),        # balik (return)
    ('KALAU',                 r'\bkalau\b'),        # kalau (if)
    ('KALAU_LAIN',            r'\bkalau_lain\b'),   # kalau_lain (else if)
    ('LAIN',                  r'\blain\b'),         # lain (else)
    ('UNTUK',                 r'\buntuk\b'),        # untuk (for)
    ('SELAGI',                r'\bselagi\b'),       # selagi (while)
    ('DAN',                   r'\bdan\b'),          # dan (and)
    ('ATAU',                  r'\batau\b'),         # atau (or)
    ('BUKAN',                 r'\bbukan\b'),        # bukan (not)
    ('BERHENTI',              r'\bberhenti\b'),     # berhenti (break)
    ('LANJUT',                r'\blanjut\b'),       # lanjut (continue)
    ('TAMPILKAN',             r'\btampilkan\b'),    # tampilkan (print)
    ('CETAK',                 r'\bcetak\b'),        # cetak (print alt)
    ('JENIS_INT',             r'\b(angko|angka)\b'), # angko (int) — dialek Bengkulu asli, "angka" tetap didukung biar kode lamo gak rusak
    ('JENIS_STR',             r'\btulisan\b'),      # tulisan (string)
    ('JENIS_FLOAT',           r'\bdesimal\b'),      # desimal (float)
    ('JENIS_BOOL',            r'\bbool\b'),         # bool
    ('BENAR',                 r'\bbenar\b'),        # benar (true)
    ('SALAH',                 r'\bsalah\b'),        # salah (false)
    ('KOSONG',                r'\bkosong\b'),       # kosong (null/none)
    ('DAFTAR',                r'\bdaftar\b'),       # daftar (list/array)

    # Identifiers & Operators
    ('PENGENAL',              r'[a-zA-Z_]\w*'),
    ('SAMA_DENGAN',           r'=='),
    ('TIDAK_SAMA',            r'!='),
    ('KECIL_SAMA',            r'<='),
    ('BESAR_SAMA',            r'>='),
    ('LEBIH_KECIL',           r'<'),
    ('LEBIH_BESAR',           r'>'),
    ('ISIAN',                 r'='),
    ('PANGKAT',               r'\*\*'),
    ('TAMBAH_ISIAN',          r'\+='),
    ('KURANG_ISIAN',          r'-='),
    ('KALI_ISIAN',            r'\*='),
    ('BAGI_ISIAN',            r'/='),
    ('TAMBAH',                r'\+'),
    ('KURANG',                r'-'),
    ('KALI',                  r'\*'),
    ('BAGI',                  r'/'),
    ('SISA_BAGI',             r'%'),

    # Delimiters
    ('KURUNG_BUKA',           r'\('),
    ('KURUNG_TUTUP',          r'\)'),
    ('KURAWAL_BUKA',          r'\{'),
    ('KURAWAL_TUTUP',         r'\}'),
    ('SIKU_BUKA',             r'\['),
    ('SIKU_TUTUP',            r'\]'),
    ('TITIK_KOMA',            r';'),
    ('TITIK_DUA',             r':'),
    ('KOMA',                  r','),
    ('TITIK',                 r'\.'),
    ('SPASI',                 r'\s+'),
    ('TIDAK_DIKENAL',         r'.'),
]


# ─── LEXER CLASS ─────────────────────────────────────────────
class Lexer:
    def __init__(self, sumber: str):
        self.sumber = sumber
        self.tokens: List[Token] = []
        self.kesalahan: List[str] = []

    def tokenisasi(self) -> List[Token]:
        """Ngubah kode sumber jadi daftar token"""
        pola_gabung = '|'.join(f'(?P<{tipe}>{pola})' for tipe, pola in token_spec)
        regex = re.compile(pola_gabung, re.DOTALL)

        baris = 1
        awal_baris = 0

        for m in regex.finditer(self.sumber):
            tipe = m.lastgroup
            nilai = m.group()
            kolom = m.start() - awal_baris + 1

            # Hitung baris
            if tipe == 'SPASI':
                newlines = nilai.count('\n')
                if newlines:
                    baris += newlines
                    awal_baris = m.start() + nilai.rfind('\n') + 1
                continue  # Skip spasi

            if tipe in ('KOMENTAR_BANYAK', 'KOMENTAR_SATU'):
                newlines = nilai.count('\n')
                if newlines:
                    baris += newlines
                    awal_baris = m.start() + nilai.rfind('\n') + 1
                continue  # Skip komentar

            if tipe == 'TIDAK_DIKENAL':
                err = f"Karakter dak dikenal '{nilai}' di baris {baris}, kolom {kolom}"
                self.kesalahan.append(err)
                continue

            tok = Token(tipe, nilai, baris, kolom)
            self.tokens.append(tok)

        # Tambah token EOF
        self.tokens.append(Token('EOF', '', baris, 0))
        return self.tokens

    def tampilkan_tokens(self):
        """Nampilkan semuo token"""
        print("\n" + "="*60)
        print("  HASIL ANALISIS LEKSIKAL (LEXER)")
        print("="*60)
        print(f"{'NO':<4} {'TIPE':<25} {'NILAI':<20} {'BARIS':<6} {'KOLOM'}")
        print("-"*60)
        for i, tok in enumerate(self.tokens, 1):
            if tok.tipe != 'EOF':
                print(f"{i:<4} {tok.tipe:<25} {repr(tok.nilai):<20} {tok.baris:<6} {tok.kolom}")
        print("="*60)

    def ada_kesalahan(self) -> bool:
        return len(self.kesalahan) > 0

    def tampilkan_kesalahan(self):
        print("\n[KESALAHAN LEXER]")
        for err in self.kesalahan:
            print(f"  ✗ {err}")

"""
=============================================================
  KOMPILER MINI BASO BENGKULU
  Modul: PARSER (Analisis Sintaksis)
  Ngubah token jadi AST (Abstract Syntax Tree)
=============================================================
"""

from typing import List, Optional
from lexer import Token
from ast_nodes import *


class KesalahanParser(Exception):
    def __init__(self, pesan: str, baris: int = 0, kolom: int = 0):
        super().__init__(pesan)
        self.baris = baris
        self.kolom = kolom


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = [t for t in tokens if t.tipe != 'EOF']
        self.tokens.append(Token('EOF', '', 0, 0))
        self.pos = 0
        self.kesalahan: List[str] = []

    # ─── HELPERS ────────────────────────────────────────────
    def token_sekarang(self) -> Token:
        return self.tokens[self.pos]

    def token_berikut(self) -> Token:
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return Token('EOF', '', 0, 0)

    def maju(self) -> Token:
        tok = self.token_sekarang()
        self.pos += 1
        return tok

    def cocok(self, *tipe_token: str) -> bool:
        return self.token_sekarang().tipe in tipe_token

    def harapkan(self, tipe: str) -> Token:
        tok = self.token_sekarang()
        if tok.tipe != tipe:
            raise KesalahanParser(
                f"Diharapkan '{tipe}', tapi dapat '{tok.tipe}' ('{tok.nilai}')",
                tok.baris, tok.kolom
            )
        return self.maju()

    def masih_ada(self) -> bool:
        return not self.cocok('EOF')

    # ─── MAIN PARSE ─────────────────────────────────────────
    def parse(self) -> Program:
        """Entry point — menghasilkan program"""
        program = Program()
        while self.masih_ada():
            pos_sebelum = self.pos
            try:
                stmt = self.parse_statement()
                if stmt:
                    program.isi.append(stmt)
                while self.cocok('TITIK_KOMA'):
                    self.maju()
            except KesalahanParser as e:
                self.kesalahan.append(
                    f"Kesalahan di baris {e.baris}, kolom {e.kolom}: {e}"
                )
                while self.masih_ada() and not self.cocok('TITIK_KOMA', 'KURAWAL_TUTUP'):
                    self.maju()
                if self.cocok('TITIK_KOMA'):
                    self.maju()

            if self.pos == pos_sebelum:
                if self.masih_ada():
                    tok = self.token_sekarang()
                    self.kesalahan.append(
                        f"Kesalahan di baris {tok.baris}, kolom {tok.kolom}: "
                        f"tidak bisa parse token '{tok.nilai}' (tipe: {tok.tipe})"
                    )
                self.maju()
        return program

    # ─── STATEMENTS ─────────────────────────────────────────
    def parse_statement(self) -> Optional[SimpulAST]:
        tok = self.token_sekarang()

        if tok.tipe == 'BUAT_FUNGSI':
            return self.parse_fungsi()
        elif tok.tipe == 'KALAU':
            return self.parse_kalau()
        elif tok.tipe == 'SELAGI':
            return self.parse_selagi()
        elif tok.tipe == 'UNTUK':
            return self.parse_untuk()
        elif tok.tipe == 'BALIK':
            return self.parse_balik()
        elif tok.tipe in ('TAMPILKAN', 'CETAK'):
            return self.parse_cetak()
        elif tok.tipe == 'BERHENTI':
            self.maju()
            return StatementBerhenti()
        elif tok.tipe == 'LANJUT':
            self.maju()
            return StatementLanjut()
        elif tok.tipe in ('JENIS_INT', 'JENIS_STR', 'JENIS_FLOAT', 'JENIS_BOOL', 'DAFTAR'):
            return self.parse_deklarasi_jenis()
        elif tok.tipe == 'PENGENAL':
            return self.parse_pengenal_stmt()
        else:
            eksp = self.parse_ekspresi()
            return StatementEkspresi(ekspresi=eksp)

    def parse_deklarasi_jenis(self) -> StatementIsian:
        """Parsing: angko x = 10;"""
        jenis = self.maju()
        pengenal = self.harapkan('PENGENAL')
        self.harapkan('ISIAN')
        nilai = self.parse_ekspresi()
        return StatementIsian(nama=pengenal.nilai, nilai=nilai, jenis_data=jenis.tipe)

    def parse_pengenal_stmt(self) -> SimpulAST:
        """Parsing pengenal: bisa isian, compound assignment, atau ekspresi"""
        pengenal = self.maju()

        # Compound assignment
        if self.cocok('TAMBAH_ISIAN', 'KURANG_ISIAN', 'KALI_ISIAN', 'BAGI_ISIAN'):
            op_tok = self.maju()
            op_map = {
                'TAMBAH_ISIAN': '+', 'KURANG_ISIAN': '-',
                'KALI_ISIAN': '*', 'BAGI_ISIAN': '/'
            }
            op = op_map[op_tok.tipe]
            nilai = self.parse_ekspresi()
            kiri = Pengenal(nama=pengenal.nilai)
            return StatementIsian(
                nama=pengenal.nilai,
                nilai=EkspresiDua(kiri=kiri, operator=op, kanan=nilai)
            )

        # Assignment biasa
        if self.cocok('ISIAN'):
            self.maju()
            nilai = self.parse_ekspresi()
            return StatementIsian(nama=pengenal.nilai, nilai=nilai)

        # Ekspresi (misal panggilan fungsi)
        self.pos -= 1
        eksp = self.parse_ekspresi()
        return StatementEkspresi(ekspresi=eksp)

    def parse_fungsi(self) -> DeklarasiFungsi:
        """Parsing: buat nama(param1, param2) { ... }"""
        self.harapkan('BUAT_FUNGSI')
        nama = self.harapkan('PENGENAL')
        self.harapkan('KURUNG_BUKA')

        parameter = []
        while not self.cocok('KURUNG_TUTUP', 'EOF'):
            if self.cocok('JENIS_INT', 'JENIS_STR', 'JENIS_FLOAT', 'JENIS_BOOL', 'DAFTAR'):
                self.maju()
            param = self.harapkan('PENGENAL')
            parameter.append(param.nilai)
            if self.cocok('KOMA'):
                self.maju()

        self.harapkan('KURUNG_TUTUP')
        self.harapkan('KURAWAL_BUKA')

        tubuh = []
        while not self.cocok('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                tubuh.append(stmt)
            while self.cocok('TITIK_KOMA'):
                self.maju()

        self.harapkan('KURAWAL_TUTUP')
        return DeklarasiFungsi(nama=nama.nilai, parameter=parameter, tubuh=tubuh)

    def parse_kalau(self) -> StatementKalau:
        """Parsing: kalau (kondisi) { ... } kalau_lain (...) { ... } lain { ... }"""
        self.harapkan('KALAU')
        self.harapkan('KURUNG_BUKA')
        kondisi = self.parse_ekspresi()
        self.harapkan('KURUNG_TUTUP')
        self.harapkan('KURAWAL_BUKA')

        tubuh_benar = []
        while not self.cocok('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                tubuh_benar.append(stmt)
            while self.cocok('TITIK_KOMA'):
                self.maju()
        self.harapkan('KURAWAL_TUTUP')

        kalau_lain = []
        while self.cocok('KALAU_LAIN'):
            self.maju()
            self.harapkan('KURUNG_BUKA')
            cond = self.parse_ekspresi()
            self.harapkan('KURUNG_TUTUP')
            self.harapkan('KURAWAL_BUKA')
            body = []
            while not self.cocok('KURAWAL_TUTUP', 'EOF'):
                stmt = self.parse_statement()
                if stmt:
                    body.append(stmt)
                while self.cocok('TITIK_KOMA'):
                    self.maju()
            self.harapkan('KURAWAL_TUTUP')
            kalau_lain.append((cond, body))

        tubuh_lain = []
        if self.cocok('LAIN'):
            self.maju()
            self.harapkan('KURAWAL_BUKA')
            while not self.cocok('KURAWAL_TUTUP', 'EOF'):
                stmt = self.parse_statement()
                if stmt:
                    tubuh_lain.append(stmt)
                while self.cocok('TITIK_KOMA'):
                    self.maju()
            self.harapkan('KURAWAL_TUTUP')

        return StatementKalau(
            kondisi=kondisi,
            tubuh_benar=tubuh_benar,
            kalau_lain=kalau_lain,
            tubuh_lain=tubuh_lain
        )

    def parse_selagi(self) -> StatementSelagi:
        """Parsing: selagi (kondisi) { ... }"""
        self.harapkan('SELAGI')
        self.harapkan('KURUNG_BUKA')
        kondisi = self.parse_ekspresi()
        self.harapkan('KURUNG_TUTUP')
        self.harapkan('KURAWAL_BUKA')

        tubuh = []
        while not self.cocok('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                tubuh.append(stmt)
            while self.cocok('TITIK_KOMA'):
                self.maju()
        self.harapkan('KURAWAL_TUTUP')
        return StatementSelagi(kondisi=kondisi, tubuh=tubuh)

    def parse_untuk(self) -> SimpulAST:
        """Parsing untuk: bisa for-in atau for gaya-C"""
        self.harapkan('UNTUK')
        self.harapkan('KURUNG_BUKA')

        pos_scan = self.pos
        depth = 1
        ada_titik_koma = False

        while pos_scan < len(self.tokens) and depth > 0:
            t = self.tokens[pos_scan]
            if t.tipe == 'KURUNG_BUKA':
                depth += 1
            elif t.tipe == 'KURUNG_TUTUP':
                depth -= 1
            elif t.tipe == 'TITIK_KOMA' and depth == 1:
                ada_titik_koma = True
                break
            pos_scan += 1

        if ada_titik_koma:
            return self.parse_untuk_c()
        else:
            return self.parse_untuk_in()

    def parse_untuk_in(self) -> StatementUntuk:
        """Parsing: untuk (x dalam daftar) { ... }"""
        pengenal = self.harapkan('PENGENAL')
        tok_dalam = self.token_sekarang()
        if tok_dalam.nilai == 'dalam':
            self.maju()
        else:
            raise KesalahanParser(
                f"Diharapkan 'dalam', tapi dapat '{tok_dalam.nilai}'",
                tok_dalam.baris, tok_dalam.kolom
            )
        iterabel = self.parse_ekspresi()
        self.harapkan('KURUNG_TUTUP')
        self.harapkan('KURAWAL_BUKA')

        tubuh = []
        while not self.cocok('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                tubuh.append(stmt)
            while self.cocok('TITIK_KOMA'):
                self.maju()
        self.harapkan('KURAWAL_TUTUP')
        return StatementUntuk(pengenal=pengenal.nilai, iterabel=iterabel, tubuh=tubuh)

    def parse_untuk_c(self) -> StatementUntukC:
        """Parsing: untuk (init; kondisi; langkah) { ... }"""
        inisialisasi = None
        if not self.cocok('TITIK_KOMA'):
            if self.cocok('JENIS_INT', 'JENIS_STR', 'JENIS_FLOAT', 'JENIS_BOOL', 'DAFTAR'):
                inisialisasi = self.parse_deklarasi_jenis()
            elif self.cocok('PENGENAL'):
                inisialisasi = self.parse_pengenal_stmt()
        self.harapkan('TITIK_KOMA')

        kondisi = self.parse_ekspresi()
        self.harapkan('TITIK_KOMA')

        langkah = None
        if not self.cocok('KURUNG_TUTUP'):
            if self.cocok('PENGENAL'):
                langkah = self.parse_pengenal_stmt()

        self.harapkan('KURUNG_TUTUP')
        self.harapkan('KURAWAL_BUKA')

        tubuh = []
        while not self.cocok('KURAWAL_TUTUP', 'EOF'):
            stmt = self.parse_statement()
            if stmt:
                tubuh.append(stmt)
            while self.cocok('TITIK_KOMA'):
                self.maju()
        self.harapkan('KURAWAL_TUTUP')

        return StatementUntukC(
            inisialisasi=inisialisasi,
            kondisi=kondisi,
            langkah=langkah,
            tubuh=tubuh
        )

    def parse_balik(self) -> StatementBalik:
        """Parsing: balik ekspresi;"""
        self.harapkan('BALIK')
        if self.cocok('TITIK_KOMA', 'KURAWAL_TUTUP', 'EOF'):
            return StatementBalik()
        nilai = self.parse_ekspresi()
        return StatementBalik(nilai=nilai)

    def parse_cetak(self) -> StatementCetak:
        """Parsing: tampilkan(ekspresi, ...);"""
        self.maju()  # skip 'tampilkan' atau 'cetak'
        self.harapkan('KURUNG_BUKA')

        ekspresi = []
        while not self.cocok('KURUNG_TUTUP', 'EOF'):
            ekspresi.append(self.parse_ekspresi())
            if self.cocok('KOMA'):
                self.maju()

        self.harapkan('KURUNG_TUTUP')
        return StatementCetak(ekspresi=ekspresi)

    # ─── EXPRESSIONS ────────────────────────────────────────
    def parse_ekspresi(self) -> SimpulAST:
        return self.parse_ekspresi_atau()

    def parse_ekspresi_atau(self) -> SimpulAST:
        kiri = self.parse_ekspresi_dan()
        while self.cocok('ATAU'):
            self.maju()
            kanan = self.parse_ekspresi_dan()
            kiri = EkspresiDua(kiri=kiri, operator='atau', kanan=kanan)
        return kiri

    def parse_ekspresi_dan(self) -> SimpulAST:
        kiri = self.parse_ekspresi_bukan()
        while self.cocok('DAN'):
            self.maju()
            kanan = self.parse_ekspresi_bukan()
            kiri = EkspresiDua(kiri=kiri, operator='dan', kanan=kanan)
        return kiri

    def parse_ekspresi_bukan(self) -> SimpulAST:
        if self.cocok('BUKAN'):
            self.maju()
            operan = self.parse_ekspresi_bandingan()
            return EkspresiSatu(operator='bukan', operan=operan)
        return self.parse_ekspresi_bandingan()

    def parse_ekspresi_bandingan(self) -> SimpulAST:
        kiri = self.parse_ekspresi_tambah()
        while self.cocok('SAMA_DENGAN', 'TIDAK_SAMA', 'LEBIH_KECIL', 'LEBIH_BESAR',
                          'KECIL_SAMA', 'BESAR_SAMA'):
            op_tok = self.maju()
            op_map = {
                'SAMA_DENGAN': '==', 'TIDAK_SAMA': '!=',
                'LEBIH_KECIL': '<', 'LEBIH_BESAR': '>',
                'KECIL_SAMA': '<=', 'BESAR_SAMA': '>='
            }
            op = op_map[op_tok.tipe]
            kanan = self.parse_ekspresi_tambah()
            kiri = EkspresiDua(kiri=kiri, operator=op, kanan=kanan)
        return kiri

    def parse_ekspresi_tambah(self) -> SimpulAST:
        kiri = self.parse_ekspresi_kali()
        while self.cocok('TAMBAH', 'KURANG'):
            op = self.maju().nilai
            kanan = self.parse_ekspresi_kali()
            kiri = EkspresiDua(kiri=kiri, operator=op, kanan=kanan)
        return kiri

    def parse_ekspresi_kali(self) -> SimpulAST:
        kiri = self.parse_ekspresi_pangkat()
        while self.cocok('KALI', 'BAGI', 'SISA_BAGI'):
            op = self.maju().nilai
            kanan = self.parse_ekspresi_pangkat()
            kiri = EkspresiDua(kiri=kiri, operator=op, kanan=kanan)
        return kiri

    def parse_ekspresi_pangkat(self) -> SimpulAST:
        kiri = self.parse_ekspresi_unary()
        if self.cocok('PANGKAT'):
            op = self.maju().nilai
            kanan = self.parse_ekspresi_pangkat()
            return EkspresiDua(kiri=kiri, operator=op, kanan=kanan)
        return kiri

    def parse_ekspresi_unary(self) -> SimpulAST:
        if self.cocok('KURANG'):
            self.maju()
            operan = self.parse_ekspresi_primer()
            return EkspresiSatu(operator='-', operan=operan)
        if self.cocok('TAMBAH'):
            self.maju()
            return self.parse_ekspresi_primer()
        return self.parse_ekspresi_primer()

    def parse_ekspresi_primer(self) -> SimpulAST:
        tok = self.token_sekarang()

        if tok.tipe == 'NOMER':
            self.maju()
            return LiteralNomer(int(tok.nilai))

        if tok.tipe == 'DESIMAL':
            self.maju()
            return LiteralNomer(float(tok.nilai))

        if tok.tipe in ('TULISAN_GANDA', 'TULISAN_TUNGGAL', 'TULISAN_BANYAK',
                        'FSTRING_GANDA', 'FSTRING_TUNGGAL',
                        'RAW_STRING_GANDA', 'RAW_STRING_TUNGGAL'):
            self.maju()
            return LiteralTulisan(tok.nilai)

        if tok.tipe == 'BENAR':
            self.maju()
            return LiteralBool(True)

        if tok.tipe == 'SALAH':
            self.maju()
            return LiteralBool(False)

        if tok.tipe == 'KOSONG':
            self.maju()
            return LiteralKosong()

        if tok.tipe == 'KURUNG_BUKA':
            self.maju()
            eksp = self.parse_ekspresi()
            self.harapkan('KURUNG_TUTUP')
            return eksp

        if tok.tipe == 'SIKU_BUKA':
            return self.parse_daftar_literal()

        if tok.tipe in ('TAMPILKAN', 'CETAK'):
            return self.parse_cetak_eksp()

        if tok.tipe == 'PENGENAL':
            return self.parse_pengenal_eksp()

        raise KesalahanParser(
            f"Token tidak dikenal '{tok.nilai}' (tipe: {tok.tipe})",
            tok.baris, tok.kolom
        )

    def parse_daftar_literal(self) -> EkspresiDaftar:
        self.harapkan('SIKU_BUKA')
        elemen = []
        while not self.cocok('SIKU_TUTUP', 'EOF'):
            elemen.append(self.parse_ekspresi())
            if self.cocok('KOMA'):
                self.maju()
        self.harapkan('SIKU_TUTUP')
        return EkspresiDaftar(elemen=elemen)

    def parse_cetak_eksp(self) -> StatementCetak:
        self.maju()
        self.harapkan('KURUNG_BUKA')
        ekspresi = []
        while not self.cocok('KURUNG_TUTUP', 'EOF'):
            ekspresi.append(self.parse_ekspresi())
            if self.cocok('KOMA'):
                self.maju()
        self.harapkan('KURUNG_TUTUP')
        return StatementCetak(ekspresi=ekspresi)

    def parse_pengenal_eksp(self) -> SimpulAST:
        tok = self.maju()
        nama = tok.nilai

        # Panggilan fungsi
        if self.cocok('KURUNG_BUKA'):
            self.maju()
            argumen = []
            while not self.cocok('KURUNG_TUTUP', 'EOF'):
                argumen.append(self.parse_ekspresi())
                if self.cocok('KOMA'):
                    self.maju()
            self.harapkan('KURUNG_TUTUP')
            node = PanggilFungsi(nama=nama, argumen=argumen)
        else:
            node = Pengenal(nama=nama)

        # Akses indeks
        while self.cocok('SIKU_BUKA'):
            self.maju()
            indeks = self.parse_ekspresi()
            self.harapkan('SIKU_TUTUP')
            node = AksesIndeks(objek=node, indeks=indeks)

        return node

    # ─── UTILITIES ──────────────────────────────────────────
    def ada_kesalahan(self) -> bool:
        return len(self.kesalahan) > 0

    def tampilkan_kesalahan(self):
        print("\n[KESALAHAN PARSER]")
        for err in self.kesalahan:
            print(f"  ✗ {err}")

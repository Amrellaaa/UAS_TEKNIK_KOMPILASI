"""
=============================================================
  KOMPILER MINI BASO BENGKULU
  Modul: SEMANTIC ANALYSIS (Analisis Semantik)
  Memeriksa AST untuk kesalahan semantik:
  - Tipe data check
  - Variabel sudah dideklarasi/belum
  - Fungsi ada/tidak
=============================================================
"""

from typing import Dict, List, Optional, Any
from ast_nodes import *


class TabelSimbol:
    """Struktur untuk menyimpan info variabel dan fungsi"""

    def __init__(self, induk=None):
        self.simbol: Dict[str, Dict] = {}
        self.induk: Optional['TabelSimbol'] = induk

    def setel(self, nama: str, jenis: str, nilai: Any = None):
        self.simbol[nama] = {'jenis': jenis, 'nilai': nilai}

    def cari(self, nama: str) -> Optional[Dict]:
        if nama in self.simbol:
            return self.simbol[nama]
        if self.induk:
            return self.induk.cari(nama)
        return None

    def __repr__(self):
        return f"TabelSimbol({list(self.simbol.keys())})"


class AnaliseSemantik:
    # Fungsi bawaan yang selalu ada
    FUNGSI_BAWAAN = {
        'print', 'tampilkan', 'cetak', 'panjang', 'len', 'jenis',
        'rentang', 'range', 'min', 'max', 'abs', 'sum', 'sorted',
    }

    def __init__(self, ast: Program):
        self.ast = ast
        self.kesalahan: List[str] = []
        self.peringatan: List[str] = []
        self.tabel_global = TabelSimbol()
        self.tabel_sekarang = self.tabel_global
        self.dalam_fungsi = False
        self.dalam_loop = False
        self.fungsi_sekarang: Optional[str] = None

        for nama_bawaan in self.FUNGSI_BAWAAN:
            self.tabel_global.setel(nama_bawaan, 'fungsi_bawaan', None)

    def analisis(self):
        """Mulai analisis semantik"""
        self._analisis_program(self.ast)
        return not self.ada_kesalahan()

    def _analisis_program(self, node: Program):
        for stmt in node.isi:
            self._analisis_stmt(stmt)

    def _analisis_stmt(self, node: SimpulAST):
        if isinstance(node, StatementIsian):
            self._analisis_isian(node)
        elif isinstance(node, DeklarasiFungsi):
            self._analisis_fungsi(node)
        elif isinstance(node, StatementKalau):
            self._analisis_kalau(node)
        elif isinstance(node, StatementSelagi):
            self._analisis_selagi(node)
        elif isinstance(node, StatementUntuk):
            self._analisis_untuk(node)
        elif isinstance(node, StatementUntukC):
            self._analisis_untuk_c(node)
        elif isinstance(node, StatementBalik):
            self._analisis_balik(node)
        elif isinstance(node, StatementCetak):
            self._analisis_cetak(node)
        elif isinstance(node, StatementEkspresi):
            self._analisis_eksp(node.ekspresi)
        elif isinstance(node, (StatementBerhenti, StatementLanjut)):
            if not self.dalam_loop:
                self._tambah_kesalahan(
                    f"'{'berhenti' if isinstance(node, StatementBerhenti) else 'lanjut'}' "
                    f"hanya bisa dipakai dalam loop"
                )

    def _analisis_isian(self, node: StatementIsian):
        jenis_nilai = self._analisis_eksp(node.nilai)

        if node.jenis_data:
            jenis_diharapkan = self._map_jenis(node.jenis_data)
            if jenis_nilai and jenis_nilai != jenis_diharapkan and jenis_nilai != 'tidak_dikenal':
                self._tambah_kesalahan(
                    f"Jenis data tidak cocok: '{node.nama}' diharapkan '{jenis_diharapkan}', "
                    f"tapi dapat '{jenis_nilai}'"
                )

        jenis_simbol = self._map_jenis(node.jenis_data) if node.jenis_data else (jenis_nilai or 'tidak_dikenal')
        self.tabel_sekarang.setel(node.nama, jenis_simbol)

    def _analisis_fungsi(self, node: DeklarasiFungsi):
        if self.tabel_global.simbol.get(node.nama):
            self._tambah_kesalahan(f"Fungsi '{node.nama}' sudah ado")

        self.tabel_global.setel(node.nama, 'fungsi', {'parameter': node.parameter})

        tabel_lama = self.tabel_sekarang
        dalam_fungsi_lama = self.dalam_fungsi
        fungsi_lama = self.fungsi_sekarang

        self.tabel_sekarang = TabelSimbol(induk=tabel_lama)
        self.dalam_fungsi = True
        self.fungsi_sekarang = node.nama

        for param in node.parameter:
            self.tabel_sekarang.setel(param, 'tidak_dikenal')

        for stmt in node.tubuh:
            self._analisis_stmt(stmt)

        self.tabel_sekarang = tabel_lama
        self.dalam_fungsi = dalam_fungsi_lama
        self.fungsi_sekarang = fungsi_lama

    def _analisis_kalau(self, node: StatementKalau):
        self._analisis_eksp(node.kondisi)

        tabel_lama = self.tabel_sekarang
        self.tabel_sekarang = TabelSimbol(induk=tabel_lama)
        for stmt in node.tubuh_benar:
            self._analisis_stmt(stmt)
        self.tabel_sekarang = tabel_lama

        for cond, body in node.kalau_lain:
            self._analisis_eksp(cond)
            tabel_lama = self.tabel_sekarang
            self.tabel_sekarang = TabelSimbol(induk=tabel_lama)
            for stmt in body:
                self._analisis_stmt(stmt)
            self.tabel_sekarang = tabel_lama

        if node.tubuh_lain:
            tabel_lama = self.tabel_sekarang
            self.tabel_sekarang = TabelSimbol(induk=tabel_lama)
            for stmt in node.tubuh_lain:
                self._analisis_stmt(stmt)
            self.tabel_sekarang = tabel_lama

    def _analisis_selagi(self, node: StatementSelagi):
        self._analisis_eksp(node.kondisi)
        loop_lama = self.dalam_loop
        self.dalam_loop = True

        tabel_lama = self.tabel_sekarang
        self.tabel_sekarang = TabelSimbol(induk=tabel_lama)
        for stmt in node.tubuh:
            self._analisis_stmt(stmt)
        self.tabel_sekarang = tabel_lama
        self.dalam_loop = loop_lama

    def _analisis_untuk(self, node: StatementUntuk):
        self._analisis_eksp(node.iterabel)
        loop_lama = self.dalam_loop
        self.dalam_loop = True

        tabel_lama = self.tabel_sekarang
        self.tabel_sekarang = TabelSimbol(induk=tabel_lama)
        self.tabel_sekarang.setel(node.pengenal, 'tidak_dikenal')
        for stmt in node.tubuh:
            self._analisis_stmt(stmt)
        self.tabel_sekarang = tabel_lama
        self.dalam_loop = loop_lama

    def _analisis_untuk_c(self, node: StatementUntukC):
        loop_lama = self.dalam_loop
        self.dalam_loop = True

        tabel_lama = self.tabel_sekarang
        self.tabel_sekarang = TabelSimbol(induk=tabel_lama)

        if node.inisialisasi:
            self._analisis_stmt(node.inisialisasi)
        self._analisis_eksp(node.kondisi)
        if node.langkah:
            self._analisis_stmt(node.langkah)
        for stmt in node.tubuh:
            self._analisis_stmt(stmt)

        self.tabel_sekarang = tabel_lama
        self.dalam_loop = loop_lama

    def _analisis_balik(self, node: StatementBalik):
        if not self.dalam_fungsi:
            self._tambah_kesalahan("'balik' hanya bisa dipakai dalam fungsi")
        if node.nilai:
            self._analisis_eksp(node.nilai)

    def _analisis_cetak(self, node: StatementCetak):
        for eksp in node.ekspresi:
            self._analisis_eksp(eksp)

    def _analisis_eksp(self, node: SimpulAST) -> Optional[str]:
        if isinstance(node, LiteralNomer):
            return 'desimal' if isinstance(node.nilai, float) else 'angko'

        if isinstance(node, LiteralTulisan):
            return 'tulisan'

        if isinstance(node, LiteralBool):
            return 'bool'

        if isinstance(node, LiteralKosong):
            return 'kosong'

        if isinstance(node, Pengenal):
            info = self.tabel_sekarang.cari(node.nama)
            if info is None:
                self._tambah_kesalahan(f"Variabel '{node.nama}' belum dideklarasi")
                return 'tidak_dikenal'
            return info['jenis']

        if isinstance(node, EkspresiDua):
            jenis_k = self._analisis_eksp(node.kiri)
            jenis_t = self._analisis_eksp(node.kanan)

            op = node.operator
            if op in ('==', '!=', '<', '>', '<=', '>=', 'dan', 'atau'):
                return 'bool'

            if op in ('+', '-', '*', '/', '%', '**'):
                if jenis_k == 'tulisan' and jenis_t == 'tulisan' and op == '+':
                    return 'tulisan'
                if jenis_k in ('angko', 'desimal') and jenis_t in ('angko', 'desimal'):
                    return 'desimal' if (jenis_k == 'desimal' or jenis_t == 'desimal') else 'angko'
                if jenis_k != 'tidak_dikenal' and jenis_t != 'tidak_dikenal':
                    self._tambah_kesalahan(
                        f"Operasi '{op}' tidak bisa antara '{jenis_k}' dan '{jenis_t}'"
                    )
            return 'tidak_dikenal'

        if isinstance(node, EkspresiSatu):
            jenis = self._analisis_eksp(node.operan)
            if node.operator == 'bukan':
                return 'bool'
            return jenis

        if isinstance(node, PanggilFungsi):
            info = self.tabel_global.cari(node.nama)
            if info is None:
                self._tambah_kesalahan(f"Fungsi '{node.nama}' belum dideklarasi")
                return 'tidak_dikenal'

            if info['jenis'] == 'fungsi_bawaan':
                for arg in node.argumen:
                    self._analisis_eksp(arg)
                return 'tidak_dikenal'

            if info['jenis'] != 'fungsi':
                self._tambah_kesalahan(f"'{node.nama}' bukan fungsi")
                return 'tidak_dikenal'

            params = info['nilai']['parameter'] if info['nilai'] else []
            if len(node.argumen) != len(params):
                self._tambah_kesalahan(
                    f"Fungsi '{node.nama}' butuh {len(params)} argumen, "
                    f"tapi dapat {len(node.argumen)}"
                )

            for arg in node.argumen:
                self._analisis_eksp(arg)
            return 'tidak_dikenal'

        if isinstance(node, EkspresiDaftar):
            for el in node.elemen:
                self._analisis_eksp(el)
            return 'daftar'

        if isinstance(node, AksesIndeks):
            self._analisis_eksp(node.objek)
            self._analisis_eksp(node.indeks)
            return 'tidak_dikenal'

        if isinstance(node, StatementCetak):
            self._analisis_cetak(node)
            return 'kosong'

        return 'tidak_dikenal'

    def _map_jenis(self, jenis_token: Optional[str]) -> str:
        peta = {
            'JENIS_INT': 'angko',
            'JENIS_STR': 'tulisan',
            'JENIS_FLOAT': 'desimal',
            'JENIS_BOOL': 'bool',
            'DAFTAR': 'daftar',
        }
        return peta.get(jenis_token, 'tidak_dikenal')

    def _tambah_kesalahan(self, pesan: str):
        self.kesalahan.append(pesan)

    def ada_kesalahan(self) -> bool:
        return len(self.kesalahan) > 0

    def tampilkan_hasil(self):
        print("\n" + "="*60)
        print("  HASIL ANALISIS SEMANTIK")
        print("="*60)
        print("\n  TABEL SIMBOL GLOBAL:")
        print(f"  {'NAMA':<20} {'JENIS':<15}")
        print("  " + "-"*35)
        for nama, info in self.tabel_global.simbol.items():
            print(f"  {nama:<20} {info['jenis']:<15}")

        if self.kesalahan:
            print(f"\n  Ado {len(self.kesalahan)} kesalahan semantik:")
            for err in self.kesalahan:
                print(f"  ✗ {err}")
        else:
            print("\n  ✓ Tidak ado kesalahan semantik!")

        if self.peringatan:
            print(f"\n  Peringatan ({len(self.peringatan)}):")
            for warn in self.peringatan:
                print(f"  ⚠ {warn}")
        print("="*60)

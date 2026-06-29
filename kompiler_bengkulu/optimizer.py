"""
=============================================================
  KOMPILER MINI BASO BENGKULU
  Modul: CODE OPTIMIZATION (Optimasi Kode)
  Optimasi AST sebelum code generation:
  - Constant Folding: 2 + 3 → 5
  - Dead Code Elimination
  - Constant Propagation
=============================================================
"""

from typing import List, Dict, Any, Optional
from ast_nodes import *


class Optimizer:
    def __init__(self, ast: Program):
        self.ast = ast
        self.catatan: List[str] = []
        self.hitungan_optimasi = 0

    def optimasi(self) -> Program:
        """Jalankan semuo optimasi"""
        print("\n" + "="*60)
        print("  OPTIMASI KODE")
        print("="*60)
        program_baru = Program()
        for stmt in self.ast.isi:
            opt_stmt = self._opt_stmt(stmt)
            if opt_stmt is not None:
                program_baru.isi.append(opt_stmt)

        print(f"  Total optimasi: {self.hitungan_optimasi} transformasi")
        if self.catatan:
            print("\n  Catatan Optimasi:")
            for c in self.catatan:
                print(f"  ✓ {c}")
        else:
            print("  (tidak ado optimasi yang diterapkan)")
        print("="*60)
        return program_baru

    def _opt_stmt(self, node: SimpulAST) -> Optional[SimpulAST]:
        if isinstance(node, StatementIsian):
            return StatementIsian(
                nama=node.nama,
                nilai=self._opt_eksp(node.nilai),
                jenis_data=node.jenis_data
            )

        if isinstance(node, DeklarasiFungsi):
            tubuh_baru = [s for s in (self._opt_stmt(s) for s in node.tubuh) if s is not None]
            return DeklarasiFungsi(
                nama=node.nama,
                parameter=node.parameter,
                tubuh=tubuh_baru,
                jenis_balik=node.jenis_balik
            )

        if isinstance(node, StatementKalau):
            kondisi_opt = self._opt_eksp(node.kondisi)
            # Dead code elimination: kalau (benar) selalu dijalankan
            if isinstance(kondisi_opt, LiteralBool):
                if kondisi_opt.nilai:
                    self._catat("Dead code elimination: blok 'lain' dihapus (kondisi selalu benar)")
                    tubuh_baru = [s for s in (self._opt_stmt(s) for s in node.tubuh_benar) if s is not None]
                    return Program(isi=tubuh_baru)
                else:
                    self._catat("Dead code elimination: blok 'kalau' dihapus (kondisi selalu salah)")
                    if node.tubuh_lain:
                        tubuh_baru = [s for s in (self._opt_stmt(s) for s in node.tubuh_lain) if s is not None]
                        return Program(isi=tubuh_baru)
                    return None

            tubuh_benar_opt = [s for s in (self._opt_stmt(s) for s in node.tubuh_benar) if s is not None]
            kalau_lain_opt = []
            for cond, body in node.kalau_lain:
                body_opt = [s for s in (self._opt_stmt(s) for s in body) if s is not None]
                kalau_lain_opt.append((self._opt_eksp(cond), body_opt))
            lain_opt = [s for s in (self._opt_stmt(s) for s in node.tubuh_lain) if s is not None]

            return StatementKalau(
                kondisi=kondisi_opt,
                tubuh_benar=tubuh_benar_opt,
                kalau_lain=kalau_lain_opt,
                tubuh_lain=lain_opt
            )

        if isinstance(node, StatementSelagi):
            kondisi_opt = self._opt_eksp(node.kondisi)
            if isinstance(kondisi_opt, LiteralBool) and not kondisi_opt.nilai:
                self._catat("Dead code elimination: loop 'selagi' dihapus (kondisi selalu salah)")
                return None
            tubuh_opt = [s for s in (self._opt_stmt(s) for s in node.tubuh) if s is not None]
            return StatementSelagi(kondisi=kondisi_opt, tubuh=tubuh_opt)

        if isinstance(node, StatementUntuk):
            iter_opt = self._opt_eksp(node.iterabel)
            tubuh_opt = [s for s in (self._opt_stmt(s) for s in node.tubuh) if s is not None]
            return StatementUntuk(pengenal=node.pengenal, iterabel=iter_opt, tubuh=tubuh_opt)

        if isinstance(node, StatementUntukC):
            inisialisasi_opt = self._opt_stmt(node.inisialisasi) if node.inisialisasi else None
            kondisi_opt = self._opt_eksp(node.kondisi)
            langkah_opt = self._opt_stmt(node.langkah) if node.langkah else None
            tubuh_opt = [s for s in (self._opt_stmt(s) for s in node.tubuh) if s is not None]
            return StatementUntukC(
                inisialisasi=inisialisasi_opt, kondisi=kondisi_opt,
                langkah=langkah_opt, tubuh=tubuh_opt
            )

        if isinstance(node, StatementBalik):
            nilai_opt = self._opt_eksp(node.nilai) if node.nilai else None
            return StatementBalik(nilai=nilai_opt)

        if isinstance(node, StatementCetak):
            eksp_opt = [self._opt_eksp(e) for e in node.ekspresi]
            return StatementCetak(ekspresi=eksp_opt)

        if isinstance(node, StatementEkspresi):
            return StatementEkspresi(ekspresi=self._opt_eksp(node.ekspresi))

        return node

    def _opt_eksp(self, node: SimpulAST) -> SimpulAST:
        if not isinstance(node, EkspresiDua):
            if isinstance(node, EkspresiSatu):
                operan_opt = self._opt_eksp(node.operan)
                if node.operator == '-' and isinstance(operan_opt, LiteralNomer):
                    self._catat(f"Constant folding: -{operan_opt.nilai} → {-operan_opt.nilai}")
                    return LiteralNomer(-operan_opt.nilai)
                if node.operator == 'bukan' and isinstance(operan_opt, LiteralBool):
                    self._catat(f"Constant folding: bukan {operan_opt.nilai} → {not operan_opt.nilai}")
                    return LiteralBool(not operan_opt.nilai)
                return EkspresiSatu(operator=node.operator, operan=operan_opt)

            if isinstance(node, PanggilFungsi):
                argumen_opt = [self._opt_eksp(a) for a in node.argumen]
                return PanggilFungsi(nama=node.nama, argumen=argumen_opt)

            if isinstance(node, EkspresiDaftar):
                elemen_opt = [self._opt_eksp(e) for e in node.elemen]
                return EkspresiDaftar(elemen=elemen_opt)

            if isinstance(node, AksesIndeks):
                return AksesIndeks(
                    objek=self._opt_eksp(node.objek),
                    indeks=self._opt_eksp(node.indeks)
                )

            return node

        # ─ EkspresiDua ───────────────────────────────────────
        kiri = self._opt_eksp(node.kiri)
        kanan = self._opt_eksp(node.kanan)

        # Constant Folding — dua literal nomer
        if isinstance(kiri, LiteralNomer) and isinstance(kanan, LiteralNomer):
            hasil = self._hitung(kiri.nilai, node.operator, kanan.nilai)
            if hasil is not None:
                self._catat(
                    f"Constant folding: {kiri.nilai} {node.operator} {kanan.nilai} → {hasil}"
                )
                if isinstance(hasil, bool):
                    return LiteralBool(hasil)
                return LiteralNomer(hasil)

        # Constant Folding — dua literal tulisan (concatenation)
        if (isinstance(kiri, LiteralTulisan) and isinstance(kanan, LiteralTulisan)
                and node.operator == '+'):
            gabung = kiri.nilai[:-1] + kanan.nilai[1:]
            self._catat("Constant folding: gabungan string")
            return LiteralTulisan(f'"{gabung}"')

        # Identity & Annihilation Laws
        if node.operator == '+':
            if isinstance(kanan, LiteralNomer) and kanan.nilai == 0:
                self._catat("Optimasi: X + 0 → X")
                return kiri
            if isinstance(kiri, LiteralNomer) and kiri.nilai == 0:
                self._catat("Optimasi: 0 + X → X")
                return kanan

        if node.operator == '-':
            if isinstance(kanan, LiteralNomer) and kanan.nilai == 0:
                self._catat("Optimasi: X - 0 → X")
                return kiri

        if node.operator == '*':
            if isinstance(kanan, LiteralNomer) and kanan.nilai == 1:
                self._catat("Optimasi: X * 1 → X")
                return kiri
            if isinstance(kiri, LiteralNomer) and kiri.nilai == 1:
                self._catat("Optimasi: 1 * X → X")
                return kanan
            if (isinstance(kanan, LiteralNomer) and kanan.nilai == 0 or
                    isinstance(kiri, LiteralNomer) and kiri.nilai == 0):
                self._catat("Optimasi: X * 0 → 0")
                return LiteralNomer(0)

        if node.operator == '/':
            if isinstance(kanan, LiteralNomer) and kanan.nilai == 1:
                self._catat("Optimasi: X / 1 → X")
                return kiri

        return EkspresiDua(kiri=kiri, operator=node.operator, kanan=kanan)

    def _hitung(self, kiri, op, kanan):
        try:
            ops = {
                '+': lambda a, b: a + b,
                '-': lambda a, b: a - b,
                '*': lambda a, b: a * b,
                '/': lambda a, b: a / b if b != 0 else None,
                '%': lambda a, b: a % b,
                '**': lambda a, b: a ** b,
                '==': lambda a, b: a == b,
                '!=': lambda a, b: a != b,
                '<': lambda a, b: a < b,
                '>': lambda a, b: a > b,
                '<=': lambda a, b: a <= b,
                '>=': lambda a, b: a >= b,
            }
            if op in ops:
                return ops[op](kiri, kanan)
        except Exception:
            pass
        return None

    def _catat(self, pesan: str):
        self.catatan.append(pesan)
        self.hitungan_optimasi += 1

"""
=============================================================
  KOMPILER MINI BASO BENGKULU
  Modul: CODE GENERATION (Generasi Kode)
  Ngubah AST jadi kode Python yang bisa dijalankan
=============================================================
"""

from typing import List
from ast_nodes import *


class GeneratorKode:
    def __init__(self, ast: Program):
        self.ast = ast
        self.kode_hasil: List[str] = []
        self.level_inden = 0
        self.kesalahan: List[str] = []

    def generate(self) -> str:
        """Menghasilkan kode Python dari AST"""
        self.kode_hasil.append("# ====================================================")
        self.kode_hasil.append("# Kode dihasilkan oleh Kompiler Mini Baso Bengkulu")
        self.kode_hasil.append("# ====================================================")
        self.kode_hasil.append("")

        for stmt in self.ast.isi:
            kode = self._gen_stmt(stmt)
            if kode:
                self.kode_hasil.append(kode)

        return "\n".join(self.kode_hasil)

    def _inden(self) -> str:
        return "    " * self.level_inden

    def _gen_stmt(self, node: SimpulAST) -> str:
        if isinstance(node, StatementIsian):
            return self._gen_isian(node)
        if isinstance(node, DeklarasiFungsi):
            return self._gen_fungsi(node)
        if isinstance(node, StatementKalau):
            return self._gen_kalau(node)
        if isinstance(node, StatementSelagi):
            return self._gen_selagi(node)
        if isinstance(node, StatementUntuk):
            return self._gen_untuk(node)
        if isinstance(node, StatementUntukC):
            return self._gen_untuk_c(node)
        if isinstance(node, StatementBalik):
            return self._gen_balik(node)
        if isinstance(node, StatementCetak):
            return self._gen_cetak(node)
        if isinstance(node, StatementBerhenti):
            return f"{self._inden()}break"
        if isinstance(node, StatementLanjut):
            return f"{self._inden()}continue"
        if isinstance(node, StatementEkspresi):
            return f"{self._inden()}{self._gen_eksp(node.ekspresi)}"
        if isinstance(node, Program):
            lines = []
            for s in node.isi:
                lines.append(self._gen_stmt(s))
            return "\n".join(lines)
        return f"{self._inden()}# [SIMPUL TIDAK DIKENAL: {type(node).__name__}]"

    def _gen_isian(self, node: StatementIsian) -> str:
        nilai = self._gen_eksp(node.nilai)
        return f"{self._inden()}{node.nama} = {nilai}"

    def _gen_fungsi(self, node: DeklarasiFungsi) -> str:
        params = ", ".join(node.parameter)
        baris = [f"{self._inden()}def {node.nama}({params}):"]

        self.level_inden += 1
        if node.tubuh:
            for stmt in node.tubuh:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1

        return "\n".join(baris)

    def _gen_kalau(self, node: StatementKalau) -> str:
        kondisi = self._gen_eksp(node.kondisi)
        baris = [f"{self._inden()}if {kondisi}:"]

        self.level_inden += 1
        if node.tubuh_benar:
            for stmt in node.tubuh_benar:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1

        for cond, body in node.kalau_lain:
            cond_str = self._gen_eksp(cond)
            baris.append(f"{self._inden()}elif {cond_str}:")
            self.level_inden += 1
            for stmt in body:
                baris.append(self._gen_stmt(stmt))
            if not body:
                baris.append(f"{self._inden()}pass")
            self.level_inden -= 1

        if node.tubuh_lain:
            baris.append(f"{self._inden()}else:")
            self.level_inden += 1
            for stmt in node.tubuh_lain:
                baris.append(self._gen_stmt(stmt))
            self.level_inden -= 1

        return "\n".join(baris)

    def _gen_selagi(self, node: StatementSelagi) -> str:
        kondisi = self._gen_eksp(node.kondisi)
        baris = [f"{self._inden()}while {kondisi}:"]
        self.level_inden += 1
        if node.tubuh:
            for stmt in node.tubuh:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1
        return "\n".join(baris)

    def _gen_untuk(self, node: StatementUntuk) -> str:
        iter_str = self._gen_eksp(node.iterabel)
        baris = [f"{self._inden()}for {node.pengenal} in {iter_str}:"]
        self.level_inden += 1
        if node.tubuh:
            for stmt in node.tubuh:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")
        self.level_inden -= 1
        return "\n".join(baris)

    def _gen_untuk_c(self, node: StatementUntukC) -> str:
        """Terjemahkan untuk gaya-C jadi while Python"""
        baris = []

        if node.inisialisasi:
            baris.append(self._gen_stmt(node.inisialisasi))

        kondisi = self._gen_eksp(node.kondisi)
        baris.append(f"{self._inden()}while {kondisi}:")

        self.level_inden += 1
        if node.tubuh:
            for stmt in node.tubuh:
                baris.append(self._gen_stmt(stmt))
        else:
            baris.append(f"{self._inden()}pass")

        if node.langkah:
            baris.append(self._gen_stmt(node.langkah))
        self.level_inden -= 1

        return "\n".join(baris)

    def _gen_balik(self, node: StatementBalik) -> str:
        if node.nilai:
            return f"{self._inden()}return {self._gen_eksp(node.nilai)}"
        return f"{self._inden()}return"

    def _gen_cetak(self, node: StatementCetak) -> str:
        eksp_strs = ", ".join(self._gen_eksp(e) for e in node.ekspresi)
        return f"{self._inden()}print({eksp_strs})"

    def _gen_eksp(self, node: SimpulAST) -> str:
        if isinstance(node, LiteralNomer):
            return str(node.nilai)

        if isinstance(node, LiteralTulisan):
            return node.nilai

        if isinstance(node, LiteralBool):
            return "True" if node.nilai else "False"

        if isinstance(node, LiteralKosong):
            return "None"

        if isinstance(node, Pengenal):
            return node.nama

        if isinstance(node, EkspresiDua):
            kiri = self._gen_eksp(node.kiri)
            kanan = self._gen_eksp(node.kanan)

            # Map operator Bengkulu → Python
            op_map = {
                'dan': 'and',
                'atau': 'or',
                '==': '==', '!=': '!=',
                '<': '<', '>': '>',
                '<=': '<=', '>=': '>=',
                '+': '+', '-': '-',
                '*': '*', '/': '/',
                '%': '%', '**': '**',
            }
            op_py = op_map.get(node.operator, node.operator)
            return f"({kiri} {op_py} {kanan})"

        if isinstance(node, EkspresiSatu):
            operan = self._gen_eksp(node.operan)
            op_map = {
                '-': '-',
                '+': '+',
                'bukan': 'not ',
            }
            op_py = op_map.get(node.operator, node.operator)
            return f"({op_py}{operan})"

        if isinstance(node, PanggilFungsi):
            args = ", ".join(self._gen_eksp(a) for a in node.argumen)
            return f"{node.nama}({args})"

        if isinstance(node, EkspresiDaftar):
            els = ", ".join(self._gen_eksp(e) for e in node.elemen)
            return f"[{els}]"

        if isinstance(node, AksesIndeks):
            obj = self._gen_eksp(node.objek)
            idx = self._gen_eksp(node.indeks)
            return f"{obj}[{idx}]"

        if isinstance(node, StatementCetak):
            return self._gen_cetak(node)

        return f"# [EKSPRESI TIDAK DIKENAL: {type(node).__name__}]"

    def tampilkan_kode(self):
        print("\n" + "="*60)
        print("  HASIL GENERASI KODE PYTHON")
        print("="*60)
        kode = self.generate()
        for i, baris in enumerate(kode.split('\n'), 1):
            print(f"  {i:3} | {baris}")
        print("="*60)
        return kode

    def ada_kesalahan(self) -> bool:
        return len(self.kesalahan) > 0

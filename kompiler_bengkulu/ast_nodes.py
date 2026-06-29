"""
=============================================================
  KOMPILER MINI BASO BENGKULU
  Modul: AST NODES (Abstract Syntax Tree)
  Membangun struktur pohon sintaksis abstrak
=============================================================
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any


# ─── BASE NODE ───────────────────────────────────────────────
class SimpulAST:
    """Kelas induk untuk semuo simpul AST"""
    def tampilkan(self, inden=0) -> str:
        raise NotImplementedError


# ─── PROGRAM ─────────────────────────────────────────────────
@dataclass
class Program(SimpulAST):
    isi: List[SimpulAST] = field(default_factory=list)

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        baris = [f"{sp}Program:"]
        for stmt in self.isi:
            baris.append(stmt.tampilkan(inden + 2))
        return "\n".join(baris)


# ─── LITERALS ────────────────────────────────────────────────
@dataclass
class LiteralNomer(SimpulAST):
    nilai: int | float

    def tampilkan(self, inden=0) -> str:
        return f"{' '*inden}LiteralNomer({self.nilai})"


@dataclass
class LiteralTulisan(SimpulAST):
    nilai: str

    def tampilkan(self, inden=0) -> str:
        return f"{' '*inden}LiteralTulisan({self.nilai!r})"


@dataclass
class LiteralBool(SimpulAST):
    nilai: bool

    def tampilkan(self, inden=0) -> str:
        return f"{' '*inden}LiteralBool({'benar' if self.nilai else 'salah'})"


@dataclass
class LiteralKosong(SimpulAST):
    def tampilkan(self, inden=0) -> str:
        return f"{' '*inden}LiteralKosong"


# ─── IDENTIFIER ──────────────────────────────────────────────
@dataclass
class Pengenal(SimpulAST):
    nama: str

    def tampilkan(self, inden=0) -> str:
        return f"{' '*inden}Pengenal({self.nama})"


# ─── EXPRESSIONS ─────────────────────────────────────────────
@dataclass
class EkspresiDua(SimpulAST):
    """Ekspresi dua sisi: kiri operator kanan"""
    kiri: SimpulAST
    operator: str
    kanan: SimpulAST

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiDua({self.operator}):"]
        lines.append(f"{sp}  kiri:")
        lines.append(self.kiri.tampilkan(inden + 4))
        lines.append(f"{sp}  kanan:")
        lines.append(self.kanan.tampilkan(inden + 4))
        return "\n".join(lines)


@dataclass
class EkspresiSatu(SimpulAST):
    """Ekspresi satu sisi: operator operan"""
    operator: str
    operan: SimpulAST

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiSatu({self.operator}):"]
        lines.append(self.operan.tampilkan(inden + 2))
        return "\n".join(lines)


@dataclass
class PanggilFungsi(SimpulAST):
    nama: str
    argumen: List[SimpulAST] = field(default_factory=list)

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}PanggilFungsi({self.nama}):"]
        for arg in self.argumen:
            lines.append(arg.tampilkan(inden + 2))
        return "\n".join(lines)


@dataclass
class AksesIndeks(SimpulAST):
    objek: SimpulAST
    indeks: SimpulAST

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}AksesIndeks:"]
        lines.append(f"{sp}  objek:")
        lines.append(self.objek.tampilkan(inden + 4))
        lines.append(f"{sp}  indeks:")
        lines.append(self.indeks.tampilkan(inden + 4))
        return "\n".join(lines)


@dataclass
class EkspresiDaftar(SimpulAST):
    elemen: List[SimpulAST] = field(default_factory=list)

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}EkspresiDaftar:"]
        for el in self.elemen:
            lines.append(el.tampilkan(inden + 2))
        return "\n".join(lines)


# ─── STATEMENTS ──────────────────────────────────────────────
@dataclass
class StatementIsian(SimpulAST):
    nama: str
    nilai: SimpulAST
    jenis_data: Optional[str] = None

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        jenis_str = f" [{self.jenis_data}]" if self.jenis_data else ""
        lines = [f"{sp}StatementIsian({self.nama}{jenis_str}):"]
        lines.append(self.nilai.tampilkan(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementKalau(SimpulAST):
    kondisi: SimpulAST
    tubuh_benar: List[SimpulAST] = field(default_factory=list)
    kalau_lain: List[tuple] = field(default_factory=list)  # [(kondisi, tubuh)]
    tubuh_lain: List[SimpulAST] = field(default_factory=list)

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementKalau:"]
        lines.append(f"{sp}  kondisi:")
        lines.append(self.kondisi.tampilkan(inden + 4))
        lines.append(f"{sp}  benar:")
        for s in self.tubuh_benar:
            lines.append(s.tampilkan(inden + 4))
        for cond, body in self.kalau_lain:
            lines.append(f"{sp}  kalau_lain:")
            lines.append(cond.tampilkan(inden + 4))
            for s in body:
                lines.append(s.tampilkan(inden + 4))
        if self.tubuh_lain:
            lines.append(f"{sp}  lain:")
            for s in self.tubuh_lain:
                lines.append(s.tampilkan(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementSelagi(SimpulAST):
    kondisi: SimpulAST
    tubuh: List[SimpulAST] = field(default_factory=list)

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementSelagi:"]
        lines.append(f"{sp}  kondisi:")
        lines.append(self.kondisi.tampilkan(inden + 4))
        lines.append(f"{sp}  tubuh:")
        for s in self.tubuh:
            lines.append(s.tampilkan(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementUntuk(SimpulAST):
    pengenal: str
    iterabel: SimpulAST
    tubuh: List[SimpulAST] = field(default_factory=list)

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementUntuk({self.pengenal}):"]
        lines.append(f"{sp}  iterabel:")
        lines.append(self.iterabel.tampilkan(inden + 4))
        lines.append(f"{sp}  tubuh:")
        for s in self.tubuh:
            lines.append(s.tampilkan(inden + 4))
        return "\n".join(lines)


@dataclass
class StatementUntukC(SimpulAST):
    """Gaya C: untuk (init; kondisi; langkah) { ... }"""
    inisialisasi: Optional[SimpulAST]
    kondisi: SimpulAST
    langkah: Optional[SimpulAST]
    tubuh: List[SimpulAST] = field(default_factory=list)

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementUntukC:"]
        if self.inisialisasi:
            lines.append(f"{sp}  inisialisasi:")
            lines.append(self.inisialisasi.tampilkan(inden + 4))
        lines.append(f"{sp}  kondisi:")
        lines.append(self.kondisi.tampilkan(inden + 4))
        if self.langkah:
            lines.append(f"{sp}  langkah:")
            lines.append(self.langkah.tampilkan(inden + 4))
        lines.append(f"{sp}  tubuh:")
        for s in self.tubuh:
            lines.append(s.tampilkan(inden + 4))
        return "\n".join(lines)


@dataclass
class DeklarasiFungsi(SimpulAST):
    nama: str
    parameter: List[str] = field(default_factory=list)
    tubuh: List[SimpulAST] = field(default_factory=list)
    jenis_balik: Optional[str] = None

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        params = ", ".join(self.parameter)
        lines = [f"{sp}DeklarasiFungsi({self.nama})[{params}]:"]
        for s in self.tubuh:
            lines.append(s.tampilkan(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementBalik(SimpulAST):
    nilai: Optional[SimpulAST] = None

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementBalik:"]
        if self.nilai:
            lines.append(self.nilai.tampilkan(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementCetak(SimpulAST):
    ekspresi: List[SimpulAST] = field(default_factory=list)

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementCetak:"]
        for e in self.ekspresi:
            lines.append(e.tampilkan(inden + 2))
        return "\n".join(lines)


@dataclass
class StatementBerhenti(SimpulAST):
    def tampilkan(self, inden=0) -> str:
        return f"{' '*inden}StatementBerhenti"


@dataclass
class StatementLanjut(SimpulAST):
    def tampilkan(self, inden=0) -> str:
        return f"{' '*inden}StatementLanjut"


@dataclass
class StatementEkspresi(SimpulAST):
    ekspresi: SimpulAST

    def tampilkan(self, inden=0) -> str:
        sp = " " * inden
        lines = [f"{sp}StatementEkspresi:"]
        lines.append(self.ekspresi.tampilkan(inden + 2))
        return "\n".join(lines)

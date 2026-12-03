"""Terminal-based appointment and revenue tracker for a small clinic."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


DATA_FILE = Path(__file__).with_name("appointments.json")
SERVICES: dict[str, dict[str, float]] = {
    "Muayene": {"fee": 800.0, "cost": 250.0},
    "Diş Temizliği": {"fee": 1200.0, "cost": 400.0},
    "Kontrol": {"fee": 500.0, "cost": 150.0},
    "Dolgu": {"fee": 1800.0, "cost": 700.0},
}


class ValidationError(ValueError):
    """Raised when appointment input is not valid."""


@dataclass
class Appointment:
    id: int
    customer_name: str
    appointment_date: str  # YYYY-MM-DD
    appointment_time: str  # HH:MM
    service: str
    status: str = "Aktif"

    def __post_init__(self) -> None:
        self.customer_name = self.customer_name.strip()
        self.appointment_date = self.appointment_date.strip()
        self.appointment_time = self.appointment_time.strip()
        self.service = self.service.strip()
        self.status = self.status.strip()
        if not self.customer_name:
            raise ValidationError("Müşteri adı boş bırakılamaz.")
        try:
            date.fromisoformat(self.appointment_date)
            datetime.strptime(self.appointment_time, "%H:%M")
        except ValueError as exc:
            raise ValidationError("Tarih YYYY-AA-GG, saat SS:DD biçiminde olmalı.") from exc
        if self.service not in SERVICES:
            raise ValidationError("Listede olmayan bir hizmet seçildi.")
        if self.status not in {"Aktif", "İptal", "Tamamlandı"}:
            raise ValidationError("Randevu durumu geçersiz.")

    def __str__(self) -> str:
        return (f"#{self.id:<3} {self.appointment_date} {self.appointment_time}  "
                f"{self.customer_name:<22} {self.service:<18} [{self.status}]")


class AppointmentManager:
    """Loads, validates, updates, and persists appointments as JSON."""

    def __init__(self, file_path: Path = DATA_FILE) -> None:
        self.file_path = file_path
        self.appointments: list[Appointment] = []
        self.load()

    def load(self) -> None:
        if not self.file_path.exists():
            self.appointments = []
            self.save()
            return
        try:
            raw: Any = json.loads(self.file_path.read_text(encoding="utf-8"))
            if not isinstance(raw, list):
                raise ValueError("JSON kök verisi liste olmalı.")
            self.appointments = [Appointment(**item) for item in raw]
        except (json.JSONDecodeError, TypeError, KeyError, ValidationError) as exc:
            raise ValueError(f"Randevu dosyası okunamadı: {exc}") from exc

    def save(self) -> None:
        self.file_path.write_text(
            json.dumps([asdict(item) for item in self.appointments], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add(self, customer: str, day: str, time: str, service: str) -> Appointment:
        candidate = Appointment(self.next_id(), customer, day, time, service)
        if any(a.appointment_date == candidate.appointment_date
               and a.appointment_time == candidate.appointment_time and a.status == "Aktif"
               for a in self.appointments):
            raise ValidationError("Aynı gün ve saatte başka bir aktif randevu var.")
        self.appointments.append(candidate)
        self.save()
        return candidate

    def next_id(self) -> int:
        return max((a.id for a in self.appointments), default=0) + 1

    def list_all(self) -> list[Appointment]:
        return sorted(self.appointments, key=lambda a: (a.appointment_date, a.appointment_time, a.id))

    def search(self, customer: str) -> list[Appointment]:
        needle = customer.strip().casefold()
        return [a for a in self.list_all() if needle in a.customer_name.casefold()]

    def update_status(self, appointment_id: int, status: str) -> Appointment:
        if status not in {"İptal", "Tamamlandı"}:
            raise ValidationError("Yeni durum İptal veya Tamamlandı olmalı.")
        appointment = self.get(appointment_id)
        if appointment.status != "Aktif":
            raise ValidationError("Yalnızca aktif randevular güncellenebilir.")
        appointment.status = status
        self.save()
        return appointment

    def get(self, appointment_id: int) -> Appointment:
        for appointment in self.appointments:
            if appointment.id == appointment_id:
                return appointment
        raise ValidationError(f"#{appointment_id} numaralı randevu bulunamadı.")

    def completed_dataframe(self) -> pd.DataFrame:
        rows = []
        for a in self.appointments:
            if a.status == "Tamamlandı":
                rows.append({"Hizmet": a.service, "Ücret": SERVICES[a.service]["fee"],
                             "Maliyet": SERVICES[a.service]["cost"]})
        return pd.DataFrame(rows, columns=["Hizmet", "Ücret", "Maliyet"])

    def report(self) -> None:
        df = self.completed_dataframe()
        print("\n=== Tamamlanan Hizmet Özeti ===")
        if df.empty:
            print("Henüz tamamlanmış randevu yok.")
            return
        fees = df["Ücret"].to_numpy(dtype=float)
        revenue = float(np.sum(fees))
        costs = float(df["Maliyet"].sum())
        profit = revenue - costs
        profit_percent = (profit / revenue * 100) if revenue else 0.0
        print(f"Tamamlanan randevu: {len(df)}")
        print(f"Ortalama hizmet ücreti (NumPy): {np.mean(fees):.2f} TL")
        print(f"Toplam gelir: {revenue:.2f} TL | Tahmini kâr: {profit:.2f} TL ({profit_percent:.1f}%)")
        summary = (df.assign(**{"Gelir": df["Ücret"], "Kâr": df["Ücret"] - df["Maliyet"]})
                   .groupby("Hizmet", as_index=False)
                   .agg(Adet=("Hizmet", "size"), Gelir=("Gelir", "sum"), Kâr=("Kâr", "sum")))
        print("\nHizmet türüne göre randevu, gelir ve kâr:")
        print(summary.to_string(index=False, formatters={"Gelir": "{:,.2f}".format,
                                                        "Kâr": "{:,.2f}".format}))


def read_id(prompt: str) -> int:
    try:
        return int(input(prompt).strip())
    except ValueError as exc:
        raise ValidationError("Randevu numarası tam sayı olmalı.") from exc


def choose_service() -> str:
    print("Hizmetler:")
    for index, (name, values) in enumerate(SERVICES.items(), start=1):
        print(f"  {index}. {name} - {values['fee']:.2f} TL")
    choice = read_id("Hizmet numarası: ")
    names = list(SERVICES)
    if not 1 <= choice <= len(names):
        raise ValidationError("Geçersiz hizmet numarası.")
    return names[choice - 1]


def show_appointments(items: list[Appointment]) -> None:
    if not items:
        print("Randevu bulunamadı.")
        return
    for appointment in items:
        print(appointment)


def main() -> None:
    try:
        manager = AppointmentManager()
    except ValueError as exc:
        print(exc)
        return

    while True:
        print("\n=== Klinik Randevu ve Gelir Takibi ===")
        print("1. Randevu ekle   2. Randevuları listele   3. Müşteri adına göre ara")
        print("4. Randevu iptal et   5. Randevuyu tamamla   6. Gelir/kâr raporu   0. Çıkış")
        choice = input("Seçiminiz: ").strip()
        try:
            if choice == "1":
                name = input("Müşteri adı: ")
                day = input("Tarih (YYYY-AA-GG): ")
                time = input("Saat (SS:DD): ")
                service = choose_service()
                print("Eklendi:", manager.add(name, day, time, service))
            elif choice == "2":
                show_appointments(manager.list_all())
            elif choice == "3":
                show_appointments(manager.search(input("Müşteri adının tamamı veya bir kısmı: ")))
            elif choice in {"4", "5"}:
                appointment_id = read_id("Randevu numarası: ")
                status = "İptal" if choice == "4" else "Tamamlandı"
                print("Güncellendi:", manager.update_status(appointment_id, status))
            elif choice == "6":
                manager.report()
            elif choice == "0":
                print("Görüşmek üzere.")
                break
            else:
                print("Menüdeki seçeneklerden birini girin.")
        except (ValidationError, OSError) as exc:
            print(f"İşlem yapılamadı: {exc}")


if __name__ == "__main__":
    main()

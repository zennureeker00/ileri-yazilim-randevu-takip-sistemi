# Klinik Randevu ve Gelir Takip Sistemi

İleri Yazılım Teknikleri dersi ödevi için Python ile hazırlanmış terminal uygulaması.
Randevu ekleme, listeleme, müşteri adına göre arama, iptal/tamamlandı durumu,
JSON kalıcılığı ve tamamlanan hizmetler için gelir/kâr raporu sunar.

## Gereksinimler

- Python 3.10 veya üstü
- NumPy ve Pandas

## Kurulum ve çalıştırma

Terminalde bu klasöre geçip şu komutları çalıştırın:

```bash
python -m pip install -r requirements.txt
python main.py
```

Randevular `appointments.json` dosyasına yazılır. Program dosya yoksa boş bir
dosya oluşturur; programı tekrar açtığınızda kayıtlar yüklenir.

## Menü

1. Randevu ekle (aynı tarihte ve saatte iki aktif randevu engellenir)
2. Randevuları tarih ve saate göre listele
3. Müşteri adının tamamıyla veya bir bölümüyle ara
4. Aktif randevuyu iptal et
5. Aktif randevuyu tamamlandı olarak işaretle
6. Tamamlanan hizmetlerin ortalama ücretini, toplam gelirini ve tahmini kârını göster

Tarih `YYYY-AA-GG`, saat `SS:DD` biçiminde girilir. Örnek hizmet ve ücretler
`main.py` içindeki `SERVICES` sözlüğünden değiştirilebilir. Kâr, ücret eksi
hizmete tanımlanan tahmini maliyet olarak hesaplanır; kâr yüzdesi `kâr / gelir`dir.

## Kullanılan konular

- Fonksiyonlar ve nesne yönelimli programlama (`Appointment`, `AppointmentManager`)
- Hata kontrolü ve kullanıcı girdisi doğrulama
- JSON dosyasında kalıcı kayıt
- NumPy ile ortalama ücret hesabı
- Pandas ile hizmet türüne göre adet, gelir ve kâr özeti

## Teslim öncesi

- `appointments.json` dosyasında 20 örnek randevu kaydı bulunur; isterseniz kendi
  verilerinizle değiştirip uygulamayı çalıştırın.
- GitHub'a yükleyip en az 5 anlamlı commit oluşturun.
- Oluşturduğunuz GitHub depo bağlantısını ders teslim alanına ekleyin.

GitHub deposu: https://github.com/zennureeker00/ileri-yazilim-randevu-takip-sistemi

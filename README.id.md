# Air D Pollution

[English](README.md) · **Bahasa Indonesia**

**Sistem AIoT yang memantau udara ruangan dengan ESP32 dan mengingatkan orang untuk memakai masker saat kondisinya buruk.**

Air D Pollution adalah proyek akhir Tim 26 di Samsung Innovation Campus 2024. Kotak sensor kecil mengukur suhu,
kelembapan, dan kadar gas. Dasbor Streamlit menggabungkan data itu dengan kamera langsung yang memeriksa pemakaian
masker. Program ini diikuti lebih dari 4.300 pendaftar se-Indonesia, dan proyek ini lolos sampai semifinal.

| Dasbor | Kotak sensor |
|---|---|
| <img src="docs/dashboard.jpg" alt="Dasbor mendeteksi dua orang bermasker di atas data sensor langsung" width="440"> | <img src="docs/device.jpg" alt="ESP32 di breadboard dengan MQ135, DHT11, dan LED merah di dalam kotak hitam" width="330"> |

## Cara kerja

```mermaid
flowchart TB
    subgraph Device["Kotak sensor (ESP32)"]
        direction TB
        S[DHT11: suhu, kelembapan<br/>MQ135: kadar gas] --> E[ESP32 membaca sensor<br/>sekitar sekali per detik]
        E --> L{Di luar rentang<br/>ideal?}
        L -->|Ya| B[LED berkedip]
    end

    E -->|JSON lewat WiFi| API[(Server Flask<br/>data terbaru)]

    subgraph Computer["Dasbor (Streamlit)"]
        direction TB
        C[Gambar kamera] --> F[Cari wajah<br/>SSD ResNet-10]
        F --> M[Periksa masker<br/>MobileNetV2]
        M --> N{Tanpa masker di<br/>mayoritas frame?}
        R{Ruangan di luar<br/>rentang ideal?} -->|Ya| W[Tampilkan peringatan ruangan]
        W --> A{Keduanya terjadi?}
        N -->|Ya| A
        A -->|Ya| X[Pengingat masker<br/>dan suara alarm]
    end

    API --> R
```

Alarm hanya berbunyi jika dua hal terjadi bersamaan: kondisi ruangan buruk **dan** ada wajah tanpa masker di
sebagian besar frame selama 1,5 detik terakhir. Satu prediksi yang salah tidak akan memicunya.

### Rentang ideal

| Data | Ideal | Peringatan |
|---|---|---|
| Suhu | 23 sampai 35 °C | `Suhu rendah` / `Suhu tinggi` |
| Kelembapan | 50 sampai 88 % | `Kelembapan udara rendah` / `Kelembapan udara tinggi` |
| Tingkat kualitas udara | di bawah 50 | `Kualitas udara buruk` |

Tingkat kualitas udara adalah sinyal mentah MQ135 yang diskalakan menjadi 1 sampai 100. Makin tinggi angkanya, makin
banyak gas yang terdeteksi. Angka ini bukan indeks kualitas udara resmi.

## Perangkat keras

| Komponen | Pin ESP32 | Fungsi |
|---|---|---|
| DHT11 | GPIO 19 | Suhu dan kelembapan |
| MQ135 | GPIO 34 (analog) | Kadar gas |
| LED dengan resistor | GPIO 22 | Berkedip saat ada peringatan |
| Pin daya | GPIO 23 | Selalu aktif sebagai sumber 3,3 V |

## Cara menjalankan

Anda butuh Python 3.11, Git, dan webcam. ESP32 bisa diganti dengan simulator di langkah 3.

**1. Pasang**

```bash
git clone https://github.com/daffaarigoh/air-d-pollution.git
cd air-d-pollution
python -m venv .venv
```

Aktifkan dengan `.venv\Scripts\activate` di Windows, atau `source .venv/bin/activate` di macOS dan Linux. Lalu pasang
paket dan unduh kedua model (22 MB):

```bash
pip install -r requirements.txt
python download_models.py
```

**2. Jalankan server**

```bash
python server.py
```

**3. Kirim data sensor**

Dengan ESP32:

1. Di Arduino IDE, pasang paket board ESP32 dan **DHT sensor library** dari Adafruit.
2. Di `firmware/air_d_pollution`, salin `secrets.example.h` menjadi `secrets.h`. Isi nama WiFi, kata sandinya, dan
   alamat IP komputer yang menjalankan server.
3. Buka `air_d_pollution.ino`, lalu unggah ke ESP32.

Tanpa ESP32, jalankan simulator di terminal kedua. Pilih `good` atau `bad` untuk kondisi ruangan:

```bash
python simulate_sensor.py bad
```

**4. Buka dasbor**

```bash
streamlit run dashboard.py
```

Buka http://localhost:8501, lalu pilih **Start Video Stream**.

Alamat server dan kamera bisa diubah lewat variabel `SENSOR_URL` dan `CAMERA`. Rincian API, struktur proyek, dan
pengujian ada di [README bahasa Inggris](README.md).

## Batasan

- Ini prototipe mahasiswa, bukan alat ukur kualitas udara atau alat kesehatan bersertifikat.
- MQ135 belum dikalibrasi, jadi angkanya hanya berguna untuk membandingkan kondisi di tempat yang sama.
- Server hanya menyimpan data terbaru, tanpa riwayat dan tanpa login. Gunakan di jaringan lokal tepercaya.
- Jika ESP32 terputus, dasbor tetap menampilkan data terakhirnya.
- Akurasi deteksi masker tidak diukur di proyek ini. Cahaya dan sudut kamera memengaruhi hasilnya.

## Kredit

- Dibuat oleh Tim 26 Samsung Innovation Campus 2024. Repositori dikelola oleh
  [Muhammad Daffa Arigoh](https://github.com/daffaarigoh).
- Model masker dan pendekatan deteksi awalnya berasal dari
  [balajisrinivas/Face-Mask-Detection](https://github.com/balajisrinivas/Face-Mask-Detection). Tim tidak melatih model ini.
- Pendeteksi wajah memakai model SSD ResNet-10 dari [OpenCV](https://github.com/opencv/opencv/tree/4.x/samples/dnn/face_detector).

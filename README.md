# Tugas Workload Design - Event-Driven System dengan RabbitMQ

## Identitas
- Nama: `Zufar Romli Amri`
- NPM: `2306202694`

## Ringkasan Tugas
Implementasi sistem event-driven sederhana menggunakan RabbitMQ dengan 1 producer dan 1 consumer untuk komunikasi asynchronous antar komponen aplikasi.

## Struktur Proyek
```text
A2_ZufarRomliAmri_2306202694/
├─ producer.py
├─ consumer.py
├─ media/
│  ├─ 01-producer-send.jpeg
│  ├─ 01-rabbitmq.jpeg
│  ├─ 02-consumer-receive-from-queue.jpeg
│  ├─ 02-rabbitmq.jpeg
│  ├─ 03-producer-send-to-consumer.jpeg
│  ├─ 03-rabbitmq.jpeg
│  ├─ 04-producer-burst.jpeg
│  └─ 04-rabbitmq.jpeg
└─ README.md
```

## Arsitektur Singkat
- `producer.py` mengirim event (string message) ke queue RabbitMQ: `user.events`.
- RabbitMQ bertindak sebagai message broker yang menyimpan pesan di queue.
- `consumer.py` membaca pesan dari queue dan memprosesnya secara real-time.

## Prasyarat
- Python 3.x
- RabbitMQ server aktif
- Library Python:
```bash
pip install pika
```

## Cara Menjalankan
1. Pastikan RabbitMQ aktif.
2. Buka terminal 1, jalankan consumer:
```bash
python consumer.py
```
3. Buka terminal 2, jalankan producer:
```bash
python producer.py
```
4. Ketik beberapa pesan dari producer.

## Penjelasan Demonstrasi Event-Driven
Pada implementasi ini, alur komunikasinya: **producer -> RabbitMQ (queue `user.events`) -> consumer**.

1. **Event dikirim oleh producer**  
   Producer mengirim pesan ke queue menggunakan `basic_publish`. Setiap event yang berhasil dikirim muncul sebagai log `[x] Sent: ...` pada terminal producer.

2. **Event disimpan di queue oleh broker**  
   Saat consumer belum aktif, RabbitMQ menyimpan pesan terlebih dahulu di queue. Hal ini terlihat dari dashboard ketika nilai `Ready` naik dan `Unacked` masih `0`, yang berarti event sudah masuk broker tetapi belum diproses.

3. **Event diproses consumer secara real-time**  
   Saat consumer aktif, pesan diambil dari queue dan diproses satu per satu (`[x] Received` lalu `[v] Processed`) sehingga `Ready` turun sampai `0`. Jika producer dan consumer sama-sama aktif, pesan baru dapat diterima consumer hampir seketika (near real-time).

## Demonstrasi dan Pengujian (4 Skenario)
Pada bagian ini, terdapat (1) demonstrasi event dikirim-disimpan-diproses secara real-time, dan (2) pengujian mekanisme komunikasi asynchronous.

### Pengujian 1 - Producer mengirim event saat consumer OFF (event disimpan di queue)
**Bukti**

![Terminal Producer Tahap 1](media/01-producer-send.jpeg)
![RabbitMQ Dashboard Tahap 1](media/01-rabbitmq.jpeg)

**Hasil Pengujian**

Pada skenario ini, komunikasi asynchronous dimulai ketika producer mengirim event ke RabbitMQ. Producer tidak mengirim pesan langsung ke consumer, tetapi mengirimkannya ke broker (RabbitMQ) yang kemudian menyimpan pesan tersebut di dalam queue. Karena consumer belum aktif, RabbitMQ menyimpan pesan tersebut dalam status `Ready` hingga ada consumer yang mengambilnya. Mekanisme ini menunjukkan sifat asynchronous, di mana producer tidak perlu menunggu consumer aktif untuk mengirim pesan. Producer hanya bertugas mengirim event ke broker lalu dapat langsung melanjutkan proses lain, sementara RabbitMQ bertanggung jawab menyimpan pesan sampai consumer siap memprosesnya.

### Pengujian 2 - Consumer ON setelah queue terisi (backlog diproses)
**Bukti Visual**
![Terminal Consumer Tahap 2](media/02-consumer-receive-from-queue.jpeg)
![RabbitMQ Dashboard Tahap 2](media/02-rabbitmq.jpeg)

**Hasil Pengujian**

Pada skenario ini, ketika consumer dijalankan, RabbitMQ mendeteksi adanya consumer yang terhubung ke queue. Pesan-pesan yang sebelumnya berstatus `Ready` kemudian didistribusikan oleh RabbitMQ ke consumer untuk diproses. Consumer menerima pesan satu per satu, memprosesnya, lalu memberikan acknowledgement bahwa pesan telah berhasil diproses. Setelah itu, pesan akan dihapus dari queue. Mekanisme ini menunjukkan bahwa RabbitMQ berperan sebagai perantara (broker) yang mengatur distribusi pesan antara producer dan consumer tanpa keduanya harus aktif secara bersamaan.

### Pengujian 3 - Producer dan consumer ON bersamaan (real-time processing)
**Bukti**

![Producer ke Consumer Real-time Tahap 3](media/03-producer-send-to-consumer.jpeg)
![RabbitMQ Dashboard Tahap 3](media/03-rabbitmq.jpeg)

**Hasil Pengujian**

Pada skenario ini, producer mengirim pesan ketika consumer sudah aktif. Dalam kondisi ini, pesan yang dikirim producer tetap masuk terlebih dahulu ke RabbitMQ, tetapi karena consumer sudah siap menerima, RabbitMQ langsung meneruskan pesan tersebut ke consumer tanpa menunggu di queue. Akibatnya, pesan dapat diproses hampir secara instan oleh consumer. Mekanisme ini tetap asynchronous karena producer tetap mengirim pesan ke broker tanpa harus mengetahui apakah consumer sedang memproses pesan tersebut atau tidak.

### Pengujian 4 - Burst test (producer kirim banyak event cepat)
**Bukti**

![Terminal Producer Burst Test](media/04-producer-burst.jpeg)
![RabbitMQ Dashboard Burst Test](media/04-rabbitmq.jpeg)

**Hasil Pengujian**

Pada pengujian burst test, producer mengirimkan banyak pesan secara cepat (sekitar 20–50 pesan) ke RabbitMQ tanpa menunggu proses dari consumer. Dalam mekanisme komunikasi asynchronous, producer hanya bertugas mengirim pesan ke message broker (RabbitMQ) lalu dapat langsung melanjutkan proses berikutnya tanpa harus menunggu pesan diproses. Ketika pesan dikirim secara cepat, RabbitMQ menampung lonjakan pesan tersebut di dalam queue, yang terlihat dari nilai `Ready` yang sempat meningkat pada dashboard. Selanjutnya, consumer mengambil dan memproses pesan dari queue secara bertahap sesuai kapasitasnya, sehingga jumlah pesan di queue perlahan menurun hingga kembali ke `0`. Mekanisme ini menunjukkan inti dari komunikasi asynchronous, yaitu producer dapat mengirim pesan dengan cepat tanpa bergantung pada kecepatan consumer, sementara broker berperan sebagai buffer yang menyeimbangkan aliran pesan hingga semua pesan selesai diproses.

## Perbedaan dengan Komunikasi Request-Response
Pada komunikasi request-response, seperti pada REST API, client mengirim request langsung ke server dan harus menunggu respons sebelum melanjutkan proses berikutnya. Artinya, komunikasi bersifat synchronous dan saling bergantung. Sebaliknya, pada komunikasi asynchronous berbasis message broker seperti RabbitMQ, producer hanya mengirim pesan ke broker tanpa menunggu consumer memprosesnya. Producer dan consumer tidak harus aktif pada waktu yang sama, dan komunikasi dapat berlangsung melalui queue sebagai penampung pesan sementara. Hal ini membuat sistem lebih loosely coupled, scalable, dan tahan terhadap delay atau perbedaan waktu proses antarkomponen.

## Disclosure Penggunaan AI

Dengan ini, saya menyatakan bahwa dalam pengerjaan proyek ini saya menggunakan agen kecerdasan artifisial (AI) berupa Codex sebagai alat bantu dalam proses implementasi kode. Penggunaan AI terbatas pada membantu penulisan dan penyusunan kode program. Seluruh gagasan utama, perancangan solusi, analisis, serta penyusunan isi laporan merupakan hasil pemikiran dan pekerjaan saya sendiri.

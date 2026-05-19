# 🔐 CryptoSim — Simulasi Kriptografi Klasik

<div align="center">

```
 ██████╗██████╗ ██╗   ██╗██████╗ ████████╗ ██████╗ ███████╗██╗███╗   ███╗
██╔════╝██╔══██╗╚██╗ ██╔╝██╔══██╗╚══██╔══╝██╔═══██╗██╔════╝██║████╗ ████║
██║     ██████╔╝ ╚████╔╝ ██████╔╝   ██║   ██║   ██║███████╗██║██╔████╔██║
██║     ██╔══██╗  ╚██╔╝  ██╔═══╝    ██║   ██║   ██║╚════██║██║██║╚██╔╝██║
╚██████╗██║  ██║   ██║   ██║        ██║   ╚██████╔╝███████║██║██║ ╚═╝ ██║
 ╚═════╝╚═╝  ╚═╝   ╚═╝   ╚═╝        ╚═╝    ╚═════╝ ╚══════╝╚═╝╚═╝     ╚═╝
```

**Aplikasi Web Edukatif · Simulasi 5 Algoritma Kriptografi Klasik · Step-by-Step**

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.3+-000000?style=flat-square&logo=flask&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.24+-013243?style=flat-square&logo=numpy&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

</div>

---

## 📋 Daftar Isi

- [✨ Fitur Unggulan](#-fitur-unggulan)
- [🧮 Algoritma yang Diimplementasikan](#-algoritma-yang-diimplementasikan)
- [📖 Panduan Penggunaan](#-panduan-penggunaan)
- [🔢 Referensi Rumus Lengkap](#-referensi-rumus-lengkap)
- [⚠️ Catatan Penting](#️-catatan-penting)

---

## ✨ Fitur Unggulan

| Fitur | Deskripsi |
|-------|-----------|
| 🔒 **Enkripsi & Dekripsi** | Semua 5 algoritma, dua arah |
| 📊 **Step-by-Step** | Setiap karakter ditampilkan perhitungannya secara detail |
| 📐 **Rumus + Keterangan Simbol** | Setiap simbol rumus dijelaskan maknanya |
| 🔲 **Visualisasi Matriks Hill** | Tampilkan K, K⁻¹, dan perkalian matriks × vektor per blok |
| 🔠 **Matriks 5×5 Playfair** | Tabel interaktif — klik bigram, posisi highlight |
| 📋 **Riwayat Operasi** | Simpan 25 operasi terakhir per sesi |
| 🌙 **Dark / Light Mode** | Toggle tema, tersimpan di localStorage |
| 📱 **Responsive** | Mobile-friendly, tested di berbagai viewport |
| ⚡ **Jinja2 Rendering** | Data cipher dimuat dari server langsung ke template |
| ✅ **Validasi Input** | Error handling ramah pengguna, pesan jelas |

---

## 🧮 Algoritma yang Diimplementasikan

### 1. 🔢 Caesar Cipher
> *Substitusi Monoalfabetik — setiap huruf digeser K posisi*

```
Enkripsi : C = (P + K) mod 26
Dekripsi : P = (C − K + 26) mod 26
```

- **C** = posisi huruf ciphertext (A=0 … Z=25)
- **P** = posisi huruf plaintext  (A=0 … Z=25)
- **K** = nilai shift / kunci (1 ≤ K ≤ 25)

---

### 2. 📝 Vigenère Cipher
> *Substitusi Polialtabetik — kata kunci diulang, setiap huruf digeser berbeda*

```
Enkripsi : Cᵢ = (Pᵢ + Kᵢ) mod 26
Dekripsi : Pᵢ = (Cᵢ − Kᵢ + 26) mod 26
```

- **Cᵢ** = huruf ciphertext ke-i
- **Pᵢ** = huruf plaintext ke-i
- **Kᵢ** = huruf kunci ke-i (diulang jika habis, A=0 … Z=25)

---

### 3. ➗ Affine Cipher
> *Transformasi Linier — kombinasi perkalian dan penjumlahan*

```
Enkripsi : C = (a × P + b) mod 26
Dekripsi : P = a⁻¹ × (C − b) mod 26
```

- **a**   = koefisien pengali — wajib `gcd(a, 26) = 1`
- **b**   = nilai geser / offset (0 ≤ b ≤ 25)
- **a⁻¹** = invers modular a terhadap 26  (nilai x dimana `a × x ≡ 1 mod 26`)

Nilai a yang valid: `1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25`

---

### 4. 🔲 Hill Cipher
> *Matriks Aritmetik — perkalian vektor plaintext dengan matriks kunci*

```
Enkripsi : C⃗ = K  × P⃗  mod 26
Dekripsi : P⃗ = K⁻¹ × C⃗  mod 26
```

- **P⃗** = vektor kolom huruf plaintext (n × 1), per blok n huruf
- **C⃗** = vektor kolom huruf ciphertext (n × 1)
- **K**  = matriks kunci persegi (n × n)
- **K⁻¹** = invers matriks K modulo 26; syarat: `gcd(det(K), 26) = 1`
- **n**   = ukuran blok = ukuran matriks (pilihan: 2, 3, atau 6)
- **Padding** = jika panjang teks bukan kelipatan n, tambahkan 'X'

Contoh matriks 2×2 valid:
```
K = [ 3  3 ]      det(K) = (3×5 − 3×2) = 9
    [ 2  5 ]      gcd(9, 26) = 1  ✓
```

---

### 5. 🔠 Playfair Cipher
> *Bigram Matriks 5×5 — enkripsi dua huruf sekaligus*

Tiga aturan berdasarkan posisi pasangan huruf:

| Aturan | Kondisi | Enkripsi | Dekripsi |
|--------|---------|----------|----------|
| **1 — Baris Sama** | Kedua huruf di baris yang sama | Geser kanan +1 (mod 5) | Geser kiri −1 (mod 5) |
| **2 — Kolom Sama** | Kedua huruf di kolom yang sama | Geser bawah +1 (mod 5) | Geser atas −1 (mod 5) |
| **3 — Rectangle** | Baris & kolom berbeda | Tukar kolom, baris tetap | Tukar kolom, baris tetap |

> ⚠️ Huruf **J** selalu diganti **I**. Huruf kembar dalam satu pasang disisipkan **X**.

---

---

## 📖 Panduan Penggunaan

### Caesar Cipher
1. Masukkan teks di kolom **Teks Input**
2. Isi nilai **Shift K** (1–25), contoh: `3`
3. Pilih mode **Enkripsi** atau **Dekripsi**
4. Klik **⚡ Proses** → lihat hasil + tabel perhitungan per karakter

### Vigenère Cipher
1. Masukkan teks, contoh: `ATTACK AT DAWN`
2. Isi kata kunci, contoh: `LEMON`
3. Banner akan menampilkan kata kunci yang sudah diextend
4. Tabel menampilkan nilai P, Kᵢ, dan formula per karakter

### Affine Cipher
1. Pilih nilai **a** dari chips yang tersedia (hanya nilai koprima 26)
2. Isi nilai **b** (0–25)
3. Tabel menampilkan langkah: a×P, +b, mod 26

### Hill Cipher
1. Pilih ukuran matriks: **2×2**, **3×3**, atau **6×6**
2. Isi elemen matriks kunci K (pisahkan spasi/baris baru)
3. Hasil menampilkan:
   - Matriks K dan K⁻¹ (jika dekripsi)
   - Visualisasi perkalian `K × P⃗ = C⃗` per blok
   - Perhitungan setiap baris matriks

#### Contoh Matriks Kunci Hill

| Ukuran | Contoh Input | Representasi |
|--------|-------------|--------------|
| 2×2 | `3 3 2 5` | `[[3,3],[2,5]]` |
| 3×3 | `6 24 1 13 16 10 20 17 15` | 3 baris × 3 kolom |

### Playfair Cipher
1. Masukkan kata kunci, contoh: `MONARCHY`
2. Matriks 5×5 langsung ditampilkan setelah proses
3. **Klik bigram card** → posisi dua huruf di-highlight di matriks
4. Setiap card menampilkan aturan yang digunakan + detail langkah

---

## 🔢 Referensi Rumus Lengkap

### Alfabet Numerik
```
A=0  B=1  C=2  D=3  E=4  F=5  G=6  H=7  I=8  J=9
K=10 L=11 M=12 N=13 O=14 P=15 Q=16 R=17 S=18 T=19
U=20 V=21 W=22 X=23 Y=24 Z=25
```

### Modular Arithmetic
```
Operasi mod 26 memastikan hasil selalu berada di rentang 0–25
Contoh: 28 mod 26 = 2   →  huruf 'C'
        -3 mod 26 = 23  →  huruf 'X'
```

### Inverse Modular (untuk Affine & Hill)
```
a⁻¹ mod 26 adalah nilai x dimana: (a × x) mod 26 = 1
Contoh: a=5 → 5⁻¹ = 21  karena (5 × 21) mod 26 = 105 mod 26 = 1 ✓
```

---

## ⚠️ Catatan Penting

| Cipher | Catatan |
|--------|---------|
| **Caesar** | Hanya huruf alfabet yang diproses; spasi & tanda baca tidak berubah |
| **Vigenère** | Kunci bersifat case-insensitive; huruf kunci diulang otomatis |
| **Affine** | Jika `gcd(a, 26) ≠ 1`, invers tidak ada → proses ditolak |
| **Hill** | Teks di-pad dengan 'X' jika panjang bukan kelipatan n |
| **Hill** | Determinan matriks kunci harus koprima dengan 26 |
| **Playfair** | Huruf J diganti I; huruf kembar disisipkan X |
| **Semua** | Implementasi bekerja pada A–Z; angka & simbol dilewati |


<div align="center">

Dibuat untuk keperluan edukasi kriptografi klasik.
**CryptoSim** — Python · Flask · Jinja2 · NumPy

</div>

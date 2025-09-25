# Tokopedia Scraper

Script Python untuk scraping produk dari Tokopedia menggunakan Selenium.

## Fitur

- Otomatis membuka tokopedia.com
- Input keyword pencarian di search box dengan aria-label "Cari di Tokopedia"
- Mengumpulkan data produk dalam bentuk array
- Mengekstrak data:
  - **Harga** dari class `pBlp2erqYHW+p5z-rsznAA==`
  - **Nama produk** dari class `SzILjt4fxHUFNVT48ZPhHA==`
  - **Nama toko** dari class `si3CNdiG8AR0EaXvf6bFbQ== gxi+fsEljOjqhjSKqjE+sw== flip`
- Menyimpan hasil dalam format JSON

## Instalasi

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Pastikan Chrome browser sudah terinstall di sistem Anda.

## Penggunaan

### Versi Basic
```bash
python tokopedia_scraper.py
```

### Versi Improved (Recommended)
```bash
python tokopedia_scraper_improved.py
```

Versi improved menggunakan webdriver-manager untuk otomatis mengelola ChromeDriver dan memiliki multiple selector fallback untuk lebih robust.

## Cara Kerja

1. Script akan membuka browser Chrome
2. Navigasi ke tokopedia.com
3. Mencari search box dengan aria-label "Cari di Tokopedia"
4. Input keyword yang dimasukkan user
5. Tekan Enter untuk search
6. Scroll halaman untuk load lebih banyak produk
7. Ekstrak data produk menggunakan CSS class yang ditentukan
8. Simpan hasil dalam array dan file JSON

## Output

Data akan dikumpulkan dalam format array dengan struktur:

```json
[
  {
    "index": 1,
    "name": "Nama Produk",
    "price": "Rp 100.000",
    "store_name": "Nama Toko",
    "url": "https://tokopedia.com/product-url"
  }
]
```

## Catatan

- Script menggunakan Selenium untuk automasi browser
- Dapat berjalan dalam mode headless (tanpa GUI) dengan mengubah parameter `headless=True`
- Hasil akan disimpan dalam file JSON dengan nama `tokopedia_{keyword}_products.json`
- Default maksimal 20 produk, bisa diubah sesuai kebutuhan

## Troubleshooting

Jika terjadi error:
1. Pastikan Chrome browser sudah terinstall
2. Pastikan koneksi internet stabil
3. Coba gunakan versi improved yang lebih robust
4. Periksa apakah CSS class selector masih valid (Tokopedia mungkin mengubah struktur website)

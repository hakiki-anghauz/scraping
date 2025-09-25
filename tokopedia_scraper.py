from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
import time
import json
import os
import glob
import threading
from datetime import datetime

def setup_browser():
    """Setup browser dengan profil Chrome"""
    # Buat folder profil jika belum ada
    profile_dir = os.path.join(os.getcwd(), "profilchr")
    if not os.path.exists(profile_dir):
        os.makedirs(profile_dir)
        print(f"Folder profil Chrome dibuat: {profile_dir}")
    
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--user-data-dir={profile_dir}")
    options.add_argument("--profile-directory=Default")
    
    driver = webdriver.Chrome(options=options)
    driver.set_window_size(1200, 800)
    return driver

def scrape_tokopedia(keyword):
    """Scraping dari Tokopedia"""
    driver = setup_browser()
    products = []
    
    try:
        print(f"Membuka Tokopedia...")
        driver.get("https://www.tokopedia.com/")
        time.sleep(3)

        try:
            body = driver.find_element(By.CSS_SELECTOR, ".css-11hzwo5")
            body.click()
        except:
            print("Element body tidak ditemukan, melanjutkan tanpa click")
        
        print(f"Mencari: {keyword}")
        search_box = driver.find_element(By.CSS_SELECTOR, '[aria-label="Cari di Tokopedia"]')
        search_box.send_keys(keyword)
        search_box.send_keys(Keys.RETURN)
        time.sleep(2)
        
        print("Mengambil data produk...")
        # Scroll lebih banyak untuk load produk
        for i in range(1):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)
            print(f"Scrolling... {i+1}/1")
        
        # Scroll to top
        time.sleep(1)
        driver.execute_script("window.scrollTo(0, 0);")
        print("Scroll to top")
        
        # Sleep 5 detik setelah scroll selesai
        print("Menunggu 5 detik setelah scroll...")
        time.sleep(1)
        
        # Cari nama produk aja dulu
        name_elements = driver.find_elements(By.CSS_SELECTOR, '.SzILjt4fxHUFNVT48ZPhHA\\=\\=')
        print(f"Ditemukan {len(name_elements)} nama produk")

        price_element = driver.find_elements(By.CSS_SELECTOR, '.urMOIDHH7I0Iy1Dv2oFaNw\\=\\=')
        print(f"Ditemukan {len(price_element)} harga produk")

        store_element = driver.find_elements(By.CSS_SELECTOR, '.si3CNdiG8AR0EaXvf6bFbQ\\=\\=.gxi\\+fsEljOjqhjSKqjE\\+sw\\=\\=.flip')
        print(f"Ditemukan {len(store_element)} toko")

        link_elements = driver.find_elements(By.CSS_SELECTOR, '.Ui5-B4CDAk4Cv-cjLm4o0g\\=\\=.XeGJAOdlJaxl4\\+UD3zEJLg\\=\\=')
        print(f"Ditemukan {len(link_elements)} link produk")
        
        for i, name_element in enumerate(name_elements):
            try:
                name = name_element.text
                # print(name)
                
                if name:  # Hanya simpan jika ada nama
                    # Cari harga dan toko di container yang sama dengan nama
                    container = name_element
                    price = ""
                    store = ""
                    link = ""

                    # print(i)
                    try:
                        price = price_element[i].text
                    except IndexError:
                        price = ""

                    try:
                        store = store_element[i].text
                    except IndexError:
                        store = ""

                    try:
                        link = link_elements[i].get_attribute("href")
                    except IndexError:
                        link = ""
                    
                    # Filter out stores containing angzcommerz or angelletti
                    store_lower = store.lower()
                    if 'angzcommerz' in store_lower or 'angelletti' in store_lower:
                        continue
                    
                    product = {
                        "no": len(products) + 1,
                        "nama": name,
                        "harga": price,
                        "toko": store,
                        "link": link
                    }
                    products.append(product)
                
            except Exception as e:
                print(f"Error: {e}")
                continue
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # driver.quit()
        print("Scraping selesai. Browser tetap terbuka.")
        # print("Tekan Enter untuk menutup browser...")
        # input()  # Wait for user input before closing
        # driver.quit()
    
    return products

def read_keywords():
    """Baca keyword dari read.json dengan format baru {id, name}"""
    try:
        with open("read.json", 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Jika data kosong atau bukan list
        if not data or not isinstance(data, list):
            return []
        
        # Extract keywords dari format baru
        keywords = []
        for item in data:
            if isinstance(item, dict) and 'name' in item:
                keywords.append({
                    'id': item.get('id', ''),
                    'name': item.get('name', '')
                })
        
        return keywords
    except FileNotFoundError:
        print("File read.json tidak ditemukan.")
        return []
    except Exception as e:
        print(f"Error membaca read.json: {e}")
        return []

def save_to_json_file(keyword_id, keyword, products):
    """Simpan hasil ke file JSON dengan nama dinamis berdasarkan keyword_id"""
    filename = f"{keyword_id}.json"
    data = {
        "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "id": keyword_id,
        "keyword": keyword,
        "total_produk": len(products),
        "produk": products
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Data {keyword} (ID: {keyword_id}) disimpan ke {filename}")

def remove_keyword_from_json(keyword_id):
    """Hapus keyword yang sudah diproses dari read.json berdasarkan ID"""
    try:
        with open("read.json", 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Filter out item dengan ID yang cocok
        if isinstance(data, list):
            original_count = len(data)
            data = [item for item in data if item.get('id') != keyword_id]
            
            if len(data) < original_count:
                with open("read.json", 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                print(f"Keyword dengan ID '{keyword_id}' dihapus dari read.json")
            else:
                print(f"Keyword dengan ID '{keyword_id}' tidak ditemukan")
        
    except Exception as e:
        print(f"Error menghapus keyword dari read.json: {e}")

def cleanup_json_files():
    """Hapus semua file JSON hasil scraping (kecuali read.json)"""
    try:
        # Cari semua file .json kecuali read.json
        json_files = glob.glob("*.json")
        json_files = [f for f in json_files if f != "read.json"]
        
        deleted_count = 0
        for file in json_files:
            try:
                os.remove(file)
                deleted_count += 1
                print(f"File {file} dihapus")
            except Exception as e:
                print(f"Error menghapus {file}: {e}")
        
        print(f"Cleanup selesai: {deleted_count} file dihapus")
    except Exception as e:
        print(f"Error dalam cleanup: {e}")

def schedule_daily_cleanup():
    """Jadwalkan cleanup harian pada jam 1 pagi"""
    def cleanup_timer():
        while True:
            now = datetime.now()
            # Hitung detik sampai jam 1 pagi besok
            next_cleanup = now.replace(hour=1, minute=0, second=0, microsecond=0)
            if now.hour >= 1:
                # Jika sudah lewat jam 1, set ke jam 1 besok
                next_cleanup = next_cleanup.replace(day=next_cleanup.day + 1)
            
            sleep_seconds = (next_cleanup - now).total_seconds()
            print(f"Cleanup dijadwalkan pada {next_cleanup.strftime('%Y-%m-%d 01:00:00')}")
            
            time.sleep(sleep_seconds)
            cleanup_json_files()
    
    # Jalankan timer di thread terpisah
    cleanup_thread = threading.Thread(target=cleanup_timer, daemon=True)
    cleanup_thread.start()

def main():
    """Baca dari read.json, scraping, simpan ke file JSON dinamis - Always running"""
    print("Tokopedia Scraper dimulai...")
    print("Akan terus berjalan dan memproses keyword dari read.json")
    print("File hasil scraping akan dihapus otomatis setiap jam 1 pagi")
    print("Tekan Ctrl+C untuk menghentikan...")
    
    # Start cleanup scheduler
    schedule_daily_cleanup()
    
    while True:
        try:
            keywords = read_keywords()
            
            if not keywords:
                print("Tidak ada keyword untuk di-scraping. Menunggu 5 detik...")
                time.sleep(5)
                continue
            
            print(f"Ditemukan {len(keywords)} keyword untuk diproses")
            
            for i, keyword_data in enumerate(keywords.copy()):  # Use copy to avoid modification during iteration
                keyword_id = keyword_data.get('id', '')
                keyword_name = keyword_data.get('name', '')
                
                # Clean keyword name
                kw = keyword_name.lower().replace('angzcommerz', '').replace('angelletti', '').replace('angzcuisine', '')
                print(f"\n=== SCRAPING: {kw} (ID: {keyword_id}) ({i+1}/{len(keywords)}) ===")
                
                try:
                    products = scrape_tokopedia(kw)
                    
                    # Langsung simpan ke file JSON dengan nama dinamis
                    save_to_json_file(keyword_id, keyword_name, products)
                    
                    print(f"Selesai scraping {keyword_name}: {len(products)} produk")
                    
                    # Hapus keyword yang sudah diproses dari read.json berdasarkan ID
                    remove_keyword_from_json(keyword_id)
                    
                except Exception as e:
                    print(f"Error memproses keyword '{keyword_name}' (ID: {keyword_id}): {e}")
                    continue
            
            # Tunggu 5 detik sebelum cek lagi
            print("Semua keyword selesai diproses. Menunggu 5 detik sebelum cek lagi...")
            time.sleep(5)
            
        except KeyboardInterrupt:
            print("\n\nScraper dihentikan oleh user")
            break
        except Exception as e:
            print(f"Error dalam loop utama: {e}")
            print("Melanjutkan dalam 60 detik...")
            time.sleep(60)

if __name__ == "__main__":
    main()

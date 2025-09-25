from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
import time
import json
import os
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

def scrape_shopee(keyword):
    """Scraping dari Shopee"""
    driver = setup_browser()
    products = []
    
    try:
        print(f"Membuka Shopee...")
        driver.get("https://shopee.co.id/")
        time.sleep(3)

        print(f"Mencari: {keyword}")
        search_box = driver.find_element(By.CSS_SELECTOR, '.shopee-searchbar-input__input')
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
        
        # Sleep 2 detik setelah scroll selesai
        print("Menunggu 2 detik setelah scroll...")
        time.sleep(1)
        
        # Cari nama produk
        name_elements = driver.find_elements(By.CSS_SELECTOR, '.line-clamp-2.break-words.min-w-0.min-h-\\[2\\.5rem\\].text-sm')
        print(f"Ditemukan {len(name_elements)} nama produk")

        price_elements = driver.find_elements(By.CSS_SELECTOR, '.truncate.text-base\\/5.font-medium')
        print(f"Ditemukan {len(price_elements)} harga produk")
        
        # Cari link produk dari class="contents"
        link_elements = driver.find_elements(By.CSS_SELECTOR, '.contents')
        print(f"Ditemukan {len(link_elements)} link produk")
        
        for i, name_element in enumerate(name_elements):
            try:
                name = name_element.text
                # print(name)
                
                if name:  # Hanya simpan jika ada nama
                    price = ""
                    link = ""

                    # print(i)
                    try:
                        price = price_elements[i].text
                    except IndexError:
                        price = ""
                    
                    # Ambil link dari elemen contents
                    try:
                        link = link_elements[i].get_attribute("href")
                        if not link:
                            link = ""
                    except IndexError:
                        link = ""
                    
                    product = {
                        "no": len(products) + 1,
                        "nama": name,
                        "harga": price,
                        "toko": "",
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
    """Baca keyword dari read-shopee.json"""
    try:
        with open("read-shopee.json", 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print("File read-shopee.json tidak ditemukan.")
        return []
    except Exception as e:
        print(f"Error membaca read-shopee.json: {e}")
        return []

def save_to_shopee_json(keyword_data, products):
    """Simpan hasil ke file dinamis keyword_id-shopee.json"""
    keyword_id = keyword_data['id']
    keyword_name = keyword_data['name']
    
    data = {
        "tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "keyword_id": keyword_id,
        "keyword": keyword_name,
        "total_produk": len(products),
        "produk": products
    }
    
    filename = f"{keyword_id}-shopee.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Data {keyword_name} disimpan ke {filename}")

def remove_keyword_from_json(keyword_data):
    """Hapus keyword yang sudah diproses dari read-shopee.json"""
    try:
        with open("read-shopee.json", 'r', encoding='utf-8') as f:
            keywords = json.load(f)
        
        # Remove keyword by matching id
        keywords = [k for k in keywords if k['id'] != keyword_data['id']]
            
        with open("read-shopee.json", 'w', encoding='utf-8') as f:
            json.dump(keywords, f, ensure_ascii=False, indent=2)
        
        print(f"Keyword '{keyword_data['name']}' (ID: {keyword_data['id']}) dihapus dari read-shopee.json")
    except Exception as e:
        print(f"Error menghapus keyword dari read-shopee.json: {e}")

def main():
    """Baca dari read-shopee.json, scraping, simpan ke keyword_id-shopee.json - Always running"""
    print("Shopee Scraper dimulai...")
    print("Akan terus berjalan dan memproses keyword dari read-shopee.json")
    print("Tekan Ctrl+C untuk menghentikan...")
    
    while True:
        try:
            keywords = read_keywords()
            
            if not keywords:
                print("Tidak ada keyword untuk di-scraping. Menunggu 30 detik...")
                time.sleep(30)
                continue
            
            print(f"Ditemukan {len(keywords)} keyword untuk diproses")
            
            for i, keyword_data in enumerate(keywords.copy()):  # Use copy to avoid modification during iteration
                keyword_name = keyword_data['name']
                keyword_id = keyword_data['id']
                kw = keyword_name.lower().replace('angzcommerz', '').replace('angelletti', '').replace('angzcuisine', '')
                print(f"\n=== SCRAPING: {kw} (ID: {keyword_id}) ({i+1}/{len(keywords)}) ===")
                
                try:
                    products = scrape_shopee(kw)
                    
                    # Simpan ke file dinamis keyword_id-shopee.json
                    save_to_shopee_json(keyword_data, products)
                    
                    print(f"Selesai scraping {keyword_name}: {len(products)} produk")
                    
                    # Hapus keyword yang sudah diproses dari read-shopee.json
                    remove_keyword_from_json(keyword_data)
                    
                except Exception as e:
                    print(f"Error memproses keyword '{keyword_name}': {e}")
                    continue
            
            # Tunggu 30 detik sebelum cek lagi
            print("Semua keyword selesai diproses. Menunggu 30 detik sebelum cek lagi...")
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

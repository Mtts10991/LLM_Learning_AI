import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
from webdriver_manager.chrome import ChromeDriverManager

def scrape_scribd_full_updated(url, output_filename):
    print("🌐 กำลังเปิดหน้าเว็บด้วย Selenium...")
    
    # 1. ตั้งค่าและเปิดเบราว์เซอร์
    chrome_options = Options()
    chrome_options.add_argument("--headless") # ซ่อนหน้าจอระหว่างทำงาน
    chrome_options.add_argument("--window-size=1920,1080")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        driver.get(url)
        print("⏳ รอให้หน้าเว็บโหลด...")
        time.sleep(5)
        
        # 2. เลื่อนหน้าจอเพื่อโหลดหน้าเอกสาร
        print("📜 กำลังจำลองการเลื่อนหน้าจอเพื่อดึงข้อมูล (ใช้เวลาสักครู่)...")
        scroll_pause_time = 2
        last_height = driver.execute_script("return document.body.scrollHeight")
        
        for i in range(10): # เลื่อนจอ 10 ครั้ง
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(scroll_pause_time)
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

        # 3. ดึงโค้ด HTML ทั้งหมด
        html_source = driver.page_source
        
        print("🔍 กำลังถอดรหัสข้อความจาก Scribd...")
        soup = BeautifulSoup(html_source, 'html.parser')
        pages = soup.find_all('div', class_='text_layer')
        
        if not pages:
            print("❌ ไม่พบเนื้อหาข้อความเลย")
            return

        # 4. พจนานุกรมแปลภาษา (แก้สระเพี้ยน) ที่อัปเดตล่าสุด
        char_map = {
            '': 'ี', '': '่', '': '้', '': '๊', '': '๋', '': '์',
            '': 'ิ', '': 'ี', '': 'ึ', '': 'ื', '': 'ุ', '': 'ู',
            'คีนี': 'คำนำ', 'เหีน': 'เห็น', 'ี': 'ำ', '๋': 'ื', '้': 'ี', 
            'ุ': '่', 'ู': '้', '๊': 'ึ', '': '็', '่': 'ิ', 'ิ': 'ู', 
            'ื': '้', '์': 'ุ', 'ึ': '่', '': '์', '\xa0': ' '
        }

        full_text = f"เอกสาร: ระเบียบ บก.ทท. พ.ศ. ๒๕๖๖\nURL: {url}\n{'='*50}\n\n"
        
        # 5. วนลูปอ่านและแก้รหัสทีละหน้า
        for page_num, page_html in enumerate(pages):
            # ดึงข้อความมาสเตอร์ของหน้านั้น
            raw_text = page_html.get_text(separator='', strip=True)
            
            # ทำการสลับตัวอักษรที่เพี้ยน
            clean_text = raw_text
            for obfuscated, real in char_map.items():
                clean_text = clean_text.replace(obfuscated, real)
                
            full_text += f"\n\n--- หน้าที่ {page_num + 1} ---\n\n{clean_text}"

        # 6. บันทึกไฟล์
        with open(output_filename, 'w', encoding='utf-8') as file:
            file.write(full_text)
            
        print(f"✅ สำเร็จ! ดึงข้อมูลมาได้ {len(pages)} หน้า บันทึกที่ '{output_filename}'")

    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
        
    finally:
        driver.quit()

# ==========================================
# การใช้งาน
# ==========================================
if __name__ == "__main__":
    target_url = "https://www.scribd.com/document/699951305/02-sarabun-2566"
    output_file = "ระเบียบ_งานสารบรรณ_Scribd_Full.txt"
    
    scrape_scribd_full_updated(target_url, output_file)
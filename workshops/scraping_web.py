import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

def scrape_readawrite_full_novel(main_url, output_filename):
    print("🚀 เริ่มกระบวนการดึงข้อมูลนิยายแบบเต็มเรื่อง (Expander Mode)...")
    print("-" * 50)
    
    # 1. ตั้งค่า Chrome แบบ Headless (ทำงานเบื้องหลัง ไม่เปิดหน้าต่างรบกวน)
    chrome_options = Options()
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-notifications")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        # ==========================================
        # STEP 1: กวาดลิงก์ตอนทั้งหมดจากหน้าสารบัญ
        # ==========================================
        print(f"📖 กำลังสแกนหน้าสารบัญเพื่อหาตอนทั้งหมด...")
        driver.get(main_url)
        time.sleep(3) # รอหน้าเว็บโหลด
        
        soup_main = BeautifulSoup(driver.page_source, 'html.parser')
        
        # ค้นหาลิงก์ที่ไปยังตอนย่อย (มี /c/ ใน URL)
        chapter_links = []
        base_url = "https://www.readawrite.com"
        
        for a_tag in soup_main.find_all('a', href=True):
            href = a_tag['href']
            if '/c/' in href:
                full_link = href if href.startswith('http') else base_url + href
                if full_link not in chapter_links:
                    chapter_links.append(full_link)
                    
        print(f"📌 ตรวจพบสารบัญทั้งหมด {len(chapter_links)} ตอน")
        
        if not chapter_links:
            print("❌ ไม่พบลิงก์ตอนย่อย ลองตรวจสอบโครงสร้างเว็บอีกครั้ง")
            return

        # เปิดไฟล์เพื่อเตรียมเขียน
        with open(output_filename, 'w', encoding='utf-8') as f:
            
            # เขียนหัวเรื่องนิยาย
            title_tag = soup_main.find('h1')
            novel_title = title_tag.get_text(strip=True) if title_tag else "นิยาย_ReadAWrite"
            f.write(f"ชื่อเรื่อง: {novel_title}\n")
            f.write(f"ที่มา: {main_url}\n")
            f.write("="*50 + "\n\n")

            # ==========================================
            # STEP 2: วนลูปเจาะเข้าทีละตอนเพื่อกวาดเนื้อหา
            # ==========================================
            for i, chapter_url in enumerate(chapter_links, 1):
                print(f"⏳ กำลังดึงเนื้อหาตอนที่ {i}/{len(chapter_links)}...")
                driver.get(chapter_url)
                time.sleep(2) # รอสคริปต์หน้าอ่านโหลด
                
                # จัดการคลิกผ่าน Pop-up 18+ (ถ้ามี)
                try:
                    btn_18_plus = driver.find_elements(By.XPATH, "//*[contains(text(), 'เข้าสู่เนื้อหา') or contains(text(), 'ยอมรับ')]")
                    for btn in btn_18_plus:
                        if btn.is_displayed():
                            btn.click()
                            time.sleep(1.5) # รอหลังจากกดปุ่ม
                            break
                except:
                    pass

                # ดึง Source Code หน้าที่อ่าน
                soup_chapter = BeautifulSoup(driver.page_source, 'html.parser')
                
                # หาชื่อตอน
                chapter_title_tag = soup_chapter.find('h2') or soup_chapter.find('h1')
                chapter_title = chapter_title_tag.get_text(strip=True) if chapter_title_tag else f"ตอนที่ {i}"
                
                # หาจุดที่เป็นเนื้อหา (ReadAWrite ใช้ id="read-content" หรือคลาส paragraph)
                content_div = soup_chapter.find('div', id='read-content') or soup_chapter.find('div', class_='read-content')
                
                chapter_text = ""
                if content_div:
                    # วนลูปดึงเฉพาะย่อหน้า (เพื่อตัดปุ่ม/โฆษณาที่อาจหลงมา)
                    for p in content_div.find_all(['p', 'div']):
                        text = p.get_text(strip=True)
                        if text:
                            chapter_text += text + "\n"
                else:
                    chapter_text = "⚠️ ไม่พบเนื้อหา หรือตอนถูกล็อก (ต้องซื้อด้วยคอยน์)\n"

                # บันทึกตอนนั้นลงไฟล์
                f.write(f"\n\n--- {chapter_title} ---\n\n")
                f.write(chapter_text)

        print("-" * 50)
        print(f"🎉 สำเร็จ! กวาดเนื้อหาครบทั้ง {len(chapter_links)} ตอนแล้ว")
        print(f"💾 บันทึกไฟล์เสร็จสิ้น: {output_filename}")

    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {e}")
    finally:
        # ปิด Chrome ทุกครั้งเมื่อทำงานเสร็จ
        driver.quit()

# ==========================================
# สั่งรันโค้ด
# ==========================================
if __name__ == "__main__":
    url = "https://www.readawrite.com/a/196744cd898a76a7ac5960d3168e0493"
    
    # ตั้งชื่อไฟล์ .txt ที่ต้องการ
    output = "สุดยอดแฮกเกอร์นางร้าย_ครบจบ.txt" 
    
    scrape_readawrite_full_novel(url, output)
import streamlit as st
import pandas as pd
import plotly.express as px

# --- ตั้งค่าหน้าเว็บให้ดูดีบนมือถือและคอมพิวเตอร์ ---
st.set_page_config(page_title="AI Smart Dormitory", layout="centered", initial_sidebar_state="collapsed")

st.title("⚡ AI Smart Dormitory")
st.markdown("ผู้ช่วยส่วนตัว คอยเตือนและวางแผนค่าไฟให้คุณเงินเหลือถึงสิ้นเดือน!")

# --- 1. ข้อมูลห้องของคุณ (User Input) ---
st.header("📝 1. ข้อมูลห้องและพฤติกรรมของคุณ")

# ให้ตั้งงบ
budget = st.number_input("💸 ตั้งงบค่าไฟเดือนนี้ที่คุณต้องการ (บาท):", min_value=100, value=1000, step=100)

# ฐานข้อมูล "สเปคการกินไฟ" (หน่วย: kWh ต่อ 1 ชั่วโมง) ครบ 20 ชิ้น
appliance_kwh_per_hr = {
    "แอร์ 9000 BTU": 0.80,       
    "แอร์ 12000 BTU": 1.10,      
    "ตู้เย็น 5 คิว": 0.10,         
    "โน้ตบุ๊ก": 0.045,           
    "พัดลม": 0.05,             
    "ไมโครเวฟ": 0.80,          
    "กาต้มน้ำ": 1.50,            
    "ทีวี": 0.10,               
    "หม้ออบลมร้อน": 1.40,        
    "หม้อไฟฟ้าพกพา": 0.60,       
    "สายชาร์จแบต": 0.01,         
    "โคมไฟ LED": 0.005,        
    "ไดร์เป่าผม": 1.20,          
    "เครื่องหนีบผม": 0.05,        
    "เครื่องม้วนผม": 0.05,        
    "ไฟในห้อง": 0.04,           
    "เครื่องทำน้ำอุ่น": 3.50,
    "หม้อหุงข้าว": 0.60,         
    "เครื่องฟอกอากาศ": 0.04,      
    "นาฬิกาดิจิตอล": 0.002        
}

# ให้ผู้ใช้เลือกอุปกรณ์ที่มีในห้อง
selected_appliances = st.multiselect(
    "🔌 เลือกเครื่องใช้ไฟฟ้าที่มีในห้อง:",
    options=list(appliance_kwh_per_hr.keys()),
    default=["แอร์ 9000 BTU", "ตู้เย็น 5 คิว", "พัดลม", "ไฟในห้อง", "เครื่องฟอกอากาศ"]
)

# --- 2. ถามจำนวนและเวลาการใช้งาน (ระบบ 2 คอลัมน์) ---
st.subheader("⏱️ มีกี่ตัว? และเปิดวันละเท่าไหร่?")
user_usage_data = {}

# กลุ่มอุปกรณ์ที่ใช้งานเป็น "นาที"
minute_appliances = [
    "ไมโครเวฟ", "กาต้มน้ำ", "หม้ออบลมร้อน", "หม้อไฟฟ้าพกพา", 
    "ไดร์เป่าผม", "เครื่องหนีบผม", "เครื่องม้วนผม", "เครื่องทำน้ำอุ่น", "หม้อหุงข้าว"
]

if selected_appliances:
    for app in selected_appliances:
        # แบ่งหน้าจอเป็น 2 ฝั่ง: ซ้าย(จำนวน) ขวา(เวลา)
        col1, col2 = st.columns([1.2, 2])
        
        with col1:
            # ช่องกรอกจำนวน
            qty = st.number_input(f"จำนวน (ตัว/เครื่อง)", min_value=1, value=1, key=f"qty_{app}", help=f"ใส่จำนวน {app}")
            
        with col2:
            # ช่องเลือกเวลา แยกตามพฤติกรรมการใช้งาน
            if app in ["ตู้เย็น 5 คิว", "นาฬิกาดิจิตอล"]:
                st.info(f"⏳ {app}: เสียบปลั๊ก 24 ชม.")
                hours = 24
            elif app in minute_appliances:
                mins = st.slider(f"⏱️ {app} (นาที/ตัว)", 0, 60, 15, step=5, key=f"time_{app}")
                hours = mins / 60
            else:
                hours = st.slider(f"⏱️ {app} (ชั่วโมง/ตัว)", 0, 24, 4, key=f"time_{app}")
        
        # บันทึกข้อมูลลงระบบ
        user_usage_data[app] = {"qty": qty, "hours": hours}

    st.divider()
    
    # --- 3. หน้าจอวิเคราะห์ค่าไฟ ---
    st.header("📊 2. สถานะการใช้ไฟของคุณ")
    
    # AI คำนวณสดๆ: (สเปคการกินไฟ x จำนวนตัว x เวลา)
    total_kwh_per_day = sum([
        appliance_kwh_per_hr[app] * data["qty"] * data["hours"] 
        for app, data in user_usage_data.items()
    ])
    
    cost_per_day = total_kwh_per_day * 7.0  # เรทหอพักหน่วยละ 7 บาท
    expected_monthly_cost = cost_per_day * 30

    # แสดงตัวเลขเปรียบเทียบ
    col1, col2 = st.columns(2)
    col1.metric("เป้าหมายของคุณ", f"{budget:,.0f} ฿")
    col2.metric("คาดการณ์ (จากพฤติกรรม)", f"{expected_monthly_cost:,.0f} ฿", 
                delta=f"{budget - expected_monthly_cost:,.0f} ฿", 
                delta_color="normal" if budget >= expected_monthly_cost else "inverse")

    # --- 4. AI Advisor (ระบบให้คำแนะนำ) ---
    st.header("🤖 AI Advisor (คำแนะนำวันนี้)")
    
    if expected_monthly_cost > budget:
        st.error(f"🚨 ทรงไม่ดีแล้ว! งบตั้งไว้ {budget:,.0f} ฿ แต่แนวโน้มเดือนนี้จะทะลุไปถึง {expected_monthly_cost:,.0f} ฿")
        
        if ("แอร์ 12000 BTU" in selected_appliances or "แอร์ 9000 BTU" in selected_appliances) and expected_monthly_cost > budget * 1.2:
            st.warning("💡 **AI แนะนำ:** คุณใช้แอร์หนักไปนิด ถ้าจะให้อยู่ในงบ คืนนี้ต้องตั้งเวลาปิดแอร์เร็วขึ้น 1-2 ชั่วโมง แล้วเปิดพัดลมช่วยนะ!")
        elif "เครื่องทำน้ำอุ่น" in selected_appliances and user_usage_data["เครื่องทำน้ำอุ่น"]["hours"] > 0.5:
            st.warning("💡 **AI แนะนำ:** อาบน้ำอุ่นนานไปหน่อยนะช่วงนี้ ลองอาบน้ำอุณหภูมิปกติสัปดาห์ละ 2-3 วันดู ช่วยดึงงบกลับมาได้เยอะเลย!")
        else:
            st.warning("💡 **AI แนะนำ:** ลองเช็กดูนะว่ามีอุปกรณ์ไหนเปิดทิ้งไว้หลายตัวเกินความจำเป็นไหม หรือลองลดเวลาการใช้งานลงนิดนึง")
    else:
        st.success("✅ โคตรตึง! แผนการใช้ไฟของคุณเป๊ะมาก สิ้นเดือนเงินเหลือไปกินชาบูแน่นอน!")

    # --- 5. กราฟพยากรณ์ Peak Time ---
    st.subheader("📈 วันนี้ไฟจะพีคตอนไหน?")
    st.caption("จำลองการใช้ไฟตลอด 24 ชั่วโมง เพื่อหลีกเลี่ยงช่วงเวลาที่ไฟตกหรือแย่งกันใช้")
    
    # สร้างข้อมูลจำลองสำหรับกราฟ (Mock Profile)
    hours_list = list(range(0, 24))
    base_usage = [0.2] * 24
    
    if "แอร์ 9000 BTU" in selected_appliances or "แอร์ 12000 BTU" in selected_appliances:
        for h in range(20, 24): base_usage[h] += 0.8
        for h in range(0, 6): base_usage[h] += 0.8
    if "เครื่องทำน้ำอุ่น" in selected_appliances or "ไมโครเวฟ" in selected_appliances:
        base_usage[7] += 1.0  # เช้า
        base_usage[19] += 1.0 # เย็น
        
    df_graph = pd.DataFrame({"เวลา": [f"{h:02d}:00" for h in hours_list], "การใช้ไฟ (หน่วย)": base_usage})
    
    fig = px.area(df_graph, x="เวลา", y="การใช้ไฟ (หน่วย)", markers=True, 
                  color_discrete_sequence=['#FF4B4B'])
    fig.update_layout(xaxis_title="เวลา", yaxis_title="หน่วย (kWh)", margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("👈 กรุณาเลือกเครื่องใช้ไฟฟ้าที่คุณมี เพื่อให้ AI เริ่มคำนวณและวางแผนให้ครับ")

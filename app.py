import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Follow Up Tentatif", page_icon="📋", layout="wide")

CSV_FILE = 'tentative_participants.csv'
PASSWORD = "PanitiaFST2026" # Anda bisa mengubah password ini nanti

if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

def login_screen():
    st.title("🔒 Login Panitia")
    with st.form("login_form"):
        password = st.text_input("Masukkan Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            if password == PASSWORD:
                st.session_state['authenticated'] = True
                st.rerun()
            else:
                st.error("Password salah!")

if not st.session_state['authenticated']:
    login_screen()
else:
    col1, col2 = st.columns([8, 1])
    with col1:
        st.title("📋 Follow Up Peserta Tentatif")
    with col2:
        st.write("") # Spacer
        if st.button("Logout"):
            st.session_state['authenticated'] = False
            st.rerun()
        
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE)
        
        # Tambahkan kolom baru jika belum ada
        if 'sudah_di_chat' not in df.columns:
            df['sudah_di_chat'] = False
            
        if 'link_wa' not in df.columns:
            df['link_wa'] = "https://wa.me/" + df['normalized_whatsapp_number'].astype(str)

        # ---------------------------
        # DASHBOARD METRICS
        # ---------------------------
        total_peserta = len(df)
        sudah_dihubungi = df['sudah_di_chat'].sum()
        hadir = len(df[df['attendance_status'] == 'yes'])
        tidak_hadir = len(df[df['attendance_status'] == 'no'])
        masih_tentatif = len(df[df['attendance_status'] == 'tentative'])
        
        st.markdown("### 📊 Statistik Follow Up")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Total Data", total_peserta)
        m2.metric("Sudah Dihubungi", f"{sudah_dihubungi} ({int(sudah_dihubungi/total_peserta*100) if total_peserta else 0}%)")
        m3.metric("Fix Hadir", hadir)
        m4.metric("Fix Tidak Hadir", tidak_hadir)
        m5.metric("Masih Tentatif", masih_tentatif)
        
        st.progress(sudah_dihubungi / total_peserta if total_peserta > 0 else 0)
        st.markdown("---")

        # ---------------------------
        # FILTER & PENCARIAN
        # ---------------------------
        st.markdown("### 🔍 Filter & Pencarian")
        f1, f2, f3 = st.columns(3)
        with f1:
            search_query = st.text_input("Cari Nama / No WA", "")
        with f2:
            filter_status = st.selectbox("Status Kehadiran", ["Semua", "tentative", "yes", "no"])
        with f3:
            filter_chat = st.selectbox("Status Chat", ["Semua", "Sudah", "Belum"])
            
        # Apply filters
        filtered_df = df.copy()
        
        if search_query:
            filtered_df = filtered_df[
                filtered_df['full_name'].str.contains(search_query, case=False, na=False) |
                filtered_df['whatsapp_number'].astype(str).str.contains(search_query, case=False, na=False)
            ]
            
        if filter_status != "Semua":
            filtered_df = filtered_df[filtered_df['attendance_status'] == filter_status]
            
        if filter_chat == "Sudah":
            filtered_df = filtered_df[filtered_df['sudah_di_chat'] == True]
        elif filter_chat == "Belum":
            filtered_df = filtered_df[filtered_df['sudah_di_chat'] == False]

        st.info("💡 **Tips:** Klik tombol **Chat Sekarang 💬** untuk mengirim pesan WA. Centang **Sudah Di Chat?** dan ubah **Status Kehadiran**, lalu klik tombol **Simpan Perubahan**.")
        
        # ---------------------------
        # DATA EDITOR
        # ---------------------------
        cols = ['full_name', 'whatsapp_number', 'link_wa', 'attendance_status', 'sudah_di_chat']
        
        edited_df = st.data_editor(
            filtered_df[cols],
            column_config={
                "full_name": st.column_config.TextColumn("Nama Lengkap", disabled=True),
                "whatsapp_number": st.column_config.TextColumn("No WhatsApp", disabled=True),
                "link_wa": st.column_config.LinkColumn("Chat WA", display_text="Chat Sekarang 💬", disabled=True),
                "attendance_status": st.column_config.SelectboxColumn(
                    "Status Kehadiran",
                    options=["tentative", "yes", "no"],
                    required=True,
                ),
                "sudah_di_chat": st.column_config.CheckboxColumn(
                    "Sudah Di Chat?",
                    default=False,
                )
            },
            disabled=["full_name", "whatsapp_number", "link_wa"],
            hide_index=True,
            use_container_width=True,
            height=400
        )
        
        if st.button("💾 Simpan Perubahan", type="primary"):
            # Update original dataframe based on filtered edit
            for index, row in edited_df.iterrows():
                df.at[index, 'attendance_status'] = row['attendance_status']
                df.at[index, 'sudah_di_chat'] = row['sudah_di_chat']
            
            df.to_csv(CSV_FILE, index=False)
            st.success("Data berhasil disimpan!")
            st.balloons()
            
        # ---------------------------
        # EXPORT DATA
        # ---------------------------
        st.markdown("---")
        st.markdown("### 📥 Export Data")
        csv_data = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Data Terbaru (CSV)",
            data=csv_data,
            file_name='update_tentative_participants.csv',
            mime='text/csv',
        )
            
    else:
        st.error(f"File {CSV_FILE} tidak ditemukan!")

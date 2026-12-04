"""CyberGuard – System Security & Hardware Monitoring Tool (Streamlit Dashboard)."""

from datetime import datetime
import pandas as pd
import streamlit as st

from database.db import get_recent_snapshots, init_db, log_snapshot
from modules.cpu_monitor import get_cpu_info, simulate_instruction_cycle
from modules.encryption_checker import check_disk_encryption
from modules.memory_monitor import get_memory_hierarchy, get_memory_info
from modules.os_inspector import get_os_info, get_top_processes
from modules.ransomware_simulator import (
    list_sandbox_files,
    reset_sandbox_samples,
    simulate_ransomware_decrypt,
    simulate_ransomware_encrypt,
)
from modules.report_generator import build_report_text, save_report
from modules.secure_deletion import create_demo_file, normal_delete, secure_delete
from modules.storage_analyzer import get_partitions, get_physical_disks

st.set_page_config(page_title="CyberGuard", page_icon="🛡️", layout="wide")
init_db()

# --- Custom Styling (Dark Navy Sidebar + Clean Light Card Canvas) ---
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; padding-bottom: 2rem; max-width: 1280px; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #0B1528 0%, #0F1E36 100%); }
    [data-testid="stSidebar"] * { color: #E2E8F0; }
    [data-testid="stSidebar"] .stRadio > div { gap: 0.35rem; }
    [data-testid="stSidebar"] .stRadio label {
        background: transparent; padding: 0.55rem 0.85rem; border-radius: 10px;
        transition: background 0.15s ease; width: 100%; cursor: pointer;
    }
    [data-testid="stSidebar"] .stRadio label:hover { background: rgba(59, 130, 246, 0.18); }
    [data-testid="stSidebar"] .stRadio label[data-baseweb="radio"] > div:first-child { display: none; }

    .cg-card {
        background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px;
        padding: 1.1rem 1.25rem; box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        margin-bottom: 0.9rem;
    }
    .cg-hero {
        background: linear-gradient(135deg, #0B2545 0%, #1D4ED8 100%);
        color: #FFFFFF; border-radius: 16px; padding: 1.5rem 1.75rem;
        box-shadow: 0 8px 20px rgba(29, 78, 216, 0.18); margin-bottom: 0.9rem;
    }
    .cg-hero h2 { margin: 0; font-size: 1.75rem; color: #FFFFFF; }
    .cg-hero p { margin: 0.35rem 0 0 0; color: #DBEAFE; font-size: 0.95rem; }
    .cg-label { font-size: 0.82rem; color: #64748B; font-weight: 600; margin-bottom: 0.2rem; }
    .cg-value { font-size: 1.65rem; font-weight: 700; color: #0F172A; line-height: 1.2; }
    .cg-sub { font-size: 0.8rem; color: #64748B; margin-top: 0.25rem; }
    .cg-pill {
        display: inline-block; padding: 0.2rem 0.65rem; border-radius: 999px;
        font-size: 0.78rem; font-weight: 600;
    }
    .pill-green { background: #DCFCE7; color: #15803D; }
    .pill-amber { background: #FEF3C7; color: #B45309; }
    .pill-blue { background: #DBEAFE; color: #1D4ED8; }
    .pill-red { background: #FEE2E2; color: #B91C1C; }
    .cg-kv { display: flex; justify-content: space-between; padding: 0.48rem 0; border-bottom: 1px solid #F1F5F9; font-size: 0.9rem; }
    .cg-kv:last-child { border-bottom: none; }
    .cg-k { color: #64748B; font-weight: 500; }
    .cg-v { color: #0F172A; font-weight: 600; text-align: right; }
    </style>
    """,
    unsafe_allow_html=True,
)


def svg_donut(percent: float, color: str = "#22C55E", size: int = 86, label: str | None = None) -> str:
    """Render a clean SVG circular progress ring."""
    pct = max(0.0, min(100.0, float(percent)))
    text = label if label is not None else f"{int(round(pct))}%"
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 36 36">'
        f'<path d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" '
        f'fill="none" stroke="#E2E8F0" stroke-width="3.2"/>'
        f'<path d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" '
        f'fill="none" stroke="{color}" stroke-width="3.2" stroke-linecap="round" '
        f'stroke-dasharray="{pct:.1f}, 100"/>'
        f'<text x="18" y="20.5" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0F172A">{text}</text>'
        f"</svg>"
    )


def calc_health_score(cpu_pct: float, ram_pct: float, disk_pct: float) -> int:
    """Compute a simple 0-100 system health score from resource utilization."""
    penalty = max(0.0, (cpu_pct - 60) * 0.3) + max(0.0, (ram_pct - 75) * 0.4) + max(0.0, (disk_pct - 80) * 0.5)
    return max(35, min(99, int(round(96 - penalty))))


PAGES = [
    "Dashboard",
    "CPU Monitor",
    "Memory Analysis",
    "Storage Analysis",
    "OS Inspection",
    "Encryption Checker",
    "Security Lab",
    "Reports",
]
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

# --- Sidebar ---
with st.sidebar:
    st.markdown(
        """
        <div style="padding: 0.4rem 0.4rem 1rem 0.4rem;">
            <div style="font-size: 1.35rem; font-weight: 800; color: #FFFFFF;">🛡️ CyberGuard</div>
            <div style="font-size: 0.78rem; color: #94A3B8; margin-top: 0.15rem;">
                System Security & Hardware Monitor
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    selected = st.radio("Navigation", PAGES, index=PAGES.index(st.session_state.page), label_visibility="collapsed")
    if selected != st.session_state.page:
        st.session_state.page = selected
        st.rerun()

page = st.session_state.page

# --- Top Header Bar ---
h_left, h_right = st.columns([3, 1])
with h_left:
    subtitles = {
        "Dashboard": "Real-time system overview and security status",
        "CPU Monitor": "Processor details, architecture, and live performance",
        "Memory Analysis": "RAM, ROM, cache, and memory hierarchy",
        "Storage Analysis": "Disk partitions, media type, and bus interface",
        "OS Inspection": "Operating system, boot status, and active processes",
        "Encryption Checker": "Disk encryption status (BitLocker / LUKS)",
        "Security Lab": "Controlled ransomware simulation & secure deletion demos",
        "Reports": "Complete system analysis and security report",
    }
    st.markdown(f"<h2 style='margin:0;'>{page}</h2><p style='color:#64748B;margin:0 0 0.9rem 0;'>{subtitles[page]}</p>", unsafe_allow_html=True)
with h_right:
    now_str = datetime.now().strftime("%b %d, %Y | %I:%M %p")
    st.markdown(
        f"<div style='text-align:right;margin-top:0.5rem;'><span class='cg-pill pill-blue'>🕒 {now_str}</span></div>",
        unsafe_allow_html=True,
    )

# ==============================================================================
# SLIDE 1: MINIMIZED DASHBOARD
# ==============================================================================
if page == "Dashboard":
    cpu = get_cpu_info()
    mem = get_memory_info()
    parts = get_partitions()
    os_info = get_os_info()
    enc = check_disk_encryption()

    main_disk = parts[0] if parts else {"percent": 0.0, "used_gb": 0.0, "total_gb": 0.0, "device": "N/A"}
    health = calc_health_score(cpu["usage_percent"], mem["percent"], main_disk["percent"])
    enc_ok = "on" in enc["summary"].lower() or "enabled" in enc["summary"].lower()

    # Row 1: Hero Banner + System Health
    hero_col, health_col = st.columns([2.2, 1])
    with hero_col:
        st.markdown(
            """
            <div class="cg-hero">
                <h2>🛡️ CyberGuard</h2>
                <p>System Security & Hardware Monitoring Tool — Live diagnostics & safe security labs</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with health_col:
        badge_cls = "pill-green" if health >= 80 else "pill-amber"
        badge_txt = "Secure" if health >= 80 else "Monitor"
        st.markdown(
            f"""
            <div class="cg-card" style="display:flex;align-items:center;gap:1rem;padding:1rem 1.2rem;">
                {svg_donut(health, "#22C55E" if health >= 80 else "#F59E0B")}
                <div>
                    <div style="font-weight:700;font-size:1.05rem;">System Health <span class="cg-pill {badge_cls}">{badge_txt}</span></div>
                    <div class="cg-sub">System is running normally.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Row 2: 4 KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        f"<div class='cg-card'><div class='cg-label'>🟦 CPU Usage</div>"
        f"<div class='cg-value'>{cpu['usage_percent']}%</div>"
        f"<div class='cg-sub'>{cpu['physical_cores']} Cores / {cpu['logical_cores']} Threads</div></div>",
        unsafe_allow_html=True,
    )
    k2.markdown(
        f"<div class='cg-card'><div class='cg-label'>🟪 Memory Usage</div>"
        f"<div class='cg-value'>{mem['percent']}%</div>"
        f"<div class='cg-sub'>{mem['used_gb']} GB / {mem['total_gb']} GB RAM</div></div>",
        unsafe_allow_html=True,
    )
    k3.markdown(
        f"<div class='cg-card'><div class='cg-label'>🟩 Storage Usage</div>"
        f"<div class='cg-value'>{main_disk['percent']}%</div>"
        f"<div class='cg-sub'>{main_disk['used_gb']} GB / {main_disk['total_gb']} GB ({main_disk['device']})</div></div>",
        unsafe_allow_html=True,
    )
    sec_pill = "<span class='cg-pill pill-green'>Protected</span>" if enc_ok else "<span class='cg-pill pill-amber'>Check Needed</span>"
    k4.markdown(
        f"<div class='cg-card'><div class='cg-label'>🛡️ Security Status</div>"
        f"<div style='margin:0.4rem 0;'>{sec_pill}</div>"
        f"<div class='cg-sub'>Secure Boot: {os_info['secure_boot'][:22]}</div></div>",
        unsafe_allow_html=True,
    )

    # Row 3: System Overview + Resource Utilization Chart + Quick Actions
    ov_col, ch_col, act_col = st.columns([1.15, 1.35, 0.95])
    with ov_col:
        disks = get_physical_disks()
        disk_desc = f"{disks[0].get('SizeGB', main_disk['total_gb'])} GB ({disks[0].get('MediaType', 'Disk')}, {disks[0].get('BusType', '')})" if disks else f"{main_disk['total_gb']} GB"
        st.markdown(
            f"""
            <div class="cg-card">
                <div style="font-weight:700;margin-bottom:0.5rem;">🖥️ System Overview</div>
                <div class="cg-kv"><span class="cg-k">Processor</span><span class="cg-v">{cpu['processor'][:26]}</span></div>
                <div class="cg-kv"><span class="cg-k">Total RAM</span><span class="cg-v">{mem['total_gb']} GB</span></div>
                <div class="cg-kv"><span class="cg-k">Storage</span><span class="cg-v">{disk_desc}</span></div>
                <div class="cg-kv"><span class="cg-k">OS</span><span class="cg-v">{os_info['system']} {os_info['release']} ({os_info['architecture']})</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with ch_col:
        st.markdown("<div class='cg-card'><div style='font-weight:700;margin-bottom:0.4rem;'>📊 Resource Utilization History</div>", unsafe_allow_html=True)
        history = get_recent_snapshots(limit=12)
        if history:
            df = pd.DataFrame(reversed(history))[["created_at", "cpu_percent", "ram_percent", "disk_percent"]].rename(
                columns={"cpu_percent": "CPU %", "ram_percent": "RAM %", "disk_percent": "Disk %"}
            ).set_index("created_at")
            st.line_chart(df, height=190)
        else:
            st.info("Click 'Save System Snapshot' to start plotting real history.")
        st.markdown("</div>", unsafe_allow_html=True)

    with act_col:
        st.markdown("<div class='cg-card'><div style='font-weight:700;margin-bottom:0.6rem;'>⚡ Quick Actions</div>", unsafe_allow_html=True)
        if st.button("▶ Save System Snapshot", use_container_width=True, type="primary"):
            log_snapshot(
                cpu["usage_percent"],
                mem["percent"],
                mem["used_gb"],
                mem["total_gb"],
                main_disk["percent"],
                f"{os_info['system']} {os_info['release']}",
                enc["summary"],
            )
            st.rerun()
        if st.button("📄 Open Security Report", use_container_width=True):
            st.session_state.page = "Reports"
            st.rerun()
        if st.button("🔒 Check Disk Encryption", use_container_width=True):
            st.session_state.page = "Encryption Checker"
            st.rerun()
        if st.button("🧪 Open Security Lab", use_container_width=True):
            st.session_state.page = "Security Lab"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# ==============================================================================
# SLIDE 2: CPU MONITOR
# ==============================================================================
elif page == "CPU Monitor":
    cpu = get_cpu_info()
    c1, c2 = st.columns([2, 1])
    with c1:
        st.markdown(
            f"""
            <div class="cg-card">
                <div style="font-weight:700;font-size:1.1rem;">{cpu['processor']}</div>
                <div class="cg-sub">{cpu['physical_cores']} Physical Cores | {cpu['logical_cores']} Logical Threads | Clock: {cpu['current_mhz']} MHz ({cpu['architecture']})</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.bar_chart(cpu["per_core_percent"], height=210)
    with c2:
        st.markdown(
            f"""
            <div class="cg-card" style="text-align:center;">
                {svg_donut(cpu['usage_percent'], "#2563EB", size=115)}
                <div style="font-weight:700;margin-top:0.5rem;">Live CPU Usage</div>
                <div class="cg-sub">Per-core load shown on the left</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("CPU Architecture & Instruction Cycle")
    a1, a2, a3 = st.columns(3)
    a1.markdown("<div class='cg-card'><b>🧮 ALU</b><div class='cg-sub'>Arithmetic & Logic Unit (+, -, AND, OR, NOT)</div></div>", unsafe_allow_html=True)
    a2.markdown("<div class='cg-card'><b>🎛️ Control Unit (CU)</b><div class='cg-sub'>Directs operations & decodes instructions</div></div>", unsafe_allow_html=True)
    a3.markdown("<div class='cg-card'><b>⚡ Registers</b><div class='cg-sub'>Fastest, smallest storage inside CPU</div></div>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    val_a = col_a.number_input("Register R1", value=12, step=1)
    val_b = col_b.number_input("Register R2", value=5, step=1)
    for step in simulate_instruction_cycle(int(val_a), int(val_b)):
        st.markdown(f"<div class='cg-card'><b>{step['stage']}</b> <span class='cg-pill pill-blue'>{step['component']}</span><div class='cg-sub'>{step['detail']}</div></div>", unsafe_allow_html=True)

# ==============================================================================
# SLIDE 3: MEMORY ANALYSIS
# ==============================================================================
elif page == "Memory Analysis":
    mem = get_memory_info()
    left, right = st.columns([1, 1.3])
    with left:
        st.markdown(
            f"""
            <div class="cg-card" style="display:flex;align-items:center;gap:1.5rem;">
                {svg_donut(mem['percent'], "#7C3AED", size=120)}
                <div style="flex:1;">
                    <div class="cg-kv"><span class="cg-k">Total RAM (DRAM)</span><span class="cg-v">{mem['total_gb']} GB</span></div>
                    <div class="cg-kv"><span class="cg-k">Used RAM</span><span class="cg-v">{mem['used_gb']} GB</span></div>
                    <div class="cg-kv"><span class="cg-k">Available RAM</span><span class="cg-v">{mem['available_gb']} GB</span></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.info("RAM is **volatile** (data is lost on power-off). ROM/Flash and SSD/HDD are **non-volatile**.")
    with right:
        st.markdown("<div class='cg-card'><div style='font-weight:700;margin-bottom:0.5rem;'>🏛️ Memory Hierarchy</div>", unsafe_allow_html=True)
        st.table(get_memory_hierarchy())
        st.markdown("</div>", unsafe_allow_html=True)

# ==============================================================================
# SLIDE 4: STORAGE ANALYSIS
# ==============================================================================
elif page == "Storage Analysis":
    st.subheader("Logical Drives & Partitions")
    for p in get_partitions():
        st.markdown(
            f"""
            <div class="cg-card">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <b>💾 {p['device']} ({p['fstype']})</b>
                    <span class="cg-pill pill-green">{p['percent']}% Used</span>
                </div>
                <div class="cg-sub">Total: {p['total_gb']} GB | Used: {p['used_gb']} GB | Free: {p['free_gb']} GB</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(min(int(p["percent"]), 100))

    st.subheader("Physical Disk Hardware (SSD / HDD & Bus Interface)")
    disks = get_physical_disks()
    if disks:
        for d in disks:
            st.markdown(
                f"""
                <div class="cg-card" style="display:flex;justify-content:space-between;align-items:center;">
                    <div><b>{d.get('FriendlyName', 'Unknown Disk')}</b><div class="cg-sub">Capacity: {d.get('SizeGB', '?')} GB</div></div>
                    <div><span class="cg-pill pill-blue">{d.get('MediaType', '?')} ({d.get('BusType', '?')})</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.info("**M.2** is a physical form factor; **NVMe** (over PCIe) and **SATA** are storage interfaces/protocols.")

# ==============================================================================
# SLIDE 5: OS INSPECTION
# ==============================================================================
elif page == "OS Inspection":
    os_info = get_os_info()
    c1, c2 = st.columns([1, 1.4])
    with c1:
        st.markdown(
            f"""
            <div class="cg-card">
                <div style="font-weight:700;font-size:1.1rem;margin-bottom:0.6rem;">🪟 {os_info['system']} {os_info['release']}</div>
                <div class="cg-kv"><span class="cg-k">Architecture</span><span class="cg-v">{os_info['architecture']}</span></div>
                <div class="cg-kv"><span class="cg-k">OS Build</span><span class="cg-v">{os_info['version']}</span></div>
                <div class="cg-kv"><span class="cg-k">Hostname</span><span class="cg-v">{os_info['hostname']}</span></div>
                <div class="cg-kv"><span class="cg-k">Last Boot</span><span class="cg-v">{os_info['boot_time']}</span></div>
                <div class="cg-kv"><span class="cg-k">Secure Boot</span><span class="cg-v">{os_info['secure_boot']}</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown("<div class='cg-card'><div style='font-weight:700;margin-bottom:0.4rem;'>⚙️ Top Running Processes (Program → RAM Process)</div>", unsafe_allow_html=True)
        st.dataframe(get_top_processes(limit=10), use_container_width=True, height=260)
        st.markdown("</div>", unsafe_allow_html=True)

# ==============================================================================
# SLIDE 6: ENCRYPTION CHECKER
# ==============================================================================
elif page == "Encryption Checker":
    enc = check_disk_encryption()
    c1, c2 = st.columns(2)
    with c1:
        is_win = enc["platform"] == "Windows"
        pill = "pill-green" if "on" in enc["summary"].lower() else "pill-amber"
        st.markdown(
            f"""
            <div class="cg-card">
                <div style="font-weight:700;font-size:1.05rem;">🔒 BitLocker (Windows)</div>
                <div style="margin:0.5rem 0;"><span class="cg-pill {pill}">{enc['summary'] if is_win else 'Windows Only'}</span></div>
                <div class="cg-sub">Protects persistent storage against offline physical theft.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="cg-card">
                <div style="font-weight:700;font-size:1.05rem;">🐧 LUKS (Linux)</div>
                <div style="margin:0.5rem 0;"><span class="cg-pill pill-blue">dm-crypt / LUKS</span></div>
                <div class="cg-sub">Standard full-disk encryption on Linux (checked via <code>lsblk -f</code> or <code>cryptsetup</code>).</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    if enc["raw_output"]:
        with st.expander("View Raw System Output"):
            st.code(enc["raw_output"])

# ==============================================================================
# SLIDE 7: SECURITY LAB (Ransomware + Secure Deletion)
# ==============================================================================
elif page == "Security Lab":
    tab1, tab2 = st.tabs(["🧪 Ransomware Simulation (Safe)", "🗑️ Secure File Deletion"])

    with tab1:
        st.warning("Controlled simulation strictly inside `CyberGuard/sandbox/`. No real user files are affected.")
        b1, b2, b3 = st.columns(3)
        if b1.button("1. Create / Reset Test Files", use_container_width=True):
            reset_sandbox_samples()
            st.success("Sample .txt files ready in sandbox/.")
        if b2.button("2. Simulate Encryption", use_container_width=True, type="primary"):
            locked = simulate_ransomware_encrypt()
            st.error(f"Encrypted: {', '.join(locked)}" if locked else "No .txt files to encrypt.")
        if b3.button("3. Recover Files", use_container_width=True):
            rec = simulate_ransomware_decrypt()
            st.success(f"Recovered: {', '.join(rec)}" if rec else "No .locked files found.")

        files = list_sandbox_files()
        if files:
            st.dataframe(files, use_container_width=True)
        else:
            st.info("Sandbox is empty. Click '1. Create / Reset Test Files'.")

    with tab2:
        d1, d2 = st.columns(2)
        d1.markdown("<div class='cg-card'><span class='cg-pill pill-red'>Normal Deletion</span><div class='cg-sub' style='margin-top:0.5rem;'>Removes only the file index pointer. Raw bytes stay on disk until overwritten.</div></div>", unsafe_allow_html=True)
        d2.markdown("<div class='cg-card'><span class='cg-pill pill-green'>Secure Deletion</span><div class='cg-sub' style='margin-top:0.5rem;'>Overwrites file bytes (0x00, 0xFF, random) before unlinking. (Note: SSD wear-leveling requires full-disk encryption.)</div></div>", unsafe_allow_html=True)

        x1, x2, x3 = st.columns(3)
        if x1.button("Create `secret_demo.txt`", use_container_width=True):
            st.success(f"Created {create_demo_file().name} in sandbox/.")
        if x2.button("Run Normal Delete", use_container_width=True):
            st.warning(normal_delete())
        if x3.button("Run Secure Delete (3-Pass)", use_container_width=True, type="primary"):
            st.success(secure_delete(passes=3))

# ==============================================================================
# SLIDE 8: SYSTEM REPORT
# ==============================================================================
elif page == "Reports":
    report_text = build_report_text()
    st.markdown(
        """
        <div class="cg-card">
            <div style="font-weight:700;margin-bottom:0.4rem;">📋 Included in System Security Report</div>
            <div class="cg-sub">✅ Hardware & CPU Architecture &nbsp;|&nbsp; ✅ Memory Analysis &nbsp;|&nbsp; ✅ Storage & Bus Interface &nbsp;|&nbsp; ✅ OS & Secure Boot &nbsp;|&nbsp; ✅ Disk Encryption</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)
    if c1.button("💾 Save Report to `reports/`", use_container_width=True):
        path, _ = save_report()
        st.success(f"Saved to {path}")
    c2.download_button("⬇️ Download Report (.txt)", data=report_text, file_name="cyberguard_report.txt", mime="text/plain", use_container_width=True)
    st.code(report_text, language="text")

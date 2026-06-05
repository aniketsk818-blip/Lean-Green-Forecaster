import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================
st.set_page_config(page_title="Thesis DES Parametric Engine", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #F8F9FA; color: #212529; }
    .card { background-color: #FFFFFF; border-radius: 8px; padding: 20px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05); border: 1px solid #E9ECEF; margin-bottom: 20px; }
    .kpi-title { font-size: 15px; color: #0F2942; text-transform: uppercase; font-weight: 700; }
    .kpi-bau { font-size: 26px; font-weight: 700; color: #DC3545; }
    .kpi-lean { font-size: 26px; font-weight: 700; color: #198754; }
    .kpi-label { font-size: 12px; color: #6C757D; font-weight: 600; letter-spacing: 0.5px; margin-top: 10px; }
    .section-header { font-size: 20px; font-weight: 600; color: #0F2942; border-bottom: 2px solid #E9ECEF; padding-bottom: 5px; margin-bottom: 15px; margin-top: 10px;}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. STATIC PROJECT GEOMETRY 
# ==========================================
project_baselines = {
    "Project1.xlsx": {"piles": 522.2, "exc_vol": 143097.5, "conc_vol": 205380.0, "steel": 27579.6, "shuttering": 1016705.7, "plaster": 954019.5, "screed": 245319.3, "mep": 3456.0},
    "Project2.xlsx": {"piles": 541.1, "exc_vol": 129649.7, "conc_vol": 101430.0, "steel": 13620.6, "shuttering": 502115.4, "plaster": 471153.8, "screed": 121153.8, "mep": 1536.0},
    "Project3.xlsx": {"piles": 413.3, "exc_vol": 92985.8,  "conc_vol": 154140.0, "steel": 20698.8, "shuttering": 763049.1, "plaster": 715997.8, "screed": 184113.7, "mep": 2240.0}
}

# ==========================================
# 3. SIDEBAR CONTROLS
# ==========================================
st.sidebar.title("Operational DES Engine")
selected_proj = st.sidebar.selectbox("Select Project Scope:", list(project_baselines.keys()))
base = project_baselines[selected_proj]

with st.sidebar.expander("Scope Geometry Adjustments", expanded=False):
    live_piles = st.number_input("Total Foundation Piles (Nos)", value=float(base['piles']))
    live_exc = st.number_input("Excavation Qty (m³)", value=float(base['exc_vol']))
    live_conc = st.number_input("RCC Concrete Qty (m³)", value=float(base['conc_vol']))
    live_steel = st.number_input("Reinforcement Steel (MT)", value=float(base['steel']))
    live_shut = st.number_input("Shuttering Area (m²)", value=float(base['shuttering']))
    live_plaster = st.number_input("Base Plaster Mortar Area (m²)", value=float(base['plaster']))
    live_screed = st.number_input("Base Screed & Tile Area (m²)", value=float(base['screed']))
    live_mep = st.number_input("MEP Shaft Works (Rmts)", value=float(base['mep']))

scope = {'piles': live_piles, 'exc_vol': live_exc, 'conc_vol': live_conc, 'steel': live_steel, 
         'shuttering': live_shut, 'plaster': live_plaster, 'screed': live_screed, 'mep': live_mep}

# ==========================================
# 4. DETERMINISTIC ENGINE
# ==========================================
@st.cache_data
def extract_baseline_data(proj_prefix):
    excel_file = f"{proj_prefix}"
    csv_p = f"{proj_prefix} - Piling.csv"
    csv_e = f"{proj_prefix} - Excavation.csv"
    csv_r = f"{proj_prefix} - RCC.csv"
    csv_f = f"{proj_prefix} - Finishes & MEP.csv"
    
    data = {}
    try:
        if os.path.exists(csv_p):
            df_p = pd.read_csv(csv_p, header=None)
            df_e = pd.read_csv(csv_e, header=None)
            df_r = pd.read_csv(csv_r, header=None)
            df_f = pd.read_csv(csv_f, header=None)
        else:
            df_p = pd.read_excel(excel_file, sheet_name="Piling", header=None)
            df_e = pd.read_excel(excel_file, sheet_name="Excavation", header=None)
            df_r = pd.read_excel(excel_file, sheet_name="RCC", header=None)
            df_f = pd.read_excel(excel_file, sheet_name="Finishes & MEP", header=None)
        
        def get_vals(df, keyword):
            keyword = str(keyword).lower().strip()
            for i in range(len(df)):
                for j in range(len(df.columns)):
                    if keyword in str(df.iloc[i, j]).lower().strip():
                        nums = []
                        for col in range(j+1, len(df.columns)):
                            try:
                                val = str(df.iloc[i, col]).replace(',', '').strip()
                                nums.append(float(val))
                                if len(nums) == 2: return nums[0], nums[1]
                            except: pass
                        if len(nums) == 1: return nums[0], 0.0
            return 0.0, 0.0

        def get_single(df, keyword):
            keyword = str(keyword).lower().strip()
            for i in range(len(df)):
                for j in range(len(df.columns)):
                    if keyword in str(df.iloc[i, j]).lower().strip():
                        for col in range(j+1, len(df.columns)):
                            try:
                                return float(str(df.iloc[i, col]).replace(',', '').strip())
                            except: pass
            return 0.0

        data['p_bau'], data['p_lean'] = get_vals(df_p, "total carbon (tonnes)")
        data['e_bau'], data['e_lean'] = get_vals(df_e, "total carbon (tonnes)")
        data['r_bau'], data['r_lean'] = get_vals(df_r, "total rcc footprint")
        data['f_bau'], data['f_lean'] = get_vals(df_f, "total finishing carbon")
        
        data['p_days_bau'], data['p_days_lean'] = get_vals(df_p, "final total days")
        if data['p_days_bau'] == 0: data['p_days_bau'], data['p_days_lean'] = get_vals(df_p, "uncrashed total days")
        
        data['e_days_bau'], data['e_days_lean'] = get_vals(df_e, "total calendar days")
        
        data['r_days_bau'], data['r_days_lean'] = get_vals(df_r, "total duration")
        if data['r_days_bau'] == 0: data['r_days_bau'], data['r_days_lean'] = 1584.0, 1080.0
            
        data['f_days_bau'], data['f_days_lean'] = get_vals(df_f, "finishing duration post-rcc")
        if data['f_days_bau'] == 0: data['f_days_bau'], data['f_days_lean'] = 600.0, 420.0
        
        return data
    except Exception as e:
        return f"Error: Cannot read files for {proj_prefix}. Details: {e}"

data = extract_baseline_data(selected_proj)

if isinstance(data, dict):
    with st.sidebar.expander("Phase 1: Shore Piling Levers", expanded=False):
        st.markdown("**Lean Strategy Toggles**")
        p_vsm = st.checkbox("Execute Piling Value Stream Mapping (VSM)?", value=False)
        p_jit = st.checkbox("Execute Piling Just-In-Time Concrete (JIT)?", value=False)
        p_par = st.checkbox("Execute Concurrent Parallel Twin-Rigs?", value=False)
        st.markdown("**Duration Levers (Mins/Pile)**")
        p_pos = st.slider("Rig Positioning", 10.0, 50.0, 35.0)
        p_soil = st.slider("Boring (0-8m Soil)", 20.0, 80.0, 55.0)
        p_rock = st.slider("Boring (8-18m Rock)", 60.0, 200.0, 125.0)
        p_flush = st.slider("Cleaning & Flushing", 15.0, 60.0, 40.0)
        p_cage = st.slider("Cage Lowering", 15.0, 60.0, 45.0)
        p_wait = st.slider("RMC Wait Lag", 15.0, 120.0, 90.0)
        p_conc = st.slider("Concreting Work", 30.0, 100.0, 65.0)
        p_shift = st.slider("Rig Shifting", 10.0, 60.0, 40.0)

    with st.sidebar.expander("Phase 2: Mass Excavation Levers", expanded=False):
        st.markdown("**Lean Strategy Toggles**")
        e_vsm = st.checkbox("Execute Haul Route Optimization (VSM)?", value=False)
        e_jit = st.checkbox("Execute Tipper Fleet Balancing (JIT)?", value=False)
        st.markdown("**Duration Levers (Mins/Trip)**")
        e_in = st.slider("Inbound Positioning", 1.0, 15.0, 8.0, step=0.5)
        e_load = st.slider("Shovel Loading Time", 2.0, 15.0, 6.0, step=0.5)
        e_out = st.slider("Outbound Positioning", 1.0, 15.0, 10.0, step=0.5)
        e_idle = st.slider("Idle Wait Waste", 1.0, 30.0, 13.24, step=0.01)

    with st.sidebar.expander("Phase 3: RCC Levers", expanded=False):
        st.markdown("**Lean Strategy Toggles**")
        r_jit = st.checkbox("Execute JIT RMC Balancing?", value=False)
        r_lean_yd = st.checkbox("Execute Lean Yard Prefabrication?", value=False)
        st.markdown("**Duration Levers**")
        r_dur_base = float(data['r_days_bau'])
        r_dur = st.slider("RCC Max Duration (Days)", min_value=r_dur_base * 0.5, max_value=r_dur_base * 1.5, value=r_dur_base, step=10.0)
        r_entry = st.slider("RMC Entry & Gate Process (Mins)", 1.0, 20.0, 10.0, step=0.5)
        r_queue = st.slider("RMC Queue & Parking (Mins)", 1.0, 30.0, 10.0, step=0.5)
        r_disc = st.slider("RMC Discharge (Mins)", 10.0, 45.0, 25.0, step=0.5)
        r_exit = st.slider("RMC Wash & Exit (Mins)", 5.0, 20.0, 10.0, step=0.5)

    with st.sidebar.expander("Phase 4: Finishes & MEP Levers", expanded=False):
        st.markdown("**Lean Strategy Toggles**")
        f_vsm = st.checkbox("Execute Industrialized Drywall (VSM)?", value=False)
        f_jit = st.checkbox("Execute Prefabricated Riser Kits (JIT)?", value=False)
        st.markdown("**Duration & Waste Levers**")
        f_dur_base = float(data['f_days_bau'])
        f_dur = st.slider("Net Isolated Finishing Duration Post-RCC (Days)", min_value=f_dur_base * 0.5, max_value=f_dur_base * 1.5, value=f_dur_base, step=10.0)
        f_plas_w = st.slider("Internal Plaster Mortar Waste Coefficient (%)", 2.0, 20.0, 12.5, step=0.5)
        f_scr_w = st.slider("Floor Screed & Tiling Scrap Loss Coefficient (%)", 2.0, 15.0, 8.0, step=0.5)
        f_mep_w = st.slider("Vertical MEP Shaft Rework/Clash Variance Rate (%)", 2.0, 15.0, 8.5, step=0.5)

def run_simulation(s, p_vsm, p_jit, p_par, p_pos, p_soil, p_rock, p_flush, p_cage, p_wait, p_conc, p_shift,
                   e_vsm, e_jit, e_in, e_load, e_out, e_idle,
                   r_jit, r_lean_yd, r_dur_val, r_entry, r_queue, r_disc, r_exit,
                   f_vsm, f_jit, f_dur_val, f_plas_w, f_scr_w, f_mep_w):
    
    if p_vsm: p_pos, p_flush, p_cage, p_shift = p_pos*0.7, p_flush*0.7, p_cage*0.7, p_shift*0.7
    if p_jit: p_wait = 36.0
    
    p_cycle = p_pos + p_soil + p_rock + p_flush + p_cage + p_wait + p_conc + p_shift
    p_piles_per_day = (540.0 / p_cycle) * 1.66
    p_days = s['piles'] / p_piles_per_day
    if p_par: p_days *= 0.85
    
    p_idle_lts = (s['piles'] * (p_cage + p_wait) / 60.0) * 6.5
    p_work_lts = s['piles'] * 93.5  
    p_carbon = ((p_idle_lts + p_work_lts) * 2.68 / 1000) + 0.54
    
    if e_vsm: e_in, e_out = 1.0, 1.0
    if e_jit: e_idle *= 0.20
    
    e_cycle = e_in + e_load + e_out + e_idle
    e_trips = s['exc_vol'] / 10.0
    e_trips_per_day = (540.0 / e_cycle) * 2.0
    e_days = e_trips / e_trips_per_day
    
    e_dig_fuel = s['exc_vol'] * 0.3125 
    e_haul_fuel = e_trips * 5.0
    e_idle_fuel = (e_trips * e_idle / 60.0) * 4.5
    e_carbon = ((e_dig_fuel + e_haul_fuel + e_idle_fuel) * 2.68 / 1000) + (e_days * 15.0 * 0.82 / 1000)

    if r_jit: r_dur_val *= 0.85
    r_trips = s['conc_vol'] / 6.0
    rmc_cycle = r_entry + r_queue + r_disc + r_exit
    r_site_fuel = (r_trips * rmc_cycle / 60.0) * 2.5
    r_trans_fuel = r_trips * 5.0
    
    steel_eff = 1.8 if r_lean_yd else 3.5
    r_elec = (s['steel'] * steel_eff) + (s['conc_vol'] * 1.4222) + (202.5 * r_dur_val)
    r_carbon = ((r_site_fuel + r_trans_fuel) * 2.68 / 1000) + (r_elec * 0.82 / 1000)
    
    if f_vsm: 
        f_dur_val *= 0.70
        f_plas_w *= 0.35 
    
    hoist_draw = 263.25 if f_jit else 405.0 
    f_elec = f_dur_val * hoist_draw
    
    f_plas_carb = s['plaster'] * (f_plas_w / 100.0) * 0.015
    f_scr_carb = s['screed'] * (f_scr_w / 100.0) * 0.02
    f_til_carb = s['screed'] * ((f_scr_w * 1.25) / 100.0) * 0.03 
    f_mep_carb = s['mep'] * (f_mep_w / 100.0) * 0.04
    
    f_carbon = (f_elec * 0.82 / 1000) + f_plas_carb + f_scr_carb + f_til_carb + f_mep_carb

    return p_days, e_days, r_dur_val, f_dur_val, p_carbon, e_carbon, r_carbon, f_carbon

if isinstance(data, dict):
    a_p_days, a_e_days, a_r_days, a_f_days, a_p_carb, a_e_carb, a_r_carb, a_f_carb = run_simulation(
        scope, False, False, False, 35.0, 55.0, 125.0, 40.0, 45.0, 90.0, 65.0, 40.0,
        False, False, 8.0, 6.0, 10.0, 13.24,
        False, False, float(data['r_days_bau']), 10.0, 10.0, 25.0, 10.0,
        False, False, float(data['f_days_bau']), 12.5, 8.0, 8.5
    )

    b_p_days, b_e_days, b_r_days, b_f_days, b_p_carb, b_e_carb, b_r_carb, b_f_carb = run_simulation(
        scope, p_vsm, p_jit, p_par, p_pos, p_soil, p_rock, p_flush, p_cage, p_wait, p_conc, p_shift,
        e_vsm, e_jit, e_in, e_load, e_out, e_idle,
        r_jit, r_lean_yd, r_dur, r_entry, r_queue, r_disc, r_exit,
        f_vsm, f_jit, f_dur, f_plas_w, f_scr_w, f_mep_w
    )

    total_days_a = a_p_days + a_e_days + a_r_days + a_f_days
    total_carb_a = a_p_carb + a_e_carb + a_r_carb + a_f_carb
    total_days_b = b_p_days + b_e_days + b_r_days + b_f_days
    total_carb_b = b_p_carb + b_e_carb + b_r_carb + b_f_carb

    def var_html(lean, bau):
        if bau == 0: return ""
        var = ((lean - bau) / bau) * 100
        if abs(var) < 0.01: return f'<span style="color: #6C757D; font-size: 14px; margin-left: 8px;">(0.0%)</span>'
        color = "#198754" if var < 0 else "#DC3545"
        arrow = "↓" if var < 0 else "↑"
        return f'<span style="color: {color}; font-size: 14px; margin-left: 8px;">({arrow} {abs(var):.1f}%)</span>'

    # ==========================================
    # 5. DASHBOARD LAYOUT & GRAPHS
    # ==========================================
    # This line uses replace to strip out the .xlsx for a cleaner executive look
    st.title(f"Operational Baseline vs. Lean Optimization: {selected_proj.replace('.xlsx', '')}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'''
        <div class="card">
            <div class="kpi-title">Forecast A (Completed Project Logic)</div>
            <hr style="margin: 10px 0; border-color: #E9ECEF;">
            <div style="margin-bottom: 12px;">
                <div style="font-size: 12px; color: #6C757D;">TOTAL CARBON FOOTPRINT</div>
                <div class="kpi-bau">{total_carb_a:,.1f} T</div>
            </div>
            <div>
                <div style="font-size: 12px; color: #6C757D;">TOTAL ACTIVE SCHEDULE</div>
                <div class="kpi-bau">{total_days_a:,.0f} Days</div>
            </div>
        </div>
        ''', unsafe_allow_html=True)
        
    with col2:
        st.markdown(f'''
        <div class="card">
            <div class="kpi-title">Forecast B (Live Scope + Lean Toggles)</div>
            <hr style="margin: 10px 0; border-color: #E9ECEF;">
            <div style="margin-bottom: 12px;">
                <div style="font-size: 12px; color: #6C757D;">TOTAL CARBON FOOTPRINT</div>
                <div class="kpi-lean">{total_carb_b:,.1f} T {var_html(total_carb_b, total_carb_a)}</div>
            </div>
            <div>
                <div style="font-size: 12px; color: #6C757D;">TOTAL ACTIVE SCHEDULE</div>
                <div class="kpi-lean">{total_days_b:,.0f} Days {var_html(total_days_b, total_days_a)}</div>
            </div>
        </div>
        ''', unsafe_allow_html=True)

    st.markdown('<div class="section-header">Macro Project Comparison</div>', unsafe_allow_html=True)
    fig_comp = go.Figure(data=[
        go.Bar(name='Forecast A (BAU Logic)', x=["Total Carbon"], y=[total_carb_a], marker_color='#DC3545', width=0.4, text=[f"{total_carb_a:,.0f} T"], textposition='auto'),
        go.Bar(name='Forecast B (Lean Targets)', x=["Total Carbon"], y=[total_carb_b], marker_color='#198754', width=0.4, text=[f"{total_carb_b:,.0f} T"], textposition='auto')
    ])
    fig_comp.update_layout(barmode='group', template='plotly_white', height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5))
    st.plotly_chart(fig_comp, use_container_width=True)

    phases = ["Deep Piling", "Mass Excavation", "RCC Superstructure", "Finishes & MEP"]

    st.markdown('<div class="section-header">Item-Wise Phase Analytics</div>', unsafe_allow_html=True)
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        fig_dur = go.Figure(data=[
            go.Bar(name='BAU Days', x=phases, y=[a_p_days, a_e_days, a_r_days, a_f_days], marker_color='#DC3545'),
            go.Bar(name='Lean Days', x=phases, y=[b_p_days, b_e_days, b_r_days, b_f_days], marker_color='#198754')
        ])
        fig_dur.update_layout(title="Active Duration (Days)", barmode='group', template='plotly_white', height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5))
        st.plotly_chart(fig_dur, use_container_width=True)

    with chart_col2:
        fig_carb = go.Figure(data=[
            go.Bar(name='BAU Tonnes', x=phases, y=[a_p_carb, a_e_carb, a_r_carb, a_f_carb], marker_color='#DC3545'),
            go.Bar(name='Lean Tonnes', x=phases, y=[b_p_carb, b_e_carb, b_r_carb, b_f_carb], marker_color='#198754')
        ])
        fig_carb.update_layout(title="Carbon Emissions (Tonnes CO₂e)", barmode='group', template='plotly_white', height=350, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5))
        st.plotly_chart(fig_carb, use_container_width=True)

    st.markdown('<div class="section-header">Item-Wise Data Matrices</div>', unsafe_allow_html=True)
    df_dur_table = pd.DataFrame({
        "Construction Phase": phases,
        "Forecast A (BAU Days)": [a_p_days, a_e_days, a_r_days, a_f_days],
        "Forecast B (Lean Days)": [b_p_days, b_e_days, b_r_days, b_f_days],
        "% Mitigated": [
            ((b_p_days - a_p_days) / a_p_days) * 100 if a_p_days else 0,
            ((b_e_days - a_e_days) / a_e_days) * 100 if a_e_days else 0,
            ((b_r_days - a_r_days) / a_r_days) * 100 if a_r_days else 0,
            ((b_f_days - a_f_days) / a_f_days) * 100 if a_f_days else 0
        ]
    })

    df_carb_table = pd.DataFrame({
        "Construction Phase": phases,
        "Forecast A (BAU Tonnes)": [a_p_carb, a_e_carb, a_r_carb, a_f_carb],
        "Forecast B (Lean Tonnes)": [b_p_carb, b_e_carb, b_r_carb, b_f_carb],
        "% Mitigated": [
            ((b_p_carb - a_p_carb) / a_p_carb) * 100 if a_p_carb else 0,
            ((b_e_carb - a_e_carb) / a_e_carb) * 100 if a_e_carb else 0,
            ((b_r_carb - a_r_carb) / a_r_carb) * 100 if a_r_carb else 0,
            ((b_f_carb - a_f_carb) / a_f_carb) * 100 if a_f_carb else 0
        ]
    })

    mat_col1, mat_col2 = st.columns(2)
    with mat_col1:
        st.dataframe(df_dur_table.style.format({"Forecast A (BAU Days)": "{:,.1f}", "Forecast B (Lean Days)": "{:,.1f}", "% Mitigated": "{:+,.1f}%"}).map(lambda x: 'color: #198754; font-weight: bold' if isinstance(x, float) and x < -0.01 else ('color: #DC3545; font-weight: bold' if isinstance(x, float) and x > 0.01 else 'color: #6C757D'), subset=["% Mitigated"]), use_container_width=True)

    with mat_col2:
        st.dataframe(df_carb_table.style.format({"Forecast A (BAU Tonnes)": "{:,.2f}", "Forecast B (Lean Tonnes)": "{:,.2f}", "% Mitigated": "{:+,.1f}%"}).map(lambda x: 'color: #198754; font-weight: bold' if isinstance(x, float) and x < -0.01 else ('color: #DC3545; font-weight: bold' if isinstance(x, float) and x > 0.01 else 'color: #6C757D'), subset=["% Mitigated"]), use_container_width=True)

    # --- DYNAMIC QUANTIFIABLE DIAGNOSTICS ---
    st.markdown('<div class="section-header">Dynamic Unit-Rate & Lean Impact Diagnostics</div>', unsafe_allow_html=True)
    
    exc_trips = scope['exc_vol'] / 10.0
    rmc_trips = scope['conc_vol'] / 6.0
    
    rcc_1_day_penalty = 202.5 * 0.82 / 1000
    fin_1_day_penalty = 405.0 * 0.82 / 1000
    exc_1_min_fuel = (1.0 / 60.0) * 4.5 * exc_trips
    rmc_1_min_fuel = (1.0 / 60.0) * 2.5 * rmc_trips
    exc_1_min_penalty = exc_1_min_fuel * 2.68 / 1000
    rmc_1_min_penalty = rmc_1_min_fuel * 2.68 / 1000
    
    p_jit_fuel = (54.0 / 60.0) * 6.5 * scope['piles']
    p_jit_savings = p_jit_fuel * 2.68 / 1000
    e_jit_mins = 13.24 * 0.80
    e_jit_fuel = (e_jit_mins / 60.0) * 4.5 * exc_trips
    e_jit_savings = e_jit_fuel * 2.68 / 1000
    r_yard_kwh = scope['steel'] * 1.7
    r_yard_savings = r_yard_kwh * 0.82 / 1000
    f_vsm_days = float(data['f_days_bau']) * 0.30
    f_vsm_savings = (f_vsm_days * 405.0 * 0.82 / 1000) + (scope['plaster'] * 0.125 * 0.65 * 0.015)
    f_jit_kwh = float(data['f_days_bau']) * (405.0 - 263.25)
    f_jit_savings = f_jit_kwh * 0.82 / 1000

    df_marginal = pd.DataFrame({
        "Optimization Target": [
            "Save 1 Day in RCC Phase",
            "Save 1 Day in Finishes Phase",
            "Save 1 Min Excavator Idle Time",
            "Save 1 Min RMC Queue Time"
        ],
        "Direct Resource Saved (How it is calculated)": [
            "202.5 kWh Electricity (Crane & Site Overhead)",
            "405.0 kWh Electricity (Material Hoist Draw)",
            f"{exc_1_min_fuel:,.1f} Liters Diesel (4.5 L/hr × {exc_trips:,.0f} trips)",
            f"{rmc_1_min_fuel:,.1f} Liters Diesel (2.5 L/hr × {rmc_trips:,.0f} trips)"
        ],
        "Carbon Mitigated": [
            f"-{rcc_1_day_penalty:,.2f} Tonnes CO₂e",
            f"-{fin_1_day_penalty:,.2f} Tonnes CO₂e",
            f"-{exc_1_min_penalty:,.2f} Tonnes CO₂e",
            f"-{rmc_1_min_penalty:,.2f} Tonnes CO₂e"
        ]
    })

    df_roi = pd.DataFrame({
        "Lean Intervention Strategy": [
            "Piling JIT (Concrete Sync)",
            "Excavation JIT (Fleet Balancing)",
            "RCC Lean Yard Prefab",
            "Finishes VSM (Industrialized Drywall)",
            "Finishes JIT (Prefab Riser Kits)"
        ],
        "Overall Time / Resource Mitigated": [
            f"Saves {p_jit_fuel:,.1f} L Diesel (54 mins × {scope['piles']:,.0f} piles)",
            f"Saves {e_jit_fuel:,.1f} L Diesel (10.6 mins × {exc_trips:,.0f} trips)",
            f"Saves {r_yard_kwh:,.1f} kWh Electricity (1.7 kWh/MT × {scope['steel']:,.1f} MT)",
            f"Saves {f_vsm_days:,.0f} Days & {(scope['plaster'] * 0.125 * 0.65):,.0f} m² plaster waste",
            f"Saves {f_jit_kwh:,.1f} kWh Electricity (141.75 kWh/day × {data['f_days_bau']:,.0f} Days)"
        ],
        "Total Carbon Mitigated": [
            f"-{p_jit_savings:,.1f} Tonnes CO₂e",
            f"-{e_jit_savings:,.1f} Tonnes CO₂e",
            f"-{r_yard_savings:,.1f} Tonnes CO₂e",
            f"-{f_vsm_savings:,.1f} Tonnes CO₂e",
            f"-{f_jit_savings:,.1f} Tonnes CO₂e"
        ]
    })

    st.markdown("**1. Marginal Time-Savings Yields (Impact of 1-Unit Reduction)**")
    st.dataframe(df_marginal.style.map(lambda x: 'color: #198754; font-weight: bold', subset=['Carbon Mitigated']), use_container_width=True)
    
    st.markdown("<br>**2. Lean Strategy ROI (Total Mitigated if Action Executed)**", unsafe_allow_html=True)
    st.dataframe(df_roi.style.map(lambda x: 'color: #198754; font-weight: bold', subset=['Total Carbon Mitigated']), use_container_width=True)

else:
    st.error(data)

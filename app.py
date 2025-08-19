import io
import streamlit as st

st.set_page_config(page_title="Schematic Design Copilot – EMI & References", layout="wide")
st.title("🛠️ Schematic Design Copilot — Rules, EMI Checklists, Decoupling & References")

# ---------------------------
# Helper utilities
# ---------------------------
def download_txt(title, lines):
    buf = io.StringIO()
    buf.write(title + "\n" + "-"*len(title) + "\n")
    for s in lines:
        buf.write(f"[ ] {s}\n")
    st.download_button(
        f"⬇️ Download: {title}",
        data=buf.getvalue().encode("utf-8"),
        file_name=title.lower().replace(" ", "_") + ".txt",
        mime="text/plain"
    )

def svg_wrapper(inner, w=760, h=220):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" style="background:#fff;border:1px solid #ddd;border-radius:8px;">{inner}</svg>'

def box(x, y, w, h, txt):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#f3f4f6" stroke="#111"/><text x="{x+w/2}" y="{y+h/2+5}" text-anchor="middle" font-size="13" fill="#111">{txt}</text>'

def line(x1,y1,x2,y2,label=None):
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#111" stroke-width="2"/>'
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2 - 10
        s += f'<text x="{mx}" y="{my}" text-anchor="middle" font-size="12" fill="#111">{label}</text>'
    return s

def resistor(x,y,label):
    # simple zigzag symbol + label
    path = f'<path d="M{x} {y} l12 -8 l12 8 l12 -8 l12 8 l12 -8" stroke="#111" fill="none" stroke-width="2"/>'
    text = f'<text x="{x+80}" y="{y+6}" font-size="12">{label}</text>'
    return path + text

def capacitor(x,y,label):
    return f'<line x1="{x}" y1="{y-10}" x2="{x}" y2="{y+10}" stroke="#111" stroke-width="2"/> <line x1="{x+8}" y1="{y-10}" x2="{x+8}" y2="{y+10}" stroke="#111" stroke-width="2"/> <text x="{x+20}" y="{y+6}" font-size="12">{label}</text>'

# ---------------------------
# Data: rules, EMI, decoupling, refs
# ---------------------------

DB = {
    "I2C": {
        "rules": [
            "SDA/SCL require pull-ups sized for chosen speed and bus capacitance.",
            "Typical start values: 4.7 kΩ (Std/Fast @3.3V), 2.2 kΩ (Fm+).",
            "Optional series 22–33 Ω near master to reduce ringing.",
            "Total bus capacitance target: ≤400 pF (Std/Fast)."
        ],
        "emi": [
            "Place pull-ups near master/central node.",
            "Short, daisy-chain topology; avoid star wiring.",
            "Keep SDA/SCL away from high-speed clocks and switching regulators.",
            "Add CMC + TVS on off-board connectors."
        ],
        "decoupling": [
            "100 nF ceramic per device supply pin near Vcc.",
            "1 µF–10 µF bulk per rail island."
        ],
        "refs": [
            ("NXP I²C-bus specification (UM10204)", "https://www.nxp.com/docs/en/user-guide/UM10204.pdf"),
            ("NXP I2C design guide / app notes", "https://www.nxp.com/design/software/development-software/i2c-software:emulator?leftNav=Design%20Resources")
        ],
        "svg": lambda: svg_wrapper(
            box(30,70,110,50,"Master") +
            box(610,70,110,50,"Slave(s)") +
            line(140,95,610,95,"SCL") +
            line(140,125,610,125,"SDA") +
            resistor(250,65,"Rpu SCL\n(2.2–4.7k)") +
            resistor(250,100,"Rpu SDA\n(2.2–4.7k)") +
            capacitor(300,40,"VCC")
        )
    },

    "SPI": {
        "rules": [
            "Series resistors 10–33 Ω at driver pins (SCLK/MOSI/MISO) to damp edges.",
            "Per-slave CS with ~10 kΩ pull-up to ensure inactive high.",
            "Keep SCLK shortest; avoid multi-drop stub topologies at high freq."
        ],
        "emi": [
            "Route SCLK away from board edges and noisy blocks.",
            "Keep MOSI/MISO traces parallel & close to return plane.",
            "If cable connected, use CMC + TVS at connector."
        ],
        "decoupling": [
            "100 nF at MCU/FPGA I/O bank supply pins.",
            "1–10 µF bulk nearby for driver supply."
        ],
        "refs": [
            ("SPI vendor app notes (e.g., Microchip, NXP)", "https://www.nxp.com/docs/en/application-note/AN_11321.pdf"),
            ("JEDEC: general PCB SI guidance", "https://www.jedec.org")
        ],
        "svg": lambda: svg_wrapper(
            box(30,30,110,50,"Master") +
            box(610,30,110,50,"Slave") +
            line(140,55,610,55,"SCLK") +
            line(140,85,610,85,"MOSI") +
            line(610,115,140,115,"MISO") +
            resistor(180,50,"10–33Ω") +
            resistor(180,80,"10–33Ω") +
            resistor(560,110,"10–33Ω") +
            line(140,145,400,145,"CS") +
            resistor(430,145,"10kΩ")
        )
    },

    "UART (TTL) / RS-232": {
        "rules": [
            "TTL UART: optional 100–220 Ω series at TX to reduce ringing.",
            "RS-232 uses level-transceiver; adhere to TIA/EIA-232-F charge pump cap recommendations."
        ],
        "emi": [
            "Place ESD/TVS at external connectors.",
            "Keep TX/RX traces short and separated from high-speed clocks."
        ],
        "decoupling": [
            "100 nF at transceiver Vcc; 10 µF bulk per board section."
        ],
        "refs": [
            ("TIA/EIA-232-F specification (RS-232)", "https://standards.globalspec.com/std/10687209/TIA-EIA-232-F"),
            ("UART app notes (vendor)", "https://www.ti.com/lit/an/slyt707/slyt707.pdf")
        ],
        "svg": lambda: svg_wrapper(
            box(30,80,110,50,"MCU (TTL)") +
            box(610,80,110,50,"Device") +
            line(140,105,610,105,"TX→RX") +
            resistor(200,105,"100–220Ω")
        )
    },

    "RS-485": {
        "rules": [
            "120 Ω termination across A/B at both bus ends for multi-drop.",
            "One failsafe bias location: pull-up on A, pull-down on B (e.g., 680 Ω–1 kΩ).",
            "Use common-mode choke and TVS for long cables or harsh environments."
        ],
        "emi": [
            "Exactly two terminations (ends only).",
            "Keep drops (stubs) short (<10–20 cm).",
            "Implement cable shield/chassis strategy (connect at one point)."
        ],
        "decoupling": [
            "100 nF + 1 µF near transceiver; 10 µF bulk close by.",
            "Optional RC snub (22 Ω + 100 pF) across A/B if ringing observed."
        ],
        "refs": [
            ("TIA/EIA-485-A standard", "https://standards.globalspec.com/std/10687694/TIA-EIA-485-A"),
            ("RS-485 application notes (Maxim, TI)", "https://www.ti.com/lit/an/slla271a/slla271a.pdf")
        ],
        "svg": lambda: svg_wrapper(
            box(30,30,110,50,"Node A") +
            box(610,30,110,50,"Node B") +
            line(140,55,610,55,"A") +
            line(140,85,610,85,"B") +
            resistor(170,55,"120Ω") +
            resistor(560,55,"120Ω") +
            resistor(300,30,"R↑\n(680–1k)") +
            resistor(300,110,"R↓\n(680–1k)")
        )
    },

    "CAN / CAN FD": {
        "rules": [
            "120 Ω termination at both bus ends. Split-term: 60 Ω + 60 Ω to VCM with 1–4.7 nF to GND.",
            "Keep stubs short (≤ 0.3 m recommended at 1 Mbps).",
            "Match CAN_H/CAN_L lengths; place TVS/CMC at connector."
        ],
        "emi": [
            "Place TVS at connector; common-mode choke close to transceiver.",
            "Avoid routing near noisy clocks or switching converters.",
            "Keep return path intact; avoid plane splits under pair."
        ],
        "decoupling": [
            "100 nF + 1 µF close to transceiver Vcc; 10 µF bulk per group.",
            "Split-termination midpoint cap: 1–4.7 nF to ground."
        ],
        "refs": [
            ("ISO 11898-2 (High-speed CAN)", "https://www.iso.org/standard/63648.html"),
            ("CiA (CAN in Automation)", "https://www.can-cia.org/")
        ],
        "svg": lambda: svg_wrapper(
            box(30,30,110,50,"Node 1") +
            box(610,30,110,50,"Node N") +
            line(140,55,610,55,"CAN_H") +
            line(140,85,610,85,"CAN_L") +
            resistor(170,55,"120Ω") +
            resistor(540,55,"60Ω") +
            resistor(540,85,"60Ω") +
            capacitor(576,112,"1–4.7 nF")
        )
    },

    "Ethernet (100/1000BASE-T)": {
        "rules": [
            "Use magnetics between PHY and RJ45 (isolation & center-tap bias).",
            "100 Ω differential controlled impedance for PCB pairs; keep pair skew low.",
            "Place Bob-Smith common-mode termination at jack as vendor recommends."
        ],
        "emi": [
            "Place magnetics close to jack; PHY-to-magnetics traces short & shielded by plane.",
            "ESD before magnetics; Bob-Smith CM term near jack.",
            "Route pairs tightly coupled and avoid stubs."
        ],
        "decoupling": [
            "PHY: multiple 100 nF arrays + 1–4.7 µF bulk per rail per PHY.",
            "Jack/magnetics: 100 nF to chassis at CM node and 1 MΩ bleed."
        ],
        "refs": [
            ("IEEE 802.3 Ethernet standard", "https://standards.ieee.org/standard/802_3-2018.html"),
            ("Ethernet Alliance", "https://ethernetalliance.org")
        ],
        "svg": lambda: svg_wrapper(
            box(30,30,110,50,"PHY") +
            box(610,30,110,50,"RJ45+Mag") +
            line(140,55,610,55,"TX± (100Ω)") +
            line(140,85,610,85,"RX± (100Ω)") +
            resistor(620,130,"75Ω") +
            capacitor(640,160,"100 nF")
        )
    },

    "USB 2.0 High-Speed": {
        "rules": [
            "90 Ω differential impedance for D+/D−. Use 22–33 Ω series resistors at source.",
            "Pull-up 1.5 kΩ to 3.3 V on D+ (FS/HS) or D− (LS) per USB spec.",
            "Place ESD and common-mode choke near connector."
        ],
        "emi": [
            "Keep D+/D− length-matched and symmetric; avoid stubs.",
            "Stitch ground around connector and pair transitions.",
            "Place ESD before choke; keep choke close to connector."
        ],
        "decoupling": [
            "VBUS: 0.1 µF + 10 µF; inrush limit control per spec.",
            "PHY: 100 nF at each supply pin cluster."
        ],
        "refs": [
            ("USB 2.0 Specification", "https://www.usb.org/document-library/usb-20-specification"),
            ("USB-IF resources", "https://www.usb.org")
        ],
        "svg": lambda: svg_wrapper(
            box(30,30,110,50,"SoC/PHY") +
            box(610,30,110,50,"USB Conn") +
            line(140,55,610,55,"D+ (90Ω diff)") +
            line(140,85,610,85,"D−") +
            resistor(200,55,"22–33Ω") +
            resistor(200,85,"22–33Ω") +
            resistor(300,55,"1.5kΩ")
        )
    },

    "PCIe (Gen1–4)": {
        "rules": [
            "85 Ω differential PCB pairs. AC-coupling caps per TX: 75–265 nF (100 nF common) in 0402 near TX.",
            "Minimize vias; if vias needed consider back-drilling for stub removal.",
            "Observe lane skew/jitter budgets per PCI-SIG spec."
        ],
        "emi": [
            "Place AC caps within ~12–20 mm of TX pins; avoid stubs between caps and transmitter.",
            "Keep REFCLK routing isolated and planar return intact.",
            "Use dense decoupling on PHY rails to reduce noise injection."
        ],
        "decoupling": [
            "100 nF per power pin close to package, 1 µF mid-frequency, 10–47 µF bulk per rail.",
            "Refclk supply: 100 nF near oscillator/clock buffer."
        ],
        "refs": [
            ("PCI-SIG PCI Express Base Specification", "https://pcisig.com/specifications/pciexpress"),
            ("PCIe design guides (vendor app notes)", "https://www.intel.com/content/www/us/en/design/boards.html")
        ],
        "svg": lambda: svg_wrapper(
            box(30,30,110,50,"Tx (Device)") +
            box(610,30,110,50,"Rx (Host)") +
            line(140,55,610,55,"Lane TX± (85Ω)") +
            capacitor(260,40,"AC 100 nF",) +
            capacitor(260,80,"AC 100 nF")
        )
    }
}

# ---------------------------
# UI layout
# ---------------------------

left, right = st.columns([1,2])

with left:
    proto = st.selectbox("Select Protocol", list(DB.keys()))
    st.markdown("#### Quick inputs (optional) — used by the calculators below")
    if proto == "I2C":
        vcc = st.number_input("VCC (V)", 1.2, 5.5, 3.3, 0.1)
        mode = st.selectbox("Mode", ["Standard (100 kHz)", "Fast (400 kHz)", "Fast-mode Plus (1 MHz)"])
        cb_pf = st.number_input("Estimated bus capacitance (pF)", 10, 2000, 120, 10)
    elif proto == "RS-485":
        vcc = st.number_input("Transceiver VCC (V)", 3.0, 5.5, 5.0, 0.1)
        nodes = st.number_input("Nodes (approx)", 2, 64, 16, 1)
        length_m = st.number_input("Cable length (m)", 1, 2000, 100, 1)
    elif proto == "CAN / CAN FD":
        bitrate = st.selectbox("Bit rate", ["1 Mbps", "500 kbps", "250 kbps", "125 kbps"], index=0)

with right:
    st.markdown("### 📐 Design Rules (standards / vendor distilled)")
    for r in DB[proto]["rules"]:
        st.write(f"• {r}")

    st.markdown("### 📋 Board-level EMI Checklist")
    for e in DB[proto]["emi"]:
        st.write(f"• {e}")
    download_txt(f"{proto} EMI Checklist", DB[proto]["emi"])

    st.markdown("### 🔌 Decoupling Template")
    for d in DB[proto]["decoupling"]:
        st.write(f"• {d}")
    download_txt(f"{proto} Decoupling Template", DB[proto]["decoupling"])

    st.markdown("### 🔗 Reference Links")
    for (t,u) in DB[proto]["refs"]:
        st.write(f"- [{t}]({u})")

    st.markdown("### 🖼 Mini schematic (quick) — shows key passives & topology")
    svg = DB[proto]["svg"]()
    st.markdown(svg, unsafe_allow_html=True)

    # Quick calculators / helpers for a few protocols
    st.markdown("### 🔧 Quick sizing helpers")
    if proto == "I2C":
        tr_max = 1_000e-9 if "Standard" in mode else (120e-9 if "Plus" in mode else 300e-9)
        cb = cb_pf * 1e-12
        r_from_tr = tr_max/(2.2*cb) if cb > 0 else float("inf")
        VOLmax, IOLmax = 0.4, 3e-3
        r_from_sink = (vcc - VOLmax)/IOLmax
        r_rec = min(r_from_tr, r_from_sink)
        st.write(f"Suggested pull-up (start): **{int(r_rec)} Ω** (min of rise-time calc & sink limit).")
        st.caption("Tune by measuring rise time on scope; provide alternative values on BOM (e.g., 2.2 kΩ, 4.7 kΩ).")
    if proto == "RS-485":
        Ibias_each = 0.002
        Rbias = vcc / Ibias_each
        st.write(f"Suggested failsafe bias resistors (start): **{int(Rbias)} Ω** (A→VCC and B→GND at one location).")
        st.write("Termination: 120 Ω across A/B at both ends of bus.")
    if proto == "CAN / CAN FD":
        map_len = {"1 Mbps": 40, "500 kbps": 100, "250 kbps": 250, "125 kbps": 500}
        st.write(f"Thumb-rule bus length @ {bitrate}: **~{map_len[bitrate]} m**.")
        st.write("Termination: 120 Ω at both ends or split-term 60/60 Ω with 1–4.7 nF mid-cap.")

st.markdown("---")
st.caption("These rules and templates are practical, standards-aligned starting points. Always verify against the exact IC/transceiver datasheet and the latest published standard before committing to production or compliance testing.")

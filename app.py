# ==============================================================================
# [PART 1-A] 기본 설정 · 로고/SVG 엔진 · 15대 가중치 밸런스 · AI 스샷(TM & FotMob) 엔진
# ==============================================================================
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import requests
import json
import math
import re
import time
import base64
from io import BytesIO
from PIL import Image
import plotly.graph_objects as go
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

st.set_page_config(page_title="축구 이적시장 15대 가중치 분석 & FotMob 프로젝션 Pro", page_icon="⚽", layout="wide")

GOOGLE_SHEET_WEBAPP_URL = "https://script.google.com/macros/s/AKfycbwmxL1KAuMav1KpXsRQpsa-p18i_-nkWVG-4MkTR7c6jI7FRqNvUaTLSuC7lGFivYvD/exec"
SPREADSHEET_ID = "16CeAQp1-xqc-mhtvlP0vLlQu5k1pg8DW5A-m29WCFdw"
SHEET_CSV_URL = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/gviz/tq?tqx=out:csv"
VAL_SHEET_GID = "15389686"
VAL_SHEET_CSV_URL = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export?format=csv&gid={VAL_SHEET_GID}"

if "form_key_id" not in st.session_state: st.session_state["form_key_id"] = 0
if "last_saved_msg" not in st.session_state: st.session_state["last_saved_msg"] = None

DRIVE_LOGO_FOLDER_URL = "https://drive.google.com/drive/folders/1jhKbgnrWEK3t0rQuP9OYTryYrI56Ujye?usp=drive_link"

DEFAULT_CLUB_LOGOS = {
    "아스날": "https://crests.football-data.org/57.png", "아스널": "https://crests.football-data.org/57.png",
    "맨시티": "https://crests.football-data.org/65.png", "맨체스터 시티": "https://crests.football-data.org/65.png",
    "리버풀": "https://crests.football-data.org/64.png", "첼시": "https://crests.football-data.org/61.png",
    "토트넘": "https://crests.football-data.org/73.png", "맨유": "https://crests.football-data.org/66.png",
    "맨체스터 유나이티드": "https://crests.football-data.org/66.png", "뉴캐슬": "https://crests.football-data.org/67.png",
    "아스톤 빌라": "https://crests.football-data.org/58.png", "애스턴 빌라": "https://crests.football-data.org/58.png",
    "브라이튼": "https://crests.football-data.org/397.png", "웨스트햄": "https://crests.football-data.org/563.png",
    "본머스": "https://crests.football-data.org/1044.png", "풀럼": "https://crests.football-data.org/63.png",
    "울버햄튼": "https://crests.football-data.org/76.png", "크리스탈 팰리스": "https://crests.football-data.org/354.png",
    "브렌트포드": "https://crests.football-data.org/402.png", "에버턴": "https://crests.football-data.org/62.png",
    "노팅엄": "https://crests.football-data.org/351.png", "노팅엄 포레스트": "https://crests.football-data.org/351.png",
    "레알 마드리드": "https://crests.football-data.org/86.png", "바르셀로나": "https://crests.football-data.org/81.png",
    "AT 마드리드": "https://crests.football-data.org/78.png", "아틀레티코 마드리드": "https://crests.football-data.org/78.png",
    "바이에른 뮌헨": "https://crests.football-data.org/5.png", "뮌헨": "https://crests.football-data.org/5.png",
    "레버쿠젠": "https://crests.football-data.org/3.png", "도르트문트": "https://crests.football-data.org/4.png",
    "라이프치히": "https://crests.football-data.org/721.png", "인터밀란": "https://crests.football-data.org/108.png",
    "인테르": "https://crests.football-data.org/108.png", "유벤투스": "https://crests.football-data.org/109.png",
    "AC밀란": "https://crests.football-data.org/98.png", "나폴리": "https://crests.football-data.org/113.png",
    "AS로마": "https://crests.football-data.org/100.png", "아탈란타": "https://crests.football-data.org/102.png",
    "PSG": "https://crests.football-data.org/524.png", "파리 생제르맹": "https://crests.football-data.org/524.png",
    "스포르팅": "https://crests.football-data.org/498.png", "벤피카": "https://crests.football-data.org/1903.png",
    "포르투": "https://crests.football-data.org/503.png", "아약스": "https://crests.football-data.org/678.png",
    "PSV": "https://crests.football-data.org/674.png", "페예노르트": "https://crests.football-data.org/675.png"
}

CLUB_SYNONYMS = {
    "아스널": ["아스날", "Arsenal"], "아스날": ["아스널", "Arsenal"], "맨시티": ["맨체스터 시티", "맨체스터시티"],
    "맨유": ["맨체스터 유나이티드", "맨체스터유나이티드"], "아스톤 빌라": ["애스턴 빌라", "아스톤빌라", "애스턴빌라"],
    "애스턴 빌라": ["아스톤 빌라", "아스톤빌라", "애스턴빌라"], "바이에른 뮌헨": ["뮌헨", "바이에른뮌헨"],
    "인터밀란": ["인테르", "인터 밀란"], "인테르": ["인터밀란", "인터 밀란"],
    "PSG": ["파리 생제르맹", "파리생제르맹"], "AT 마드리드": ["아틀레티코 마드리드", "AT마드리드"]
}

@st.cache_data(ttl=300, show_spinner=False)
def fetch_drive_folder_logos(folder_url):
    if not folder_url or "drive.google.com" not in str(folder_url): return {}
    try:
        res = requests.post(GOOGLE_SHEET_WEBAPP_URL, data=json.dumps({"action": "list_drive_logos", "folder_url": folder_url.strip()}), headers={"Content-Type": "text/plain;charset=utf-8"}, timeout=10, allow_redirects=True)
        if res.status_code in [200, 302]:
            rj = res.json()
            if rj.get("status") == "success": return rj.get("logos", {})
    except Exception: pass
    return {}

if "custom_club_logos" not in st.session_state:
    st.session_state["custom_club_logos"] = DEFAULT_CLUB_LOGOS.copy()

scanned_drive_logos = fetch_drive_folder_logos(DRIVE_LOGO_FOLDER_URL)
for c_name, d_url in scanned_drive_logos.items():
    st.session_state["custom_club_logos"][c_name] = d_url
    for syn in CLUB_SYNONYMS.get(c_name, []): st.session_state["custom_club_logos"][syn] = d_url

def extract_drive_id(url_str):
    if not url_str or not isinstance(url_str, str): return ""
    u = url_str.strip()
    if "drive.google.com" not in u: return ""
    m = re.search(r"/file/d/([a-zA-Z0-9_-]+)", u) or re.search(r"[?&]id=([a-zA-Z0-9_-]+)", u)
    return m.group(1) if m else ""

@st.cache_data(ttl=3600, show_spinner=False)
def url_to_base64_img(img_url):
    if not img_url or not str(img_url).strip(): return ""
    u = str(img_url).strip()
    if u.startswith("data:image"): return u
    drive_id = extract_drive_id(u)
    candidate_urls = [f"https://drive.google.com/uc?export=download&id={drive_id}", f"https://lh3.googleusercontent.com/d/{drive_id}", f"https://drive.google.com/thumbnail?id={drive_id}&sz=w500"] if drive_id else [u]
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "image/avif,image/webp,image/apng,image/png,image/*,*/*;q=0.8"}
    for target_u in candidate_urls:
        try:
            resp = requests.get(target_u, headers=headers, timeout=6, allow_redirects=True)
            if resp.status_code == 200 and len(resp.content) > 100 and "text/html" not in resp.headers.get("Content-Type", ""):
                img = Image.open(BytesIO(resp.content)).convert("RGBA")
                width, height = img.size
                pixels = img.load()
                corners = [pixels[0, 0], pixels[width - 1, 0], pixels[0, height - 1], pixels[width - 1, height - 1]]
                if any(c[3] > 50 for c in corners):
                    visited = set()
                    queue = [(x, 0) for x in range(width)] + [(x, height - 1) for x in range(width)] + [(0, y) for y in range(height)] + [(width - 1, y) for y in range(height)]
                    while queue:
                        x, y = queue.pop()
                        if (x, y) in visited or x < 0 or x >= width or y < 0 or y >= height: continue
                        visited.add((x, y))
                        r, g, b, a = pixels[x, y]
                        if a == 0 or ((r + g + b) / 3.0 >= 135 and (max(r, g, b) - min(r, g, b)) <= 30):
                            pixels[x, y] = (0, 0, 0, 0)
                            queue.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
                bbox = img.getbbox()
                if bbox: img = img.crop(bbox)
                out_buf = BytesIO()
                img.save(out_buf, format="PNG")
                return f"data:image/png;base64,{base64.b64encode(out_buf.getvalue()).decode('utf-8')}"
        except Exception: continue
    return f"https://wsrv.nl/?url={candidate_urls[0]}&output=png"

def extract_tag_from_notes(notes_str, tag_key):
    if not isinstance(notes_str, str): return ""
    m = re.search(rf"\|\|{re.escape(tag_key)}:(.*?)\|\|", notes_str)
    return m.group(1).strip() if m else ""

def extract_logos_from_notes(notes_str):
    return extract_tag_from_notes(notes_str, "LOGO_FROM"), extract_tag_from_notes(notes_str, "LOGO_TO")

def extract_subpos_from_notes(notes_str):
    raw_sub = extract_tag_from_notes(notes_str, "SUBPOS")
    return [x.strip() for x in raw_sub.split(",") if x.strip()] if raw_sub else []

def clean_notes_display(notes_str):
    if not isinstance(notes_str, str): return ""
    cleaned = re.sub(r"\|\|(?:LOGO_FROM|LOGO_TO|SUBPOS|SELLER|FOOT|MULTI):.*?\|\|", "", notes_str)
    cleaned = re.sub(r"\[(?:영입|방출)\|[^\]]*\]\s*계약:[^\|]*", "", cleaned)
    cleaned = re.sub(r"\|\s*GK\[[^\]]*\]", "", cleaned)
    cleaned = re.sub(r"\s*\|\s*\|\s*", " | ", cleaned)
    return cleaned.strip(" |")

def normalize_tackle_input(val):
    v = float(val) if val else 0.0
    return v / 6.5 if v > 120 else v

def fmt_tm_kor(man_eur_val, signed=False, multiline=False):
    v = int(round(float(man_eur_val))) if man_eur_val else 0
    av = abs(v)
    m_str = f"{av / 100.0:,.2f}".rstrip("0").rstrip(".")
    if av >= 10000:
        eok, man = av // 10000, av % 10000
        kor_str = f"{eok}억 {man:,}만" if man > 0 else f"{eok}억"
    else:
        kor_str = f"{av:,}만"
    sign = "+" if (signed and v > 0) else ("-" if v < 0 else "")
    if multiline:
        return f"{sign}€{m_str}m<div style='font-size:11.5px; color:#94A3B8; font-weight:700; margin-top:2px;'>({sign}{kor_str} €)</div>"
    return f"{sign}€{m_str}m ({sign}{kor_str})"

default_stats = {
    "f_mins": 2206, "f_goals": 16, "f_xg": 17.44, "f_assists": 4, "f_xa": 3.33,
    "f_rating": 7.32, "f_matches": 28, "f_starts": 25, "f_shots": 88, "f_sot": 43,
    "f_chances": 25, "f_dribbles": 14, "f_touches_box": 153, "f_tackles": 24,
    "f_starts_val": 25, "f_big_chances": 2, "f_pk": 0, "f_pass_pct": 88.2, "f_duels_pct": 62.4, "f_aerial_pct": 65.8,
    "f_gk_saves": 78, "f_gk_conceded": 28, "f_gk_prevented": 2.45,
    "f_gk_cs": 10, "f_gk_errors": 0, "f_gk_claims": 18
}
for k, v in default_stats.items():
    if k not in st.session_state: st.session_state[k] = v

def get_raw_club_logo(team_name, manual_url=""):
    if manual_url and str(manual_url).strip() and not str(manual_url).strip().startswith("data:image"):
        return str(manual_url).strip()
    t_clean = str(team_name).strip()
    if not t_clean: return ""
    logo_dict = st.session_state["custom_club_logos"]
    if t_clean in logo_dict: return logo_dict[t_clean]
    for k_club, v_url in logo_dict.items():
        if k_club in t_clean or t_clean in k_club: return v_url
    return ""

def resolve_club_logo(team_name, manual_url=""):
    raw_u = get_raw_club_logo(team_name, manual_url)
    return url_to_base64_img(raw_u) if raw_u else ""

SUB_POS_OPTIONS = [
    "ST (스트라이커)", "LW (좌측 윙어)", "RW (우측 윙어)", "CAM (공격형 미드필더)",
    "CM (중앙 미드필더)", "CDM (수비형 미드필더)", "LB/LWB (좌측 풀백·윙백)",
    "RB/RWB (우측 풀백·윙백)", "CB (센터백)", "GK (골키퍼)"
]

def build_fm_mini_pitch_svg(main_pos_str, versatility_str, manual_sub_list, stats_dict):
    nodes = {"ST": (80, 22, "ST"), "LW": (28, 44, "LW"), "CAM": (80, 50, "CAM"), "RW": (132, 44, "RW"), "CM": (80, 82, "CM"), "CDM": (80, 112, "CDM"), "LB": (26, 138, "LB"), "CB": (80, 144, "CB"), "RB": (134, 138, "RB"), "GK": (80, 174, "GK")}
    primary_nodes, secondary_nodes = set(), set()
    if "ST/CF" in main_pos_str: primary_nodes.add("ST")
    elif "WG/CAM" in main_pos_str: primary_nodes.update(["LW", "RW", "CAM"])
    elif "CM/CDM" in main_pos_str: primary_nodes.update(["CM", "CDM"])
    elif "RB/LB/WB" in main_pos_str: primary_nodes.update(["LB", "RB"])
    elif "CB" in main_pos_str: primary_nodes.add("CB")
    elif "GK" in main_pos_str: primary_nodes.add("GK")

    if "단일" not in versatility_str:
        if manual_sub_list:
            for item in manual_sub_list:
                code = item.split(" ")[0].split("/")[0].strip()
                if code in nodes and code not in primary_nodes: secondary_nodes.add(code)
        else:
            is_u3 = "3개" in versatility_str
            p_pass, p_drib, p_box, p_tkl = stats_dict.get("pass_pct", 85.0), stats_dict.get("p90_drib", 0.5), stats_dict.get("p90_box", 1.5), stats_dict.get("p90_tkl", 1.2)
            if "ST" in primary_nodes:
                secondary_nodes.update(["LW", "RW"] if p_drib >= 0.8 else ["CAM"])
                if is_u3: secondary_nodes.update(["LW", "RW", "CAM"])
            elif "CAM" in primary_nodes: secondary_nodes.add("ST" if p_box >= 4.0 else "CM")
            elif "CM" in primary_nodes:
                secondary_nodes.add("CB" if p_tkl >= 1.8 else "CAM")
                if is_u3: secondary_nodes.update(["RB", "LB"])
            elif "LB" in primary_nodes:
                secondary_nodes.add("CB" if p_tkl >= 1.6 else "LW")
                if is_u3: secondary_nodes.add("CDM")
            elif "CB" in primary_nodes:
                if p_pass >= 88.5: secondary_nodes.add("CDM")
                else: secondary_nodes.update(["RB", "LB"])
                if is_u3: secondary_nodes.update(["CDM", "RB", "LB"])

    dots_svg = ""
    for code, (nx, ny, lbl) in nodes.items():
        if code in primary_nodes:
            dots_svg += f'<circle cx="{nx}" cy="{ny}" r="11" fill="#10B981" fill-opacity="0.35"/><circle cx="{nx}" cy="{ny}" r="7.5" fill="#10B981" stroke="#FFFFFF" stroke-width="1.8"/><text x="{nx}" y="{ny+18}" text-anchor="middle" fill="#6EE7B7" font-size="8.5" font-weight="900">{lbl}</text>'
        elif code in secondary_nodes:
            dots_svg += f'<circle cx="{nx}" cy="{ny}" r="9.5" fill="#FBBF24" fill-opacity="0.28"/><circle cx="{nx}" cy="{ny}" r="6.5" fill="#FBBF24" stroke="#0F172A" stroke-width="1.5"/><text x="{nx}" y="{ny+17}" text-anchor="middle" fill="#FDE68A" font-size="8" font-weight="800">{lbl}</text>'
        else:
            dots_svg += f'<circle cx="{nx}" cy="{ny}" r="4.5" fill="#1E293B" stroke="#475569" stroke-width="1"/><text x="{nx}" y="{ny+14}" text-anchor="middle" fill="#64748B" font-size="7.5" font-weight="700">{lbl}</text>'

    return f'<svg viewBox="0 0 160 196" width="142" height="174" style="display:block; margin:0 auto;"><rect x="4" y="4" width="152" height="188" rx="10" fill="#064E3B" stroke="#34D399" stroke-width="1.5" stroke-opacity="0.55"/><line x1="4" y1="98" x2="156" y2="98" stroke="rgba(255,255,255,0.22)" stroke-width="1.2"/><circle cx="80" cy="98" r="20" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1.2"/><rect x="42" y="4" width="76" height="26" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1.2"/><rect x="42" y="166" width="76" height="26" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1.2"/>{dots_svg}</svg>'

def generate_fm_scouting_features(
    main_pos, age, rating, goals, xg, assists, xa, shots, sot, chances, big_chances,
    dribbles, box_touches, tackles, pass_pct, duels_pct, aerial_pct, pk_goals,
    gk_saves, gk_conceded, gk_prev, gk_cs, gk_errors, gk_claims,
    matches, starts, mins, overpay_pct, stage_str, inj_str, reg_str, vers_str, contract_str, urg_str, league_w,
    seller_str="", foot_str="", multi_str=""
):
    p90 = max(1.0, mins / 90.0)
    p90_g, p90_xg, p90_xa, p90_xg_xa = goals / p90, xg / p90, xa / p90, (xg + xa) / p90
    p90_shots, p90_sot, p90_chances, p90_bc = shots / p90, sot / p90, chances / p90, big_chances / p90
    p90_drib, p90_box = dribbles / p90, box_touches / p90
    eff_tackles = normalize_tackle_input(tackles)
    p90_tkl = eff_tackles / p90
    is_def_act_mode = tackles > 120
    sot_ratio = (sot / shots * 100.0) if shots > 0 else 0.0
    bc_ratio = (big_chances / chances * 100.0) if chances > 0 else 0.0
    start_ratio = (starts / matches * 100.0) if matches > 0 else 80.0
    pk_share = (pk_goals / goals * 100.0) if goals > 0 else 0.0
    duels_avg = (duels_pct + aerial_pct) / 2.0

    is_st, is_wg_cam, is_cm_cdm, is_fb, is_cb, is_gk = "ST/CF" in main_pos, "WG/CAM" in main_pos, "CM/CDM" in main_pos, "RB/LB/WB" in main_pos, "CB" in main_pos, "GK" in main_pos
    is_def_mid = is_cm_cdm or is_fb or is_cb

    traits = []
    if is_gk:
        if gk_prev >= 2.5: traits.append("🧤 동물적인 반사신경 & 슈퍼세이브형 수문장 (Shot-Stopper)")
        elif gk_prev >= 1.0: traits.append("🧤 안정적인 선방 위치선정 및 골문 방어")
        if gk_claims >= 16: traits.append("🗼 크로스 및 공중볼 직접 처리 선호 (박스 지배자)")
        if gk_cs >= 12: traits.append("🧱 수비 라인 통솔 및 클린시트 메이커")
        if pass_pct >= 82.0: traits.append("📐 후방 빌드업에 적극 관여하는 스위퍼 키퍼 (Sweeper Keeper)")
        if gk_errors == 0 and mins >= 1800: traits.append("🛡️ 잔실수가 없는 침착한 핸들링 및 안정감")
        if not traits: traits.append("🧤 기본기에 충실한 클래식 골키퍼")
    elif is_st:
        if p90_g >= 0.45 and p90_chances >= 1.2 and aerial_pct >= 58.0: traits.append("👑 연계·제공권·마무리를 겸비한 만능형 스트라이커 (Complete Forward)")
        elif p90_box >= 5.0 and p90_chances < 1.0 and goals >= 10: traits.append("🦊 박스 안 위치선정 및 원터치 피니시 특화 (포처 / Poacher)")
        elif p90_chances >= 1.4 or p90_xa >= 0.18: traits.append("🔗 2선으로 내려와 공격을 연결하는 연계형 포워드 (Deep-Lying Forward)")
        elif aerial_pct >= 62.0: traits.append("🗼 포스트 플레이 및 공중볼 경합을 즐기는 타겟맨 (Target Forward)")
        elif p90_drib >= 1.1 and p90_box >= 4.0: traits.append("⚡ 뒷공간 침투 및 드리블 돌파를 즐기는 전진형 포워드 (Advanced Forward)")
        if goals >= 8 and xg > 0 and (goals / xg) >= 1.15: traits.append("🎯 골키퍼와의 1대1에서 침착한 구석 마무리 선호")
        if p90_shots >= 3.2: traits.append("🚀 거리와 각도를 가리지 않는 과감한 슈팅 시도")
        if p90_tkl >= 0.8 or duels_pct >= 55.0: traits.append("🐕 최전방에서 상대 수비진을 괴롭히는 압박형 포워드")
    elif is_wg_cam:
        if p90_shots >= 2.3 and p90_box >= 4.2: traits.append("🏹 측면에서 중앙으로 접고 들어와 직접 득점 노림 (인사이드 포워드)")
        elif p90_xa >= 0.25 or p90_chances >= 2.0: traits.append("🎩 창의적인 스루패스로 수비 라인을 허무는 플레이메이커 (AP)")
        elif p90_drib >= 1.8 and p90_shots < 2.0: traits.append("⚡ 터치라인을 따라 폭발적인 드리블 돌파 후 컷백/크로스 선호 (클래식 윙어)")
        elif p90_box >= 4.5 and goals >= 8: traits.append("👻 하프스페이스 빈 공간을 찾아 침투하는 섀도우 스트라이커 (라움도이터)")
        if p90_drib >= 1.5: traits.append("🏃‍♂️ 1대1 대인 돌파를 자주 시도하며 파울을 유도함")
        if bc_ratio >= 22.0 and big_chances >= 5: traits.append("🔑 결정적 1대1 빅찬스를 창출하는 킬패스 선호")
        if pass_pct >= 88.0: traits.append("📐 좁은 공간에서 볼을 잃지 않는 탈압박 및 볼 키핑")
    elif is_cm_cdm:
        if pass_pct >= 89.5 and p90_chances >= 1.2 and p90_box < 2.0: traits.append("🎼 3선 후방에서 장단패스로 경기 템포를 조율하는 사령관 (레지스타 / DLP)")
        elif p90_tkl >= 1.8 and p90_box >= 2.0: traits.append("🔋 공수 양면 박스부터 박스까지 종횡무진하는 활동량 (Box-to-Box)")
        elif p90_tkl >= 2.0 and duels_pct >= 60.0 and p90_box < 1.5: traits.append("🛡️ 포백 앞을 철저히 보호하고 상대 맥을 끊는 앵커맨 (Ball-Winning Midfielder)")
        elif p90_chances >= 1.5 and p90_drib >= 1.0: traits.append("⚡ 중원 하프스페이스를 파고들며 공격을 전개하는 메짤라 (Mezzala)")
        if pass_pct >= 90.0: traits.append("📐 위험 부담 없는 안전한 볼 순환 및 점유율 유지 선호")
        if duels_avg >= 62.0: traits.append("🧱 중원 몸싸움과 세컨드볼 경합에 적극적으로 뛰어듦")
    elif is_fb:
        if p90_chances >= 1.3 or p90_xa >= 0.15 or p90_drib >= 1.2: traits.append("⚡ 과감한 오버래핑으로 측면 공격 숫자를 늘리는 공격형 풀백/윙백")
        elif pass_pct >= 88.0 and p90_tkl >= 1.4: traits.append("🧠 중앙으로 좁혀 들어와 3선 빌드업을 돕는 인버티드 풀백 (Inverted FB)")
        elif duels_pct >= 62.0 and p90_tkl >= 1.8: traits.append("🔒 상대 윙어와의 1대1 측면 수비 봉쇄에 집중하는 수비형 풀백")
        if p90_box >= 1.8: traits.append("🏃‍♂️ 상대 페널티 박스 근처까지 깊숙이 언더래핑 침투 시도")
    elif is_cb:
        if pass_pct >= 89.5 and duels_pct >= 60.0: traits.append("📐 정교한 전진 패스로 후방 빌드업의 시발점이 되는 볼 플레잉 디펜더 (BPD)")
        elif aerial_pct >= 66.0 and p90_tkl >= 1.4: traits.append("🧱 압도적 제공권과 거친 대인 방어로 상대를 제압하는 파이터형 스토퍼")
        elif duels_pct >= 64.0 and pass_pct >= 87.0: traits.append("🛡️ 빠른 커버 플레이와 침착한 라인 컨트롤을 겸비한 커맨더형 센터백")
        if aerial_pct >= 68.0 and goals >= 2: traits.append("🗼 공격 세트피스(코너킥) 상황에서 위협적인 헤더 타겟")

    if "양발" in foot_str: traits.append("⚡ 좌우 가리지 않는 양발 사용으로 전술적 예측 불가능성 극대화")
    elif "왼발" in foot_str and (is_cb or is_fb or is_wg_cam): traits.append("🦶 시장 희소성이 높은 왼발잡이 빌드업/측면 옵션 보유")
    if "만능" in vers_str: traits.append("🔄 경기 중 전술 변화에 맞춰 3개 이상 포지션 스위칭 가능")
    elif "듀얼" in vers_str: traits.append("🔄 주 포지션과 서브 포지션을 오가는 멀티 롤 소화")
    if pk_goals >= 3: traits.append(f"🎯 팀 내 전담 페널티킥(PK) 키커 수행 ({pk_goals}골 성공)")
    if not traits: traits.append("⚖️ 감독의 전술적 지시를 충실히 수행하는 팀 플레이어")

    pros = []
    if rating >= 7.40: pros.append(f"직전 시즌 리그 최정상급(월드클래스급) 퍼포먼스 입증 (★{rating:.2f})")
    elif rating >= 7.18: pros.append(f"직전 시즌 상위권 주전으로서 뛰어난 경기 영향력 발휘 (★{rating:.2f})")
    elif rating >= 7.02: pros.append(f"기복 없이 안정적인 시즌 평균 평점 유지 (★{rating:.2f})")

    if is_gk:
        if gk_prev >= 2.5: pros.append(f"패배를 승점으로 바꾸는 엘리트급 선방 능력 (기대실점 대비 {gk_prev:+.2f}골 차단)")
        elif gk_prev >= 1.0: pros.append(f"기대 실점보다 적은 실점을 허용하는 안정적 방어력 ({gk_prev:+.2f}골 차단)")
        if gk_cs >= 12: pros.append(f"검증된 무실점 경기 조율 능력 (시즌 클린시트 {gk_cs}회)")
        if gk_claims >= 15: pros.append(f"골문 앞 공중볼 크로스 직접 차단 능력 우수 (공중볼 처리 {gk_claims}회)")
        if gk_errors == 0 and mins >= 1500: pros.append("시즌 내내 실점으로 직결된 치명적 실책(Error) 0회 기록")
    elif is_def_mid:
        if duels_pct >= 63.0 and aerial_pct >= 63.0: pros.append(f"지상({duels_pct:.1f}%)과 공중({aerial_pct:.1f}%) 모두 빈틈없는 완성형 경합 지배력")
        elif duels_pct >= 63.0: pros.append(f"1대1 지상 대인 방어 및 발밑 경합에서 매우 강한 면모 ({duels_pct:.1f}%)")
        elif aerial_pct >= 64.0: pros.append(f"세트피스 수비 및 롱볼 대응에 탁월한 공중볼 장악력 ({aerial_pct:.1f}%)")
        if pass_pct >= 90.0: pros.append(f"상대 압박 속에서도 흔들리지 않는 최상위권 패스 성공률 ({pass_pct:.1f}%)")
        elif pass_pct >= 87.0: pros.append(f"후방에서 안정적으로 볼을 배급하는 빌드업 정확도 ({pass_pct:.1f}%)")
        if p90_tkl >= 1.8:
            tkl_lbl = f"수비적 행동 {tackles}회" if is_def_act_mode else f"90분당 태클 {p90_tkl:.2f}회"
            pros.append(f"왕성한 수비 범위와 뛰어난 볼 탈취 생산성 ({tkl_lbl})")
        if goals + assists >= 5: pros.append(f"수비/중원 자원임에도 쏠쏠한 공격 포인트 생산 가담 ({goals}골 {assists}도움)")
    else:
        if p90_xg_xa >= 0.65: pros.append(f"유럽 정상급 기대 공격포인트 생산력 (90분당 xG+xA {p90_xg_xa:.2f})")
        elif p90_xg_xa >= 0.45: pros.append(f"주전 공격 자원으로서 준수한 기회 생산성 (90분당 xG+xA {p90_xg_xa:.2f})")
        if goals >= 6 and xg > 0 and (goals / xg) >= 1.15: pros.append(f"기대득점(xG {xg:.1f})을 뛰어넘는 순도 높은 결정력 (실제 {goals}골)")
        if pk_goals == 0 and goals >= 8: pros.append(f"페널티킥(PK) 없이 100% 오픈플레이로만 만들어낸 순수 {goals}골 기록")
        if sot_ratio >= 48.0 and shots >= 25: pros.append(f"난사 없이 골문 안으로 꽂아 넣는 뛰어난 슈팅 영점 조준 (유효슈팅률 {sot_ratio:.1f}%)")
        if big_chances >= 8 or (p90_chances >= 1.6): pros.append(f"동료에게 결정적 1대1 찬스를 열어주는 기회 창출 능력 (기회창출 {chances}회 · 빅찬스 {big_chances}회)")
        if p90_drib >= 1.5: pros.append(f"밀집 수비를 균열내는 개인 전술 및 드리블 돌파력 (성공 {dribbles}회)")

    if "3시즌" in multi_str: pros.append("3시즌 이상 꾸준한 주전 활약으로 기복·반짝 리스크가 검증된 안정 자원")
    if "양발" in foot_str: pros.append("양발잡이 특성으로 어느 방향 전환과 슈팅·패스 각도에도 강점 보유")
    elif "왼발" in foot_str and (is_cb or is_fb or is_wg_cam): pros.append("시장 희소성이 높은 왼발잡이 포지션 프리미엄 보유")
    if "급매" in seller_str or "전력 외" in seller_str: pros.append("원소속팀의 매각 압박 상황을 활용해 협상 우위를 점한 전략적 딜")
    if start_ratio >= 85.0 and mins >= 2300: pros.append(f"직전 소속팀에서 검증된 붙박이 주전 신뢰도 및 풀타임 체력 ({mins:,}분 · 선발률 {start_ratio:.0f}%)")
    elif "철강왕" in inj_str: pros.append("직전 1년간 부상 공백이 거의 없는 뛰어난 메디컬 내구성 (철강왕)")
    if overpay_pct <= -8.0: pros.append(f"모델 산출 적정가 대비 매우 유리한 조건에 타결된 가성비 딜 ({overpay_pct:.1f}%)")
    elif abs(overpay_pct) <= 5.0: pros.append("거품 없는 합리적 시장 적정가 수준에서 성사된 영입")
    if "UCL" in stage_str: pros.append("챔피언스리그(UCL) 토너먼트 및 메이저 A매치 큰 무대 검증 완료")
    if "홈그로운" in reg_str or "유스" in reg_str: pros.append("구단 스쿼드 등록 및 엔트리 운영에 필수적인 홈그로운(HG) 프리미엄 보유")
    if age <= 22: pros.append(f"성장 포텐셜이 열려 있으며 향후 재판매(Resale) 가치 상승이 기대되는 연령대 (만 {age}세)")
    elif 24 <= age <= 27: pros.append(f"신체 능력과 경험이 정점에 달하는 전성기(Peak Age) 구간 진입 (만 {age}세)")
    if not pros: pros.append("팀 전술 운용 및 스쿼드 뎁스 강화에 즉시 활용 가능한 자원")

    cons = []
    if overpay_pct >= 20.0: cons.append(f"적정 가치 대비 과도한 오버페이 지출로 인한 재정적 부담 (+{overpay_pct:.1f}%)")
    elif overpay_pct >= 10.0: cons.append(f"셀링 클럽의 협상 우위로 인해 적정가 대비 다소 높은 프리미엄 지불 (+{overpay_pct:.1f}%)")
    if "원시즌 원더" in multi_str: cons.append("커리어 첫 풀시즌 돌파 단계로 '원시즌 원더(반짝 폼)' 지속 가능성 검증 필요")
    elif "표본 부족" in multi_str: cons.append("1군 풀시즌 누적 표본이 적어 주전 지속력 및 기복 관리 필요")
    if "라이벌" in seller_str: cons.append("같은 리그 직접 경쟁 구단 간 이적으로 인한 라이벌 택스(협상 프리미엄) 부담")
    if "장기 부상" in inj_str: cons.append("직전 1년 내 장기 부상 이력이 존재하여 철저한 메디컬 및 출전 시간 관리가 필수적임")
    elif "잔부상" in inj_str: cons.append("직전 시즌 간헐적인 근육/잔부상 결장 패턴이 있어 로테이션 백업 대비 필요")
    if age >= 31: cons.append(f"에이징 커브 하락세 진입 구간으로 계약 만료 시 이적료 회수(리세일)가 사실상 어려움 (만 {age}세)")
    elif age >= 29 and not is_gk and not is_cb: cons.append(f"기동력이 요구되는 포지션 특성상 2~3년 내 에이징 커브 도래 가능성 염두 (만 {age}세)")
    if league_w <= 0.70: cons.append("원소속 리그와의 템포·피지컬 격차가 커서 빅리그 압박 속도에 적응할 시간이 필요함")
    elif league_w <= 0.80: cons.append("상위 빅리그 스텝업에 따른 초기 공수 전환 템포 적응 변수 존재")

    if is_gk:
        if gk_errors >= 2: cons.append(f"간헐적으로 실점으로 직결되는 치명적인 미스 노출 이력 (골 실수 {gk_errors}회)")
        if gk_prev < -1.0: cons.append(f"기대 실점 대비 실제 실점이 많아 선방 안정감 개선 필요 ({gk_prev:+.2f})")
    elif is_def_mid:
        if duels_pct >= 60.0 and aerial_pct < 52.0: cons.append(f"지상 수비는 준수하나 공중볼 경합({aerial_pct:.1f}%)에서 약점을 보여 타겟맨 상대 시 주의 필요")
        elif aerial_pct >= 60.0 and duels_pct < 52.0: cons.append(f"제공권은 좋으나 발 빠른 드리블러 상대 지상 1대1 경합({duels_pct:.1f}%)에서 고전 경향")
        elif duels_avg < 51.0: cons.append(f"거친 중원·수비 몸싸움 및 대인 경합 승률 보완 필요 (평균 {duels_avg:.1f}%)")
        if pass_pct < 80.0: cons.append(f"강한 전방 압박을 받을 때 후방 패스 미스 리스크 존재 (패스 성공률 {pass_pct:.1f}%)")
    else:
        if xg >= 5.0 and (goals / xg) < 0.78: cons.append(f"좋은 위치선정으로 찬스(xG {xg:.1f})는 많이 잡으나 마무리 골 결정력({goals}골)에서 아쉬움 노출")
        if shots >= 35 and sot_ratio < 32.0: cons.append(f"슈팅 볼륨({shots}회) 대비 유효슈팅 연결 비율({sot_ratio:.1f}%)이 낮아 영점 조준 개선 필요")
        if pk_share >= 35.0 and pk_goals >= 4: cons.append(f"전체 득점({goals}골) 중 페널티킥 비중({pk_goals}골, {pk_share:.0f}%)이 높아 오픈플레이 득점력 검증 필요")
        if duels_avg < 45.0: cons.append(f"상대 수비수의 강한 피지컬 견제 시 볼 간수 및 경합 열세 ({duels_avg:.1f}%)")

    if mins < 1400: cons.append(f"직전 시즌 실전 출전 시간({mins:,}분)이 적어 풀타임 경기 감각 및 체력 검증 필요")
    elif start_ratio < 60.0 and matches >= 15: cons.append(f"붙박이 선발보다는 교체/로테이션 비중(선발률 {start_ratio:.0f}%)이 높았던 이력")
    if "비EU" in reg_str: cons.append("구단 내 제한된 비EU(Non-EU) 외국인 등록 쿼터를 1장 소모함")
    if "패닉바이" in urg_str: cons.append("구단의 급박한 상황에서 추진된 영입으로 오버페이 및 전술 융화 리스크 내포")
    if not cons: cons.append("스탯과 계약 조건 모두 뚜렷한 결격 사유가 없는 로우 리스크(Low-Risk) 영입")

    return traits[:4], pros[:4], cons[:3]

def build_svg_donut_ring(score, max_score=10.0, color="#10B981", sub_label="DEAL SCORE", size=112):
    r = 44
    c = 2 * math.pi * r
    pct = max(0.0, min(1.0, score / max_score)) if max_score > 0 else 0.0
    dash = pct * c
    val_disp = f"★{score:.2f}" if max_score == 10.0 else f"{score:.1f}%"
    clean_col_id = color.replace("#", "")
    return f'<svg width="{size}" height="{size}" viewBox="0 0 110 110" style="display:block; margin:0 auto; overflow:visible;"><defs><filter id="ringGlow_{clean_col_id}" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="0" stdDeviation="3.5" flood-color="{color}" flood-opacity="0.65"/></filter></defs><circle cx="55" cy="55" r="{r}" fill="rgba(15,23,42,0.85)" stroke="#1E293B" stroke-width="8"/><circle cx="55" cy="55" r="{r}" fill="none" stroke="{color}" stroke-width="8" stroke-linecap="round" stroke-dasharray="{dash:.1f} {c:.1f}" transform="rotate(-90 55 55)" filter="url(#ringGlow_{clean_col_id})"/><text x="55" y="49" text-anchor="middle" fill="#FFFFFF" font-size="20" font-weight="900" font-family="Pretendard, sans-serif">{val_disp}</text><text x="55" y="68" text-anchor="middle" fill="{color}" font-size="9.5" font-weight="800" letter-spacing="0.5">{sub_label}</text></svg>'

def build_svg_radar(labels, values_a, color_a="#38BDF8", values_b=None, color_b="#F97316", size=335):
    cx, cy, max_r, n = size / 2, size / 2, size * 0.285, len(labels)
    bg_circles = f'<circle cx="{cx}" cy="{cy}" r="{max_r}" fill="rgba(15, 23, 42, 0.75)" stroke="#1E293B" stroke-width="1.5"/>'
    grid_svg = ""
    for idx_l, level in enumerate([0.25, 0.50, 0.75, 1.0]):
        r = max_r * level
        pts = [f"{cx + r * math.cos(-math.pi / 2 + i * (2 * math.pi / n)):.1f},{cy + r * math.sin(-math.pi / 2 + i * (2 * math.pi / n)):.1f}" for i in range(n)]
        grid_svg += f'<polygon points="{" ".join(pts)}" fill="{"rgba(30, 41, 59, 0.22)" if idx_l % 2 == 0 else "none"}" stroke="{"#334155" if level < 1.0 else "#475569"}" stroke-width="1.2" stroke-dasharray="{"3,3" if level < 1.0 else "none"}"/>'
    axes_svg = "".join([f'<line x1="{cx}" y1="{cy}" x2="{cx + max_r * math.cos(-math.pi / 2 + i * (2 * math.pi / n)):.1f}" y2="{cy + max_r * math.sin(-math.pi / 2 + i * (2 * math.pi / n)):.1f}" stroke="#334155" stroke-width="1.2"/>' for i in range(n)])
    defs_svg = f'<defs><filter id="radarGlowA" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="{color_a}" flood-opacity="0.55"/></filter><linearGradient id="gradPolyA" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{color_a}" stop-opacity="0.52"/><stop offset="100%" stop-color="{color_a}" stop-opacity="0.18"/></linearGradient><linearGradient id="gradPolyB" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="{color_b}" stop-opacity="0.48"/><stop offset="100%" stop-color="{color_b}" stop-opacity="0.15"/></linearGradient></defs>'

    def make_poly(vals, stroke_c, grad_id, use_glow=False):
        pts, dots = [], ""
        for i, v in enumerate(vals):
            ang = -math.pi / 2 + i * (2 * math.pi / n)
            r = max_r * max(0.15, min(1.0, (v - 40) / 60.0))
            px, py = cx + r * math.cos(ang), cy + r * math.sin(ang)
            pts.append(f"{px:.1f},{py:.1f}")
            dots += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.5" fill="{stroke_c}" fill-opacity="0.3"/><circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="#FFFFFF" stroke="{stroke_c}" stroke-width="2.5"/>'
        return f'<polygon points="{" ".join(pts)}" fill="url(#{grad_id})" stroke="{stroke_c}" stroke-width="2.8" {"filter=\"url(#radarGlowA)\"" if use_glow else ""}/>' + dots

    poly_svg = make_poly(values_a, color_a, "gradPolyA", use_glow=True) + (make_poly(values_b, color_b, "gradPolyB", use_glow=False) if values_b is not None else "")
    labels_svg = ""
    for i, lbl in enumerate(labels):
        ang = -math.pi / 2 + i * (2 * math.pi / n)
        lx, ly = cx + (max_r + 39) * math.cos(ang), cy + (max_r + 39) * math.sin(ang)
        val_txt = f"{values_a[i]}점" if values_b is None else f"A:{values_a[i]} · B:{values_b[i]}"
        badge_w, badge_col = (54 if values_b is None else 78), (color_a if values_b is None else "#FBBF24")
        labels_svg += f'<text x="{lx:.1f}" y="{ly - 9:.1f}" fill="#F8FAFC" font-size="11.5" font-weight="800" text-anchor="middle" dominant-baseline="central">{lbl}</text><rect x="{lx - badge_w/2:.1f}" y="{ly + 1:.1f}" width="{badge_w}" height="17" rx="8.5" fill="#0F172A" stroke="{badge_col}" stroke-width="1.2"/><text x="{lx:.1f}" y="{ly + 9.5:.1f}" fill="{badge_col}" font-size="10.5" font-weight="900" text-anchor="middle" dominant-baseline="central">{val_txt}</text>'
    return f'<svg viewBox="0 0 {size} {size}" width="100%" height="{size}px" style="overflow:visible; display:block; margin:0 auto;">{defs_svg}{bg_circles}{grid_svg}{axes_svg}{poly_svg}{labels_svg}</svg>'

def build_tactical_pitch_html(team_in_df):
    zones = {"ST": [], "WG": [], "CM": [], "FB": [], "CB": [], "GK": []}
    if not team_in_df.empty:
        for _, r in team_in_df.iterrows():
            p_name, p_pos = str(r.get("선수명", "")), str(r.get("포지션", ""))
            p_fee, p_sc = float(r.get("실제이적료(만€)", 0)), float(r.get("이적평점", 7.5))
            from_t = str(r.get("원소속팀명", "")).strip()
            f_logo = resolve_club_logo(from_t)
            f_img = f"<img src='{f_logo}' style='width:13px; height:13px; object-fit:contain; vertical-align:middle; margin-right:3px;'/>" if f_logo else ""
            chip = f"<div style='background:rgba(9,13,22,0.92); border:1.5px solid #38BDF8; border-radius:8px; padding:5px 10px; margin:3px; display:inline-block; text-align:center; box-shadow:0 4px 10px rgba(0,0,0,0.5);'><div style='font-size:12px; font-weight:900; color:#FFFFFF;'>{f_img}{p_name}</div><div style='font-size:10px; color:#34D399; font-weight:700;'>{fmt_tm_kor(p_fee)} · ★{p_sc:.2f}</div></div>"
            if any(k in p_pos for k in ["스트라이커", "센터포워드", "ST", "CF"]): zones["ST"].append(chip)
            elif any(k in p_pos for k in ["윙어", "공격형", "WG", "CAM"]): zones["WG"].append(chip)
            elif any(k in p_pos for k in ["중앙", "수비형", "미드필더", "CM", "CDM"]): zones["CM"].append(chip)
            elif any(k in p_pos for k in ["풀백", "윙백", "RB", "LB", "WB"]): zones["FB"].append(chip)
            elif any(k in p_pos for k in ["골키퍼", "GK"]): zones["GK"].append(chip)
            else: zones["CB"].append(chip)

    def z_html(key, label):
        items = "".join(zones[key]) if zones[key] else f"<span style='font-size:11px; color:rgba(255,255,255,0.35);'>{label} 영입 없음</span>"
        return f"<div style='text-align:center; padding:6px;'><div style='font-size:10px; font-weight:800; color:#A7F3D0; letter-spacing:0.5px; margin-bottom:2px;'>[{label}]</div>{items}</div>"

    return f'<div style="background:linear-gradient(180deg, #064E3B 0%, #047857 50%, #064E3B 100%); border:2px solid rgba(255,255,255,0.45); border-radius:14px; padding:14px; position:relative; box-shadow:inset 0 0 30px rgba(0,0,0,0.45);"><div style="border:1.5px solid rgba(255,255,255,0.28); border-radius:10px; padding:10px;">{z_html("ST", "ST / CF 최전방 스트라이커")}<hr style="border:0; border-top:1px dashed rgba(255,255,255,0.22); margin:6px 0;">{z_html("WG", "WG / CAM 2선 윙어 · 공격형 미드필더")}<hr style="border:0; border-top:1.5px solid rgba(255,255,255,0.35); margin:8px 0;">{z_html("CM", "CM / CDM 3선 중원 · 수비형 미드필더")}<hr style="border:0; border-top:1px dashed rgba(255,255,255,0.22); margin:6px 0;"><div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">{z_html("FB", "RB / LB / WB 측면 풀백·윙백")}{z_html("CB", "CB 중앙 센터백")}</div><hr style="border:0; border-top:1px dashed rgba(255,255,255,0.22); margin:6px 0;">{z_html("GK", "GK 골키퍼")}</div></div>'

def render_copyable_infographic(card_inner_html, filename="scouting_infographic", height=880):
    full_doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
    <style>
        @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
        * {{ box-sizing: border-box; font-family: 'Pretendard', 'Malgun Gothic', sans-serif; word-break: keep-all; overflow-wrap: break-word; -webkit-font-smoothing: antialiased; }}
        body {{ margin: 0; padding: 6px; background: transparent; color: #F8FAFC; }}
        .top-action-bar {{ display: flex; gap: 10px; margin-bottom: 14px; background: linear-gradient(90deg, #090D16 0%, #1E293B 100%); padding: 10px 14px; border-radius: 14px; border: 1px solid rgba(56, 189, 248, 0.5); align-items: center; justify-content: space-between; box-shadow: 0 8px 20px rgba(0,0,0,0.45); }}
        .btn-copy-img {{ flex: 1; background: linear-gradient(135deg, #0284C7 0%, #2563EB 50%, #4F46E5 100%); color: #FFFFFF; border: 1px solid rgba(125, 211, 252, 0.6); padding: 13px 20px; border-radius: 10px; font-size: 14.5px; font-weight: 800; cursor: pointer; text-align: center; box-shadow: 0 4px 15px rgba(37, 99, 235, 0.45); }}
        .btn-save-img {{ background: rgba(30, 41, 59, 0.9); color: #E2E8F0; border: 1px solid #475569; padding: 13px 18px; border-radius: 10px; font-size: 13.5px; font-weight: 700; cursor: pointer; }}
        #capture-board {{ position: relative; background-color: #060911; background-image: radial-gradient(at 0% 0%, rgba(56, 189, 248, 0.14) 0px, transparent 45%), radial-gradient(at 100% 0%, rgba(168, 85, 247, 0.12) 0px, transparent 45%), radial-gradient(at 50% 100%, rgba(16, 185, 129, 0.10) 0px, transparent 50%), radial-gradient(rgba(255, 255, 255, 0.045) 1px, transparent 1px); background-size: 100% 100%, 100% 100%, 100% 100%, 20px 20px; border: 1.5px solid rgba(148, 163, 184, 0.25); border-radius: 22px; padding: 26px; box-shadow: 0 22px 48px rgba(0, 0, 0, 0.7); overflow: hidden; }}
        .glass-panel {{ background: rgba(15, 23, 42, 0.78); backdrop-filter: blur(12px); border: 1px solid rgba(148, 163, 184, 0.16); border-radius: 16px; box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08); }}
        .kpi-card {{ background: linear-gradient(180deg, rgba(30, 41, 59, 0.55) 0%, rgba(15, 23, 42, 0.85) 100%); border: 1px solid rgba(148, 163, 184, 0.2); border-radius: 14px; padding: 14px 12px; text-align: center; box-shadow: 0 6px 16px rgba(0,0,0,0.25); }}
        .brand-footer {{ margin-top: 16px; padding-top: 10px; border-top: 1px solid rgba(148, 163, 184, 0.14); display: flex; justify-content: space-between; align-items: center; font-size: 10.5px; color: #64748B; font-weight: 600; letter-spacing: 0.4px; }}
    </style></head><body>
        <div class="top-action-bar">
            <button id="copyBtn" class="btn-copy-img" onclick="copyBoardAsImage()">📸 블로그 / 카페용 초고화질 인포그래픽 이미지 한 번에 복사하기 (클릭 후 Ctrl+V 붙여넣기)</button>
            <button class="btn-save-img" onclick="downloadBoardAsPNG()">💾 고해상도 PNG 저장</button>
        </div>
        <div id="capture-board">{card_inner_html}<div class="brand-footer"><span>⚽ PRO FOOTBALL SCOUTING & VALUATION ANALYTICS (V9 ULTRA EDITION)</span><span>DATA SOURCE: TRANSFERMARKT · FOTMOB · 15-FACTOR PROPRIETARY MODEL</span></div></div>
        <script>
        async function copyBoardAsImage() {{
            const btn = document.getElementById('copyBtn'); const origText = btn.innerHTML;
            btn.innerHTML = '⏳ 3배율(Ultra-HD) 고화질 그래픽 이미지를 생성하여 클립보드에 복사 중입니다...'; btn.style.background = '#059669';
            try {{
                const canvas = await html2canvas(document.getElementById('capture-board'), {{ scale: 3.0, backgroundColor: '#060911', useCORS: true, logging: false }});
                canvas.toBlob(async function(blob) {{
                    try {{
                        await navigator.clipboard.write([new ClipboardItem({{ 'image/png': blob }})]);
                        btn.innerHTML = '✅ 초고화질 이미지 복사 완료! 지금 블로그/카페 글쓰기 창에 붙여넣기(Ctrl+V) 하세요!'; btn.style.background = '#10B981';
                        setTimeout(() => {{ btn.innerHTML = origText; btn.style.background = 'linear-gradient(135deg, #0284C7 0%, #2563EB 50%, #4F46E5 100%)'; }}, 4000);
                    }} catch (err) {{
                        const link = document.createElement('a'); link.download = '{filename}.png'; link.href = canvas.toDataURL('image/png'); link.click();
                        btn.innerHTML = '📥 브라우저 보안 정책으로 인해 초고화질 PNG 파일로 즉시 다운로드되었습니다!';
                        setTimeout(() => {{ btn.innerHTML = origText; btn.style.background = 'linear-gradient(135deg, #0284C7 0%, #2563EB 50%, #4F46E5 100%)'; }}, 4000);
                    }}
                }}, 'image/png');
            }} catch (e) {{ btn.innerHTML = '⚠️ 복사 오류: 우측 고해상도 PNG 저장 버튼을 눌러주세요.'; }}
        }}
        async function downloadBoardAsPNG() {{
            const canvas = await html2canvas(document.getElementById('capture-board'), {{ scale: 3.0, backgroundColor: '#060911', useCORS: true, logging: false }});
            const link = document.createElement('a'); link.download = '{filename}.png'; link.href = canvas.toDataURL('image/png'); link.click();
        }}
        </script></body></html>"""
    components.html(full_doc, height=height, scrolling=True)

# ================= [AI 자동화 엔진] 실시간 모델 탐색 · TM 스샷 · FotMob 영어 스샷 번역 추출 =================
DEFAULT_GEMINI_API_KEY = ""  # 로컬 전용 자동 키 입력칸 (Streamlit Cloud 배포 시 비워두고 Secrets 사용)

FALLBACK_MODEL_CANDIDATES = [
    "gemini-flash-latest",
    "gemini-pro-latest",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.0-flash",
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.5-flash-lite"
]

AI_SEARCH_SEASON_OPTIONS = [
    "2025/26 시즌",
    "2024/25 시즌",
    "2026/27 시즌",
    "2027/28 시즌",
    "2028/29 시즌",
    "✏️ 직접 입력 (새 시즌 추가)"
]

def get_auto_gemini_key():
    try:
        sec_key = st.secrets.get("GEMINI_API_KEY", "")
        if sec_key: return str(sec_key).strip().strip('"').strip("'")
    except Exception: pass
    return DEFAULT_GEMINI_API_KEY.strip().strip('"').strip("'")

def get_gemini_endpoint(api_key, model_name):
    return f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"

def get_gemini_headers(api_key):
    clean_key = str(api_key).strip().strip('"').strip("'")
    return {"Content-Type": "application/json", "x-goog-api-key": clean_key}

def _model_priority_key(m_name):
    m = m_name.lower()
    if "flash-latest" in m: return (0, m)
    if "3." in m and "flash" in m and "lite" not in m: return (1, m)
    if "3." in m and "pro" in m: return (2, m)
    if "3." in m and "lite" in m: return (3, m)
    if "2.5-flash" in m and "lite" not in m: return (4, m)
    if "2.5-pro" in m: return (5, m)
    if "pro-latest" in m: return (6, m)
    if "flash" in m: return (7, m)
    return (8, m)

def _probe_single_model(args):
    clean_key, m_name = args
    url = get_gemini_endpoint(clean_key, m_name)
    headers = get_gemini_headers(clean_key)
    payload = {"contents": [{"role": "user", "parts": [{"text": "OK"}]}]}
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=10)
        if r.status_code == 200 and "candidates" in r.json():
            return (m_name, True, "OK")
        err_msg = r.json().get("error", {}).get("message", "") if "application/json" in r.headers.get("Content-Type", "") else ""
        return (m_name, False, f"{r.status_code}: {err_msg[:35]}")
    except Exception as e:
        return (m_name, False, f"ERR: {str(e)[:25]}")

@st.cache_data(ttl=3600, show_spinner=False)
def probe_all_gemini_models(api_key):
    clean_key = str(api_key).strip().strip('"').strip("'")
    if not clean_key: return [], []
    dynamic_models = []
    try:
        lr = requests.get("https://generativelanguage.googleapis.com/v1beta/models", headers=get_gemini_headers(clean_key), timeout=10)
        if lr.status_code == 200:
            for item in lr.json().get("models", []):
                nm = item.get("name", "").replace("models/", "")
                methods = item.get("supportedGenerationMethods", [])
                if "generateContent" in methods and "gemini" in nm.lower():
                    if not any(bad in nm.lower() for bad in ["tts", "image", "audio", "robotics", "computer-use"]):
                        dynamic_models.append(nm)
    except Exception:
        pass

    candidates = sorted(list(set(dynamic_models + FALLBACK_MODEL_CANDIDATES)), key=_model_priority_key)[:15]
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(_probe_single_model, [(clean_key, m) for m in candidates]))
    working = [m for m, ok, _ in results if ok]
    return working, results

def call_gemini_with_fallback(api_key, parts, use_search=False, preferred_model=""):
    clean_key = str(api_key).strip().strip('"').strip("'")
    headers = get_gemini_headers(clean_key)
    working_list = st.session_state.get("working_gemini_models", [])
    base_order = working_list if working_list else FALLBACK_MODEL_CANDIDATES
    models_to_try = ([preferred_model] if preferred_model else []) + [m for m in base_order if m != preferred_model]
    last_err = ""
    st.session_state["last_grounding_sources"] = []

    search_modes = [True, False] if use_search else [False]
    for search_flag in search_modes:
        for m_name in models_to_try:
            url = get_gemini_endpoint(clean_key, m_name)
            payload = {"contents": [{"role": "user", "parts": parts}]}
            if search_flag:
                payload["tools"] = [{"google_search": {}}]
            try:
                r = requests.post(url, headers=headers, json=payload, timeout=45)
                if r.status_code == 429:
                    time.sleep(2.0)
                    r = requests.post(url, headers=headers, json=payload, timeout=45)
                if r.status_code == 200:
                    rj = r.json()
                    cands = rj.get("candidates", [])
                    if cands:
                        txt = "".join([p.get("text", "") for p in cands[0].get("content", {}).get("parts", [])])
                        gm = cands[0].get("groundingMetadata", {})
                        srcs = []
                        for ch in gm.get("groundingChunks", []):
                            web_info = ch.get("web", {})
                            if web_info.get("uri"):
                                srcs.append({"title": web_info.get("title", "웹 출처"), "uri": web_info.get("uri")})
                        st.session_state["last_grounding_sources"] = srcs[:6]
                        if txt.strip():
                            mode_tag = f"{m_name} (실시간 웹검색)" if (use_search and search_flag) else (f"{m_name} (내장지식 폴백)" if use_search else m_name)
                            return txt, mode_tag, None
                last_err = f"{m_name} (HTTP {r.status_code})"
            except Exception as e:
                last_err = f"{m_name} ({e})"
    return "", "", last_err

def gemini_extract_roster_from_image(api_key, img_bytes, mime_type, preferred_model=""):
    b64_data = base64.b64encode(img_bytes).decode("utf-8")
    prompt = """이 축구 이적시장(Transfermarkt 영입/방출) 스크린샷에서 모든 선수 명단을 추출해 JSON 배열로만 출력해줘. 마크다운이나 설명 없이 오직 JSON 배열만 출력해.
규칙:
- name: 선수 영문 정식 이름 (예: "Christos Tzolis", "Bruno Guimarães")
- age: 표에 적힌 나이 (정수, 예: 24)
- trade_type: In(영입) 표에 있으면 "IN", Out(방출) 표에 있으면 "OUT"
- from_team: 원소속팀 짧은 한글명, 띄어쓰기 없이 (예: "클럽브뤼헤", "뉴캐슬", "아스톤빌라", "아스널")
- to_team: 이적팀 짧은 한글명, 띄어쓰기 없이 (예: "아스널", "맨시티", "리버풀")
- tm: 표의 'Market value' 열에 적힌 시장가치 (만 유로 단위 정수. 예: €40.00m -> 4000, €70.00m -> 7000, €300k -> 30, 미표기 -> 0)
- fee: 표의 'Fee' 열에 적힌 실제 이적료 (만 유로 단위 정수. 예: €40.00m -> 4000, €59.60m -> 5960, free transfer / End of loan / loan transfer -> 0)
- transfer_type: "일반 완전 이적", "단순 1년 임대", "임대 후 의무 영입", "임대 후 선택 영입", "FA 자유계약 영입", "비공개 이적" 중 하나
출력 예시:
[{"name":"Christos Tzolis","age":24,"trade_type":"IN","from_team":"클럽브뤼헤","to_team":"아스널","tm":4000,"fee":4000,"transfer_type":"일반 완전 이적"}]"""
    parts = [{"text": prompt}, {"inline_data": {"mime_type": mime_type, "data": b64_data}}]
    txt, used_m, err = call_gemini_with_fallback(api_key, parts, use_search=False, preferred_model=preferred_model)
    if err: return [], used_m, err
    try:
        m_arr = re.search(r'\[.*\]', txt, re.DOTALL)
        return (json.loads(m_arr.group(0)) if m_arr else []), used_m, None
    except Exception as e:
        return [], used_m, f"JSON 파싱 오류: {e}"

def gemini_search_player_stats(api_key, p_info, preferred_model="", target_season="2025/26 시즌"):
    tm_from_shot = int(float(p_info.get("tm", 0) or 0))
    age_from_shot = int(float(p_info.get("age", 0) or 0))
    tm_rule = f"스샷에 명시된 이적 당시 TM 시장가치 {tm_from_shot}을 그대로 사용" if tm_from_shot > 0 else "Transfermarkt 최신 시장가치 (만 유로 정수, 예: €40m -> 4000)"
    age_rule = f"스샷에 명시된 나이 {age_from_shot}을 그대로 사용" if age_from_shot > 0 else "만 나이 정수"
    prompt = f"""축구 선수 '{p_info.get('name')}' (원소속팀: {p_info.get('from_team')}, 이적팀: {p_info.get('to_team')}, 스샷 TM시장가치: {tm_from_shot}만€, 이적료: {p_info.get('fee')}만€, 구분: {p_info.get('trade_type')})의 **반드시 '{target_season}' 정규리그 기록 및 최근 3시즌 커리어·주발·이적 배경**을 웹 검색해서 아래 JSON 형식으로만 출력해줘.
⚠️ 매우 중요: 시즌 스탯은 반드시 '{target_season}' 기록만 사용하며, 확인되지 않은 세부 스탯은 억지로 지어내지 말고 0으로 기입해.
규칙:
1. name: 영문 정식 표기 / nat: 한글 국적 (예: "그리스", "브라질", "잉글랜드") / from_team, to_team: 띄어쓰기 없는 짧은 한글 구단명
2. age: {age_rule} / tm: {tm_rule} / fee: {p_info.get('fee')} (만 유로 정수) / wage: 무조건 0
3. pos: 반드시 ["ST/CF", "WG/CAM", "CM/CDM", "RB/LB/WB", "CB", "GK"] 중 하나
4. sub_pos: 보조 포지션이 있으면 ["ST", "LW", "RW", "CAM", "CM", "CDM", "LB/LWB", "RB/RWB", "CB", "GK"] 중 해당 항목 배열, 없으면 []
5. from_league, to_league: 한글 리그명 (예: "잉글랜드 프리미어리그", "벨기에 주필러 프로 리그", "스페인 라리가", "독일 분데스리가", "이탈리아 세리에 A", "프랑스 리그 1")
6. buying_tier: 영입 구단 규모 ("Tier 1", "Tier 2", "Tier 3", "Tier 4", "Tier 5" 중 하나)
7. contract: 잔여 계약 ("6개월 이하", "1년 남음", "2년 남음", "3년 남음", "4년 이상" 중 하나)
8. reg_status: 잉글랜드 국적의 EPL 이적이면 "홈그로운", 아니면 "일반"
9. foot: 주발 ("오른발", "왼발", "양발" 중 하나 — Transfermarkt 기준 정확히 확인)
10. seller_context: 파는 구단 사정 ("라이벌 할증", "일반 협상", "전력 외", "강등/재정 급매" 중 하나 — 같은 리그 상위권 직접 경쟁팀 간 이적이면 "라이벌 할증", 강등/PSR 급매면 "강등/재정 급매", 전력 외/이적요청이면 "전력 외", 그 외 "일반 협상")
11. multi_season: 최근 3시즌 1군 주전 검증도 ("3시즌+ 연속 검증", "2시즌 연속 검증", "원시즌 원더 주의", "표본 부족" 중 하나 — 최근 3시즌 연속 주전 활약이면 "3시즌+ 연속 검증", 2시즌이면 "2시즌 연속 검증", 직전 시즌에 처음 1군 주전 돌파했으면 "원시즌 원더 주의", 유망주/출전 부족이면 "표본 부족")
12. tackles: 수비수/미드필더는 FotMob '수비적 행동(Defensive Actions)' 총합 우선, 확인 불가 시 태클 성공 수
13. evidence: 아래 4가지를 한국어 줄바꿈(\\n)으로 간결하게 정리한 검수 리포트 문자열:
    - 📅 참고 시즌 및 3시즌 검증: ({target_season} 소속 및 최근 3시즌 출전 흐름 근거)
    - 📊 주요 스탯·가치·주발 근거: (출전/골/도움/평점, TM 가치, 주발 확인 근거)
    - ⚙️ 협상·가중치 판단 근거: (파는 구단 사정/라이벌 여부, 구단 티어, 잔여 계약, 포지션 선택 이유)
    - ⚠️ 미확인/보완 필요 항목: (웹에서 못 찾아 0으로 둔 항목이나 2번 탭 FotMob 스샷 보완 권장 안내)
JSON 키 목록:
{{"name":"","nat":"","age":25,"from_team":"","to_team":"","from_league":"","to_league":"","buying_tier":"Tier 2","contract":"2년 남음","pos":"CM/CDM","sub_pos":[],"reg_status":"일반","foot":"오른발","seller_context":"일반 협상","multi_season":"2시즌 연속 검증","tm":4500,"fee":5000,"wage":0,"matches":30,"starts":28,"mins":2500,"rating":7.15,"goals":5,"xg":4.5,"assists":4,"xa":3.8,"shots":35,"sot":15,"chances":0,"big_chances":3,"pk":0,"dribbles":15,"touches_box":40,"tackles":180,"pass_pct":86.0,"duels_pct":58.0,"aerial_pct":55.0,"gk_saves":0,"gk_conceded":0,"gk_prevented":0.0,"gk_cs":0,"gk_errors":0,"gk_claims":0,"evidence":""}}"""
    txt, used_m, err = call_gemini_with_fallback(api_key, [{"text": prompt}], use_search=True, preferred_model=preferred_model)
    if err: return {}, used_m, err
    try:
        m_obj = re.search(r'\{.*\}', txt, re.DOTALL)
        return (json.loads(m_obj.group(0)) if m_obj else {}), used_m, None
    except Exception as e:
        return {}, used_m, f"JSON 파싱 오류: {e}"

def gemini_extract_fotmob_stats_from_images(api_key, img_files_list, is_gk=False, preferred_model=""):
    pos_hint = "골키퍼(GK)" if is_gk else "필드 플레이어"
    prompt = f"""업로드된 FotMob 선수 시즌 스탯 스크린샷({len(img_files_list)}장, 영문 또는 한글)을 모두 합쳐서 정확히 읽고, 아래 JSON 형식으로만 출력해줘. 마크다운이나 설명 없이 오직 JSON 객체만 출력해.
현재 선수 포지션 유형: {pos_hint}
⚠️ 핵심 규칙:
1. 스크린샷에 실제로 보이는 숫자만 정확히 추출하고, 스크린샷에 안 보이는 항목은 절대 추측하지 말고 반드시 null 로 출력해.
2. 'Per 90'(90분당) 수치가 아니라 반드시 **시즌 총합(Total)** 숫자를 읽어줘. (예: Matches, Started, Minutes played, Goals, xG, Shots, Shots on target, Penalties / Penalty goals, Assists, xA, Chances created, Big chances created, Successful dribbles, Touches in opposition box)
3. 퍼센트 항목(Pass accuracy, Duels won %, Aerial duels won %)은 '%' 기호를 뺀 숫자(예: 84.5)로 출력해.
4. tackles 항목: 'Defensive actions'(수비적 행동) 총합이 보이면 그 숫자를 우선 넣고, 없으면 'Tackles won' 또는 'Tackles' 총합을 넣어줘.
5. 골키퍼 항목(해당 시): Saves(gk_saves), Goals conceded(gk_conceded), Goals prevented(gk_prevented, 음수 가능), Clean sheets(gk_cs), Errors led to goal(gk_errors), High claims(gk_claims)
6. summary: 스크린샷에서 읽어온 주요 항목들을 한국어 한 줄로 요약해줘 (예: "34경기 2910분 · 16골(xG 14.2) 8도움(xA 6.5) · 평점 7.58 인식 완료")
JSON 키 목록:
{{"matches":null,"starts":null,"mins":null,"rating":null,"goals":null,"xg":null,"shots":null,"sot":null,"pk":null,"assists":null,"xa":null,"chances":null,"big_chances":null,"pass_pct":null,"dribbles":null,"touches_box":null,"duels_pct":null,"aerial_pct":null,"tackles":null,"gk_saves":null,"gk_conceded":null,"gk_prevented":null,"gk_cs":null,"gk_errors":null,"gk_claims":null,"summary":""}}"""
    parts = [{"text": prompt}]
    for img_bytes, mime_type in img_files_list:
        parts.append({"inline_data": {"mime_type": mime_type, "data": base64.b64encode(img_bytes).decode("utf-8")}})
    txt, used_m, err = call_gemini_with_fallback(api_key, parts, use_search=False, preferred_model=preferred_model)
    if err: return {}, used_m, err
    try:
        m_obj = re.search(r'\{.*\}', txt, re.DOTALL)
        return (json.loads(m_obj.group(0)) if m_obj else {}), used_m, None
    except Exception as e:
        return {}, used_m, f"JSON 파싱 오류: {e}"

if "extracted_roster" not in st.session_state:
    st.session_state["extracted_roster"] = []
if "working_gemini_models" not in st.session_state:
    st.session_state["working_gemini_models"] = []
if "last_ai_evidence" not in st.session_state:
    st.session_state["last_ai_evidence"] = None
if "last_grounding_sources" not in st.session_state:
    st.session_state["last_grounding_sources"] = []
if "ai_target_season_sel" not in st.session_state:
    st.session_state["ai_target_season_sel"] = "2025/26 시즌"
if "ai_target_season_custom" not in st.session_state:
    st.session_state["ai_target_season_custom"] = "2029/30 시즌"
if "last_fotmob_ocr_msg" not in st.session_state:
    st.session_state["last_fotmob_ocr_msg"] = None

with st.sidebar:
    st.markdown("### 🤖 제미나이 AI 자동화 설정")
    auto_key_init = get_auto_gemini_key()
    if "gemini_api_key_val" not in st.session_state:
        st.session_state["gemini_api_key_val"] = auto_key_init
    gemini_api_key = st.text_input("Gemini API 키 (자동 로드)", value=st.session_state["gemini_api_key_val"], type="password", key="sb_gemini_key_input")
    st.session_state["gemini_api_key_val"] = gemini_api_key.strip().strip('"').strip("'")
    if st.session_state["gemini_api_key_val"]:
        working_models, probe_results = probe_all_gemini_models(st.session_state["gemini_api_key_val"])
        st.session_state["working_gemini_models"] = working_models
        if working_models:
            active_gemini_model = working_models[0]
            st.caption(f"🟢 사용 가능 {len(working_models)}/{len(probe_results)}개 · 최우선: **{active_gemini_model}**")
        else:
            active_gemini_model = ""
            st.caption("🔴 사용 가능 모델 없음 (아래 목록에서 오류 확인)")
        with st.expander(f"📋 AI 모델 탐색 결과 ({len(working_models)}개 통과 / {len(probe_results)}개)", expanded=False):
            for m_nm, is_ok, msg in probe_results:
                if is_ok: st.markdown(f"🟢 `{m_nm}`")
            for m_nm, is_ok, msg in probe_results:
                if not is_ok: st.markdown(f"🔴 `{m_nm}` ({msg})")
        if st.button("🔄 사용 가능 AI 모델 전체 재탐색", use_container_width=True, key="sb_retest_gemini"):
            probe_all_gemini_models.clear()
            st.rerun()
    else:
        active_gemini_model = ""
        st.caption("⚪ 키 입력 시 스샷 명단 추출 & 자동 검색 활성화")
    st.markdown("---")
    st.markdown("### 💱 실시간 환율 기준 설정")
    rate_krw = st.number_input("1 유로(€) 당 원화(₩) 환율", min_value=1000, max_value=2500, value=1500, step=10, key="sb_rate_krw")
    rate_gbp = st.number_input("1 유로(€) 당 파운드(£) 환율", min_value=0.50, max_value=1.20, value=0.86, step=0.01, format="%.2f", key="sb_rate_gbp")
    st.markdown("---")
    st.markdown("### 🛡️ 구단 로고 사전 조회 & 수정")
    st.caption(f"구글 드라이브 폴더 자동 인식 구단: **{len(scanned_drive_logos)}개**")
    if st.button("🔄 드라이브 로고 폴더 새로고침", use_container_width=True, key="sb_refresh_drive_btn"):
        st.cache_data.clear()
        st.rerun()
    with st.expander("구단 로고 직접 확인 / 변경하기", expanded=False):
        known_clubs = sorted(list(st.session_state["custom_club_logos"].keys()))
        sel_club_edit = st.selectbox("등록된 구단 확인", ["+ 새 구단 직접 입력"] + known_clubs, key="sb_logo_sel")
        target_club_key = st.text_input("구단명 입력", value="" if sel_club_edit == "+ 새 구단 직접 입력" else sel_club_edit, key="sb_logo_name")
        curr_logo_val = st.session_state["custom_club_logos"].get(target_club_key.strip(), "")
        new_logo_val = st.text_input("구단 로고 링크", value=curr_logo_val, key="sb_logo_url")
        if curr_logo_val:
            preview_b64 = url_to_base64_img(curr_logo_val)
            if preview_b64: st.markdown(f"<div style='text-align:center; padding:6px; background:#0F172A; border-radius:8px;'><img src='{preview_b64}' style='height:48px; object-fit:contain;'/></div>", unsafe_allow_html=True)
        if st.button("💾 구단 로고 사전에 저장/수정", use_container_width=True, key="sb_logo_save_btn"):
            if target_club_key.strip() and new_logo_val.strip():
                st.session_state["custom_club_logos"][target_club_key.strip()] = new_logo_val.strip()
                st.cache_data.clear()
                st.rerun()
    st.markdown("---")
    st.markdown("### 🧮 영국/국내 보도 금액 변환기")
    conv_gbp_m = st.number_input("파운드 이적료 (£m, 백만 파운드)", min_value=0.0, value=0.0, step=1.0, key="sb_conv_gbp_m")
    if conv_gbp_m > 0:
        eur_man_from_gbp = int(round((conv_gbp_m * 100.0) / rate_gbp))
        st.info(f"➔ **{fmt_tm_kor(eur_man_from_gbp)}**")
        if st.button("실제 이적료 칸에 바로 적용", use_container_width=True, key="apply_gbp_fee"):
            if "current_form" in st.session_state:
                st.session_state["current_form"]["fee"] = eur_man_from_gbp
                st.session_state["form_key_id"] += 1
                st.rerun()
    conv_gbp_k = st.number_input("파운드 주급 (£k/주, 천 파운드)", min_value=0.0, value=0.0, step=5.0, key="sb_conv_gbp_k")
    if conv_gbp_k > 0:
        eur_man_wage_from_gbp = round((conv_gbp_k / 10.0) / rate_gbp, 1)
        st.info(f"➔ 주급 **`{eur_man_wage_from_gbp}` 만 유로 (€/주)**")
        if st.button("선수 주급 칸에 바로 적용", use_container_width=True, key="apply_gbp_wage"):
            if "current_form" in st.session_state:
                st.session_state["current_form"]["wage"] = eur_man_wage_from_gbp
                st.session_state["form_key_id"] += 1
                st.rerun()
    conv_krw_eok = st.number_input("원화 이적료 (억원)", min_value=0.0, value=0.0, step=10.0, key="sb_conv_krw")
    if conv_krw_eok > 0:
        eur_man_from_krw = int(round((conv_krw_eok * 100000000.0) / (rate_krw * 10000.0)))
        st.info(f"➔ **{fmt_tm_kor(eur_man_from_krw)}**")

st.title("⚽ 프로페셔널 축구 이적시장 15대 가중치 분석 & 스카우팅 데이터룸")

LEAGUE_WEIGHTS = {
    "잉글랜드 프리미어리그 (EPL 1부)": 1.00, "스페인 라리가 (La Liga 1부)": 0.92, "독일 분데스리가 (Bundesliga 1부)": 0.91,
    "이탈리아 세리에 A (Serie A 1부)": 0.90, "프랑스 리그 1 (Ligue 1 1부)": 0.88, "잉글랜드 챔피언십 (EFL 2부)": 0.80,
    "포르투갈 프리메이라리가 (1부)": 0.78, "네덜란드 에레디비시 (Eredivisie 1부)": 0.77, "벨기에 주필러 프로 리그 (1부)": 0.75,
    "브라질 세리에 A (Brasileirão 1부)": 0.68, "독일 2. 분데스리가 (2부)": 0.67, "스페인 라리가 2 (세군다 2부)": 0.66,
    "튀르키예 쉬페르리그 (1부)": 0.65, "이탈리아 세리에 B (2부)": 0.64, "미국 메이저리그사커 (MLS 1부)": 0.64,
    "멕시코 리가 MX (1부)": 0.63, "스위스 슈퍼리그 (1부)": 0.62, "오스트리아 분데스리가 (1부)": 0.62,
    "덴마크 수페르리가 (1부)": 0.61, "스코틀랜드 프리미어십 (1부)": 0.60, "아르헨티나 프리메라 디비시온 (1부)": 0.60,
    "폴란드 엑스트라클라사 (1부)": 0.55, "프랑스 리그 2 (2부)": 0.55, "그리스 슈퍼리그 (1부)": 0.54,
    "사우디 프로리그 (SPL 1부)": 0.52, "일본 J1리그 (1부)": 0.50, "대한민국 K리그1 (1부)": 0.48,
    "스웨덴 알스벤스칸 (1부)": 0.48, "노르웨이 엘리테세리엔 (1부)": 0.47, "일본 J2리그 (2부)": 0.35,
    "대한민국 K리그2 (2부)": 0.33, "기타 리그": 0.30
}

def get_valuation_league_weight(league_key_or_name):
    raw_w = LEAGUE_WEIGHTS.get(league_key_or_name, None)
    if raw_w is None: raw_w = next((v for k, v in LEAGUE_WEIGHTS.items() if str(league_key_or_name).strip() and str(league_key_or_name).strip() in k), 0.85)
    if raw_w >= 0.88: return round(1.0 - (1.0 - raw_w) * 0.45, 3)
    elif raw_w >= 0.75: return round(1.0 - (1.0 - raw_w) * 0.50, 3)
    else: return round(1.0 - (1.0 - raw_w) * 0.65, 3)

TRACKED_LEAGUE_NAMES = ["프리미어리그", "라리가", "분데스리가", "세리에 A", "리그 1", "에레디비시", "포르투갈", "벨기에", "튀르키예", "챔피언십"]

CLUB_TIERS = {
    "Tier 1: 엘리트 메가클럽 (레알, 맨시티, 바이에른, PSG 등)": 1.12,
    "Tier 2: 빅클럽 (아스날, 리버풀, 첼시, 바르샤, 유벤투스 등)": 1.08,
    "Tier 3: 중상위권 클럽 (토트넘, AT마드리드, 도르트문트, 뉴캐슬, 빌라 등)": 1.04,
    "Tier 4: 중하위권 클럽 (EPL 중하위, 타 빅리그 중위권)": 1.00,
    "Tier 5: 소형/셀링 클럽 (중소리그, 2부리그, K/J리그)": 0.95
}

CONTRACT_WEIGHTS = {
    "6개월 이하 (FA 임박/겨울 이적, -20%)": 0.80, "1년 남음 (재계약 분기점, -6%)": 0.94,
    "2년 남음 (표준 계약 기준선, 1.00)": 1.00, "3년 남음 (구단 협상 우위, +6%)": 1.06,
    "4년 이상 (장기 계약/바이아웃, +12%)": 1.12
}

POSITION_WEIGHTS = {
    "스트라이커 / 센터포워드 (ST/CF, +3%)": 1.03, "윙어 / 공격형 미드필더 (WG/CAM, +2%)": 1.02,
    "중앙 / 수비형 미드필더 (CM/CDM, 기준)": 1.00, "풀백 / 윙백 (RB/LB/WB, -1%)": 0.99,
    "센터백 (CB, 기준)": 1.00, "골키퍼 (GK, -3%)": 0.97
}

VERSATILITY_WEIGHTS = {
    "단일 포지션 전담 (1개 포지션, 기준)": 1.00, "듀얼 롤 (2개 포지션 소화, +1%)": 1.01, "만능 유틸리티 (3개 이상 소화, +2%)": 1.02
}

REGISTRATION_WEIGHTS = {
    "일반 (EU 국적자 / 쿼터 이슈 없음, 기준)": 1.00, "🏴󠁧󠁢󠁥󠁮󠁧󠁿 EPL 홈그로운 (Home-Grown 충족, +4%)": 1.04,
    "🏛️ 구단 자체 유스 출신 (Club-Trained, +2%)": 1.02, "🇪🇸🇮🇹 비EU 쿼터 소모 (Non-EU Quota, -2%)": 0.98
}

TRANSFER_TYPE_WEIGHTS = {
    "일반 완전 이적 (Permanent, 기준)": 1.00, "단순 1년 임대 (Simple Loan, 1년 임대 기준 평가)": 0.20,
    "임대 후 의무 영입 (Loan w/ Obligation, 총액 완전이적 기준)": 1.00, "임대 후 선택 영입 (Loan w/ Option, 1년 임대+옵션 기준)": 0.20,
    "바이백 조항 포함 이적 (Buy-back Clause, -5%)": 0.95, "셀온 지분 포함 이적 (Sell-on Clause, -3%)": 0.97,
    "비공개 이적 (Undisclosed, 시장적정가 1:1 수렴 추정)": 1.00, "FA 자유계약 영입 (Free Transfer, 계약금/주급 기준)": 1.00
}

BIG_STAGE_WEIGHTS = {
    "🌟 UCL 본선 16강+ / 주요 A매치 핵심 주전 (+3%)": 1.03, "🔥 UEL/UECL 본선 또는 국대 A매치 주전 (+1%)": 1.01, "⚖️ 유럽대항전 / 메이저 국대 경험 없음 (기준)": 1.00
}

INJURY_WEIGHTS = {
    "🛡️ 철강왕 (직전 1년 결장 거의 없음, +2%)": 1.02, "⚖️ 일반적인 수준 (직전 1년 경미한 1~3주 결장, 기준)": 1.00,
    "⚠️ 잦은 근육/잔부상 (직전 1년 4~8주 결장, -4%)": 0.96, "🚨 직전 1년 내 장기 부상 이력 (십자인대/골절 등 3개월+, -8%)": 0.92
}

URGENCY_WEIGHTS = {
    "⚖️ 일반 보강 / 뎁스 자원 (기준)": 1.00, "🔥 최우선 보강 타겟 (선발진 명확한 취약, +4%)": 1.04, "🚨 비상사태 / 대체불가 타겟 (핵심이탈·패닉바이, +8%)": 1.08
}

# [신규 13~15대 가중치] 파는 구단 사정(라이벌/급매) · 주발 희소성 · 멀티 시즌 검증도
SELLER_CONTEXT_WEIGHTS = {
    "⚖️ 일반 협상 / 정상 매각 (기준)": 1.00,
    "⚔️ 같은 리그 직접 경쟁 라이벌 할증 (+10%)": 1.10,
    "📉 감독 구상 외 / 이적 요청·태업 (-8%)": 0.92,
    "🚨 소속팀 강등 / PSR·재정 압박 급매 (-15%)": 0.85
}

FOOT_OPTIONS = [
    "🦶 오른발잡이 (Right, 기준)",
    "🦶 왼발잡이 (Left, CB·FB·WG/CAM +3%)",
    "⚡ 양발잡이 (Both, 전 포지션 +3%)"
]

MULTI_SEASON_WEIGHTS = {
    "🌟 3시즌+ 연속 검증 (꾸준한 핵심 주전, +4%)": 1.04,
    "⚖️ 2시즌 연속 검증 (표준 주전, 기준)": 1.00,
    "⚠️ 첫 풀시즌 돌파 / 원시즌 원더 주의 (-5%)": 0.95,
    "🌱 유망주 / 1군 풀시즌 표본 부족 (-3%)": 0.97
}

def get_foot_weight(foot_str, position_name):
    fs = str(foot_str)
    if "양발" in fs:
        return 1.03
    if "왼발" in fs:
        if any(k in str(position_name) for k in ["CB", "RB/LB/WB", "WG/CAM", "센터백", "풀백", "윙백", "윙어", "공격형"]):
            return 1.03
    return 1.00

def get_positional_age_weight(age, position_name):
    if any(k in position_name for k in ["ST/CF", "WG/CAM", "스트라이커", "윙어"]):
        return 1.25 if age <= 19 else (1.18 if age <= 21 else (1.12 if age <= 23 else (1.05 if age <= 27 else (1.00 if age <= 29 else (0.94 if age <= 31 else (0.82 if age <= 34 else 0.68))))))
    elif any(k in position_name for k in ["GK", "CB", "골키퍼", "센터백"]):
        return 1.20 if age <= 19 else (1.14 if age <= 21 else (1.10 if age <= 23 else (1.05 if age <= 27 else (1.03 if age <= 29 else (0.98 if age <= 31 else (0.92 if age <= 34 else 0.80))))))
    else:
        return 1.22 if age <= 19 else (1.16 if age <= 21 else (1.12 if age <= 23 else (1.05 if age <= 27 else (1.01 if age <= 29 else (0.95 if age <= 31 else (0.86 if age <= 34 else 0.72))))))

def compute_loan_evaluation(full_fair_val, loan_fee_in, weekly_wage_in, is_option_loan=False, is_out_side=False):
    annual_wage = weekly_wage_in * 52.0
    if loan_fee_in > 0 and annual_wage > 0: bench_1yr, actual_1yr = max(150.0, full_fair_val * 0.16), loan_fee_in + annual_wage
    elif loan_fee_in > 0 and annual_wage == 0: bench_1yr, actual_1yr = max(100.0, full_fair_val * 0.08), loan_fee_in
    elif loan_fee_in == 0 and annual_wage > 0: bench_1yr, actual_1yr = max(100.0, full_fair_val * 0.10), annual_wage
    else: return 0.0, 0.0, 0.15 if is_option_loan else 0.0, "⚖️ 무상/조건 미입력 임대 (기준 평점)"

    diff_loan = actual_1yr - bench_1yr
    overpay_loan_pct = (diff_loan / bench_1yr) * 100.0 if bench_1yr > 0 else 0.0
    mult = 1.0 if is_out_side else -1.0
    score_delta = max(-2.2, min(1.4, mult * (overpay_loan_pct / 35.0))) + (0.15 if (is_option_loan and not is_out_side) else 0.0)
    opt_tag = "선택옵션 임대" if is_option_loan else "단순 1년 임대"
    st_lbl = f"⚖️ 적정 조건 {opt_tag}" if abs(overpay_loan_pct) <= 12.0 else (f"⚠️ {'고수익 임대 방출' if is_out_side else '고비용 임대 영입'} (+{overpay_loan_pct:.1f}%)" if overpay_loan_pct > 12.0 else f"💎 {'저비용 꿀임대 영입' if not is_out_side else '저수익 임대 방출'} ({overpay_loan_pct:.1f}%)")
    return round(diff_loan, 1), round(overpay_loan_pct, 1), score_delta, st_lbl

def format_currency_desc(eur_man_euro):
    if eur_man_euro <= 0: return "₩0억 | £0만"
    total_eur = eur_man_euro * 10000
    return f"약 {(total_eur * rate_krw) / 100000000.0:,.1f}억원 | £{eur_man_euro * rate_gbp:,.1f}만"

def to_public_index(weight_val, min_w=0.65, max_w=1.18):
    norm = (weight_val - min_w) / (max_w - min_w) if max_w > min_w else 0.5
    return int(round(max(55, min(98, 60 + norm * 38))))

def find_val(row_dict, candidates, default=0):
    for c in candidates:
        for k in row_dict.keys():
            if c.lower() in k.lower().replace(" ", "").replace("_", ""):
                val = row_dict[k]
                if pd.notnull(val) and str(val).strip() not in ["", "nan", "None"]:
                    try: return float(val) if isinstance(default, float) else int(float(val))
                    except: return val
    return default

def recalculate_row_with_new_balance(row_dict):
    try:
        tm_v = float(find_val(row_dict, ["시장가치", "tm"], 0.0))
        if tm_v <= 0: return None
        fee_v = float(find_val(row_dict, ["실제이적료", "이적료", "fee"], 0.0))
        wage_v = float(find_val(row_dict, ["선수주급", "주급", "wage"], 0.0))
        age_v = int(find_val(row_dict, ["나이", "age"], 25))
        pos_v, from_l_v, tier_v = str(row_dict.get("포지션", "CM")), str(row_dict.get("원소속리그", "프리미어리그")), str(row_dict.get("영입구단규모", "Tier 2"))
        ttype_v, season_v, notes_v = str(row_dict.get("이적형태", "일반 완전 이적")), str(row_dict.get("이적시즌", "26/27 여름")), str(row_dict.get("스카우팅메모", ""))
        is_out_r = (str(row_dict.get("거래구분", "IN")).strip() == "OUT") or ("[방출|" in notes_v)
        rat_v = float(find_val(row_dict, ["이전_FotMob평점", "직전_평점", "이전평점", "FotMob평점", "평점"], 7.10))

        lw_r, aw_r = get_valuation_league_weight(from_l_v), get_positional_age_weight(age_v, pos_v)
        cw_r = next((v for k, v in CLUB_TIERS.items() if tier_v and tier_v in k), 1.08)
        ctw_r = next((v for k, v in CONTRACT_WEIGHTS.items() if k.split(" (")[0] in notes_v), 1.00)
        pw_r = next((v for k, v in POSITION_WEIGHTS.items() if pos_v and pos_v.split(" (")[0] in k), 1.00)
        sub_p = extract_subpos_from_notes(notes_v)
        vw_r = 1.02 if len(sub_p) >= 2 else (1.01 if len(sub_p) == 1 else 1.00)
        rw_r = next((v for k, v in REGISTRATION_WEIGHTS.items() if k.split(" (")[0] in notes_v), 1.00)
        uw_r = next((v for k, v in URGENCY_WEIGHTS.items() if k.split(" (")[0] in notes_v), 1.00)
        m_ucl, m_med = re.search(r"UCL:([0-9.]+)", notes_v), re.search(r"메디컬:([0-9.]+)", notes_v)
        sw_r = float(m_ucl.group(1)) if m_ucl else 1.01
        iw_r = (1.02 if float(m_med.group(1)) >= 1.01 else (0.96 if abs(float(m_med.group(1)) - 0.97) < 0.005 else (0.92 if float(m_med.group(1)) <= 0.94 else 1.00))) if m_med else 1.00
        opta_r = 1.06 if rat_v >= 7.38 else (1.03 if rat_v >= 7.10 else (1.00 if rat_v >= 6.75 else 0.97))
        sf_r = 1.10 if "겨울" in season_v else 1.00
        tt_w_r = 0.95 if "바이백" in ttype_v else (0.97 if "셀온" in ttype_v else 1.00)

        # 신규 13~15대 가중치 복원 (과거 저장 행은 태그가 없으므로 1.00 자동 호환)
        sel_tag = extract_tag_from_notes(notes_v, "SELLER")
        foot_tag = extract_tag_from_notes(notes_v, "FOOT")
        multi_tag = extract_tag_from_notes(notes_v, "MULTI")
        seller_w_r = next((v for k, v in SELLER_CONTEXT_WEIGHTS.items() if sel_tag and sel_tag in k), 1.00)
        foot_w_r = get_foot_weight(foot_tag, pos_v) if foot_tag else 1.00
        multi_w_r = next((v for k, v in MULTI_SEASON_WEIGHTS.items() if multi_tag and multi_tag in k), 1.00)

        full_fair_r = tm_v * lw_r * aw_r * cw_r * ctw_r * pw_r * vw_r * rw_r * opta_r * tt_w_r * sw_r * iw_r * uw_r * seller_w_r * foot_w_r * multi_w_r * sf_r
        if ("임대" in ttype_v) and ("의무" not in ttype_v):
            fair_r = round(full_fair_r * 0.16, 1)
            diff_r, ov_r, v_delta, st_r = compute_loan_evaluation(full_fair_r, fee_v, wage_v, "선택" in ttype_v, is_out_r)
            base_sc = 7.50
        elif "FA" in ttype_v:
            fair_r = round(full_fair_r, 1)
            exp_w = max(3.0, fair_r * 0.0025)
            if wage_v > 0:
                ov_r, diff_r = ((wage_v - exp_w) / exp_w) * 100.0, round((wage_v - exp_w) * 52.0, 1)
                v_delta = max(-3.0, min(1.5, -(ov_r / 30.0)))
                st_r = "⚖️ 적정 주급 FA 영입" if abs(ov_r) <= 10.0 else (f"⚠️ 주급 오버페이 FA (+{ov_r:.1f}%)" if ov_r > 0 else f"💎 주급 혜자 FA ({ov_r:.1f}%)")
            else: ov_r, diff_r, v_delta, st_r = 0.0, 0.0, 0.5, "💎 FA 자유계약 영입"
            base_sc = 8.00
        else:
            fair_r = round(full_fair_r, 1)
            act_f = fair_r if "비공개" in ttype_v else fee_v
            diff_r = round(act_f - fair_r, 1)
            ov_r = (diff_r / fair_r * 100.0) if fair_r > 0 else 0.0
            v_delta = 0.0 if "비공개" in ttype_v else max(-3.5, min(2.5, (1.0 if is_out_r else -1.0) * (ov_r / 20.0)))
            base_sc = 7.50
            st_r = "⚖️ 비공개 (적정가 추정)" if "비공개" in ttype_v else ("⚖️ 적정가 (Fair Deal)" if abs(diff_r) <= (fair_r * 0.05) else (f"⚠️ {'고가 매각 성공' if is_out_r else '고평가/오버페이'} (+{ov_r:.1f}%)" if diff_r > 0 else f"💎 {'헐값 매각 손해' if is_out_r else '저평가/혜자'} ({ov_r:.1f}%)"))

        sc_r = round(max(1.00, min(10.00, base_sc + v_delta + max(-0.8, min(1.0, (rat_v - 7.00) * 1.5)) + max(-0.8, min(0.8, (aw_r - 1.00) * 3.2)) + (sw_r - 1.00) * 4.0 + (iw_r - 1.00) * 3.5 + (rw_r - 1.00) * 2.5 + (uw_r - 1.00) * 1.5 + (multi_w_r - 1.00) * 3.5 + (foot_w_r - 1.00) * 2.0)), 2)
        return {"fair_val": fair_r, "diff": diff_r, "status": st_r, "deal_score": sc_r}
    except Exception: return None

@st.cache_data(ttl=60)
def fetch_sheet_history():
    try:
        df = pd.read_csv(SHEET_CSV_URL)
        if not df.empty and "선수명" in df.columns:
            for idx, r in df.iterrows():
                recalc = recalculate_row_with_new_balance(r.to_dict())
                if recalc:
                    if "산출적정가(만€)" in df.columns: df.at[idx, "산출적정가(만€)"] = recalc["fair_val"]
                    if "차액(만€)" in df.columns: df.at[idx, "차액(만€)"] = recalc["diff"]
                    if "평가판정" in df.columns: df.at[idx, "평가판정"] = recalc["status"]
                    if "이적평점" in df.columns: df.at[idx, "이적평점"] = recalc["deal_score"]
        return df
    except Exception: return pd.DataFrame()

history_df = fetch_sheet_history()

if not history_df.empty and "스카우팅메모" in history_df.columns:
    for _, r_hist in history_df.iterrows():
        nt_raw = str(r_hist.get("스카우팅메모", ""))
        f_team_h, t_team_h = str(r_hist.get("원소속팀명", "")).strip(), str(r_hist.get("이적팀명", "")).strip()
        f_logo_h, t_logo_h = extract_logos_from_notes(nt_raw)
        if f_team_h and f_logo_h and "fotmob.com" not in f_logo_h: st.session_state["custom_club_logos"][f_team_h] = f_logo_h
        if t_team_h and t_logo_h and "fotmob.com" not in t_logo_h: st.session_state["custom_club_logos"][t_team_h] = t_logo_h

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "💰 적정 이적료 평가", "📱 FotMob 시즌 성적 & 이적 예측", "🔍 과거 유사 이적 사례 비교 (Comps)",
    "🎯 시즌 종료 최종 성적 & 모델 검증", "⏱️ 시즌 중 라운드별 중간 점검 (메모장)",
    "👥 과거 선수 대조 & 후보 A vs B 비교", "🏆 구단/리그별 결산 & 전술판 데이터룸",
    "🧠 자체 적정가 (TM 독립)"
])
_part1a_end = True
# ==============================================================================
# [PART 1-B] TAB 1: 적정 이적료 평가 (15대 가중치 · 파는구단/주발/멀티시즌 · AI 자동 판별)
# ==============================================================================
with tab1:
    if st.session_state["last_saved_msg"]:
        st.success(st.session_state["last_saved_msg"])
        st.session_state["last_saved_msg"] = None

    default_form_template = {
        "name": "", "nat": "", "age": 28, "from_team": "", "to_team": "",
        "from_logo": "", "to_logo": "", "sub_pos_list": [],
        "tm": 4500, "fee": 5960, "wage": 0.0, "notes": "",
        "season": "26/27 여름 (Summer)",
        "pos": list(POSITION_WEIGHTS.keys())[4],
        "vers": list(VERSATILITY_WEIGHTS.keys())[0],
        "from_league": list(LEAGUE_WEIGHTS.keys())[0],
        "to_league": list(LEAGUE_WEIGHTS.keys())[0],
        "buying_tier": list(CLUB_TIERS.keys())[1],
        "contract": list(CONTRACT_WEIGHTS.keys())[2],
        "transfer_type": list(TRANSFER_TYPE_WEIGHTS.keys())[0],
        "trade_type": "🔵 영입 (IN)",
        "reg_status": list(REGISTRATION_WEIGHTS.keys())[1],
        "big_stage": list(BIG_STAGE_WEIGHTS.keys())[0],
        "injury": list(INJURY_WEIGHTS.keys())[1],
        "urgency": list(URGENCY_WEIGHTS.keys())[0],
        "seller_context": list(SELLER_CONTEXT_WEIGHTS.keys())[0],
        "foot": FOOT_OPTIONS[0],
        "multi_season": list(MULTI_SEASON_WEIGHTS.keys())[1]
    }

    if "current_form" not in st.session_state:
        st.session_state["current_form"] = default_form_template.copy()
    else:
        for k_def, v_def in default_form_template.items():
            if k_def not in st.session_state["current_form"]:
                st.session_state["current_form"][k_def] = v_def

    c_mode1, c_mode2, c_mode3 = st.columns([1, 1, 1])
    with c_mode1:
        edit_toggle = st.toggle("✏️ 기존 저장된 선수 불러와서 수정/주급·로고 변경 모드", value=False)
    with c_mode2:
        ai_paste_toggle = st.toggle("🤖 제미나이(AI) JSON 텍스트 붙여넣기", value=False)
    with c_mode3:
        ai_vision_toggle = st.toggle("📸 스샷 ➔ 선수명단 추출 & AI 자동 검색기", value=bool(st.session_state.get("extracted_roster")))

    if ai_vision_toggle:
        with st.container(border=True):
            st.markdown("##### 📸 팀별 영입/방출 스샷 업로드 ➔ 명단 생성(TM·나이 포함) & 원클릭 AI 검색")
            if not st.session_state.get("gemini_api_key_val"):
                st.warning("⚠️ 좌측 사이드바에서 Gemini API 키를 먼저 입력하거나 Streamlit Secrets에 등록해 주세요.")
            else:
                sc_c1, sc_c2 = st.columns([1.4, 1.6])
                with sc_c1:
                    sel_s_idx = AI_SEARCH_SEASON_OPTIONS.index(st.session_state["ai_target_season_sel"]) if st.session_state["ai_target_season_sel"] in AI_SEARCH_SEASON_OPTIONS else 0
                    chosen_s_opt = st.selectbox("📅 AI 스탯 검색 기준 시즌 (고정 유지)", AI_SEARCH_SEASON_OPTIONS, index=sel_s_idx, key="ai_season_dropdown")
                    st.session_state["ai_target_season_sel"] = chosen_s_opt
                with sc_c2:
                    if chosen_s_opt == "✏️ 직접 입력 (새 시즌 추가)":
                        custom_s_val = st.text_input("새 시즌 직접 입력 (예: 2029/30 시즌)", value=st.session_state["ai_target_season_custom"], key="ai_season_custom_in")
                        st.session_state["ai_target_season_custom"] = custom_s_val.strip() or "2029/30 시즌"
                        active_search_season = st.session_state["ai_target_season_custom"]
                    else:
                        active_search_season = chosen_s_opt
                        st.write("")
                        st.caption(f"🔒 현재 **{active_search_season}** 정규리그 기록 + 최근 3시즌 검증·주발·이적 배경을 자동 판별합니다.")

                up_c1, up_c2 = st.columns([2, 1])
                with up_c1:
                    roster_img = st.file_uploader("이적 명단 스크린샷 업로드 (PNG / JPG / WEBP)", type=["png", "jpg", "jpeg", "webp"], key="ai_roster_uploader")
                with up_c2:
                    st.write("")
                    st.write("")
                    if st.button("🔍 스샷에서 선수 명단 추출하기", type="primary", use_container_width=True, disabled=roster_img is None):
                        with st.spinner(f"AI({active_gemini_model or '자동 탐색'})가 스샷에서 영입/방출 명단과 TM 시장가치를 추출 중입니다..."):
                            roster_res, used_m, err_m = gemini_extract_roster_from_image(
                                st.session_state["gemini_api_key_val"], roster_img.getvalue(), roster_img.type, active_gemini_model
                            )
                            if err_m:
                                st.error(f"⚠️ 추출 실패: {err_m}")
                            elif roster_res:
                                st.session_state["extracted_roster"] = roster_res
                                st.success(f"✅ 총 {len(roster_res)}명의 선수를 추출했습니다! (사용 모델: {used_m})")
                            else:
                                st.warning("⚠️ 이미지에서 선수 명단을 찾지 못했습니다.")

                if st.session_state.get("extracted_roster"):
                    saved_names_set = set(history_df["선수명"].astype(str).str.strip().str.lower()) if (not history_df.empty and "선수명" in history_df.columns) else set()
                    roster_list = st.session_state["extracted_roster"]
                    with st.expander(f"📋 추출된 선수 명단 ({len(roster_list)}명) — 선수를 선택하고 AI 검색을 누르세요", expanded=True):
                        opt_labels = []
                        for idx_r, item in enumerate(roster_list):
                            done_mark = "✅ " if str(item.get("name", "")).strip().lower() in saved_names_set else "⬜ "
                            dir_badge = "🔵IN" if item.get("trade_type") == "IN" else "🔴OUT"
                            tm_disp = float(item.get("tm", 0) or 0) / 100.0
                            fee_disp = float(item.get("fee", 0) or 0) / 100.0
                            age_disp = f" · {item.get('age')}세" if item.get("age") else ""
                            opt_labels.append(f"{done_mark}[{dir_badge}] {item.get('name')}{age_disp} ({item.get('from_team')} ➔ {item.get('to_team')} · TM €{tm_disp:.1f}m / 이적료 €{fee_disp:.1f}m)")
                        sel_idx_r = st.selectbox("AI로 검색해 입력할 선수 선택", range(len(opt_labels)), format_func=lambda i: opt_labels[i], key="ai_roster_sel")
                        c_rb1, c_rb2 = st.columns([3, 1])
                        with c_rb1:
                            if st.button(f"⚡ 선택한 선수 [{active_search_season}] AI 검색 & 1·2번 탭 자동 채우기", type="primary", use_container_width=True, key="ai_search_fill_btn"):
                                target_p = roster_list[sel_idx_r]
                                with st.spinner(f"'{target_p.get('name')}'의 {active_search_season} 기록 · 주발 · 3시즌 검증 · 이적 배경을 검색 중입니다..."):
                                    p_data, used_m2, err_m2 = gemini_search_player_stats(
                                        st.session_state["gemini_api_key_val"], target_p, active_gemini_model, target_season=active_search_season
                                    )
                                    if err_m2:
                                        st.error(f"⚠️ 검색 실패: {err_m2}")
                                    elif p_data:
                                        cf_now = st.session_state["current_form"]
                                        cf_now["name"] = str(p_data.get("name", target_p.get("name", ""))).strip()
                                        cf_now["nat"] = str(p_data.get("nat", "")).strip()

                                        age_shot = int(float(target_p.get("age", 0) or 0))
                                        tm_shot = int(float(target_p.get("tm", 0) or 0))
                                        raw_age = age_shot if age_shot > 0 else int(float(p_data.get("age", 25) or 25))
                                        cf_now["age"] = max(15, min(45, raw_age))
                                        cf_now["tm"] = max(0, tm_shot if tm_shot > 0 else int(float(p_data.get("tm", 3000) or 3000)))
                                        cf_now["fee"] = max(0, int(float(target_p.get("fee", p_data.get("fee", 0)) or 0)))

                                        cf_now["from_team"] = str(p_data.get("from_team", target_p.get("from_team", ""))).replace(" ", "")
                                        cf_now["to_team"] = str(p_data.get("to_team", target_p.get("to_team", ""))).replace(" ", "")
                                        cf_now["from_logo"] = ""
                                        cf_now["to_logo"] = ""
                                        cf_now["wage"] = 0.0
                                        cf_now["notes"] = ""
                                        cf_now["trade_type"] = "🔴 방출 / 판매 (OUT)" if target_p.get("trade_type") == "OUT" else "🔵 영입 (IN)"

                                        pos_code = str(p_data.get("pos", "CM/CDM"))
                                        cf_now["pos"] = next((k for k in POSITION_WEIGHTS if pos_code in k), list(POSITION_WEIGHTS.keys())[2])

                                        sub_codes = p_data.get("sub_pos", [])
                                        if not isinstance(sub_codes, list): sub_codes = []
                                        matched_subs = [sp for sp in SUB_POS_OPTIONS if any(str(sc).strip() and str(sc).strip() in sp for sc in sub_codes)]
                                        cf_now["sub_pos_list"] = matched_subs
                                        cf_now["vers"] = list(VERSATILITY_WEIGHTS.keys())[2] if len(matched_subs) >= 2 else (list(VERSATILITY_WEIGHTS.keys())[1] if len(matched_subs) == 1 else list(VERSATILITY_WEIGHTS.keys())[0])

                                        fl_str = str(p_data.get("from_league", "")).strip()
                                        tl_str = str(p_data.get("to_league", "")).strip()
                                        cf_now["from_league"] = next((k for k in LEAGUE_WEIGHTS if fl_str and fl_str in k), list(LEAGUE_WEIGHTS.keys())[0])
                                        cf_now["to_league"] = next((k for k in LEAGUE_WEIGHTS if tl_str and tl_str in k), list(LEAGUE_WEIGHTS.keys())[0])

                                        bt_str = str(p_data.get("buying_tier", "Tier 2")).strip()
                                        cf_now["buying_tier"] = next((k for k in CLUB_TIERS if bt_str and bt_str in k), list(CLUB_TIERS.keys())[1])

                                        ct_str = str(p_data.get("contract", "2년 남음")).strip()
                                        cf_now["contract"] = next((k for k in CONTRACT_WEIGHTS if ct_str and ct_str in k), list(CONTRACT_WEIGHTS.keys())[2])

                                        tt_str = str(target_p.get("transfer_type", "일반 완전 이적")).strip()
                                        cf_now["transfer_type"] = next((k for k in TRANSFER_TYPE_WEIGHTS if tt_str and tt_str in k), list(TRANSFER_TYPE_WEIGHTS.keys())[0])

                                        rg_str = str(p_data.get("reg_status", "일반")).strip()
                                        cf_now["reg_status"] = next((k for k in REGISTRATION_WEIGHTS if rg_str and rg_str in k), list(REGISTRATION_WEIGHTS.keys())[0])

                                        # 신규 13~15대 가중치 AI 자동 매칭
                                        sc_str = str(p_data.get("seller_context", "일반 협상")).strip()
                                        cf_now["seller_context"] = next((k for k in SELLER_CONTEXT_WEIGHTS if sc_str and sc_str in k), list(SELLER_CONTEXT_WEIGHTS.keys())[0])

                                        ft_str = str(p_data.get("foot", "오른발")).strip()
                                        cf_now["foot"] = next((k for k in FOOT_OPTIONS if ft_str and ft_str in k), FOOT_OPTIONS[0])

                                        ms_str = str(p_data.get("multi_season", "2시즌")).strip()
                                        cf_now["multi_season"] = next((k for k in MULTI_SEASON_WEIGHTS if ms_str and ms_str in k), list(MULTI_SEASON_WEIGHTS.keys())[1])

                                        int_bounds = {
                                            "matches": ("f_matches", 1, 70),
                                            "starts": ("f_starts", 0, 70),
                                            "mins": ("f_mins", 90, 5500),
                                            "goals": ("f_goals", 0, 80),
                                            "assists": ("f_assists", 0, 60),
                                            "shots": ("f_shots", 0, 350),
                                            "sot": ("f_sot", 0, 200),
                                            "chances": ("f_chances", 0, 250),
                                            "big_chances": ("f_big_chances", 0, 80),
                                            "pk": ("f_pk", 0, 30),
                                            "dribbles": ("f_dribbles", 0, 250),
                                            "touches_box": ("f_touches_box", 0, 600),
                                            "tackles": ("f_tackles", 0, 1500),
                                            "gk_saves": ("f_gk_saves", 0, 300),
                                            "gk_conceded": ("f_gk_conceded", 0, 150),
                                            "gk_cs": ("f_gk_cs", 0, 45),
                                            "gk_errors": ("f_gk_errors", 0, 20),
                                            "gk_claims": ("f_gk_claims", 0, 120)
                                        }
                                        flt_bounds = {
                                            "rating": ("f_rating", 5.0, 10.0, 6.80),
                                            "xg": ("f_xg", 0.0, 80.0, 0.0),
                                            "xa": ("f_xa", 0.0, 60.0, 0.0),
                                            "pass_pct": ("f_pass_pct", 30.0, 100.0, 80.0),
                                            "duels_pct": ("f_duels_pct", 20.0, 100.0, 50.0),
                                            "aerial_pct": ("f_aerial_pct", 20.0, 100.0, 50.0),
                                            "gk_prevented": ("f_gk_prevented", -30.0, 40.0, 0.0)
                                        }
                                        for k_src, (k_dst, lo, hi) in int_bounds.items():
                                            if k_src in p_data and p_data[k_src] is not None:
                                                try:
                                                    v_int = int(float(p_data[k_src]))
                                                    st.session_state[k_dst] = max(lo, min(hi, v_int))
                                                except Exception:
                                                    st.session_state[k_dst] = lo
                                        for k_src, (k_dst, lo, hi, fallback_v) in flt_bounds.items():
                                            if k_src in p_data and p_data[k_src] is not None:
                                                try:
                                                    v_flt = float(p_data[k_src])
                                                    if k_src == "rating" and v_flt <= 0:
                                                        v_flt = fallback_v
                                                    st.session_state[k_dst] = round(max(lo, min(hi, v_flt)), 2)
                                                except Exception:
                                                    st.session_state[k_dst] = fallback_v

                                        st.session_state["last_ai_evidence"] = {
                                            "name": cf_now["name"],
                                            "season": active_search_season,
                                            "model": used_m2,
                                            "tm_fixed": tm_shot > 0,
                                            "tm_val": cf_now["tm"],
                                            "fee_val": cf_now["fee"],
                                            "evidence": str(p_data.get("evidence", "")).strip(),
                                            "sources": st.session_state.get("last_grounding_sources", [])
                                        }

                                        st.session_state["last_saved_msg"] = f"🤖 '{cf_now['name']}' [{active_search_season}] AI 검색 완료 ({used_m2})! 아래 근거 리포트와 15대 가중치·2번 탭 스탯을 검수해 주세요."
                                        st.session_state["form_key_id"] += 1
                                        st.rerun()
                                    else:
                                        st.warning("⚠️ AI 검색 결과를 파싱하지 못했습니다. 다시 시도해 주세요.")
                        with c_rb2:
                            if st.button("🗑️ 명단 초기화", use_container_width=True, key="ai_roster_clear_btn"):
                                st.session_state["extracted_roster"] = []
                                st.session_state["last_ai_evidence"] = None
                                st.rerun()

    if st.session_state.get("last_ai_evidence"):
        ev = st.session_state["last_ai_evidence"]
        s_tag = ev.get("season", "")
        with st.expander(f"📑 AI 검색 근거 & 검수 리포트 — {ev['name']} [{s_tag}] ({ev['model']})", expanded=True):
            tm_tag = "📸 스샷 Market value 최우선 고정" if ev.get("tm_fixed") else "🌐 AI 검색 추정"
            st.caption(f"💰 적용된 TM 시장가치: **€{ev['tm_val']/100:.1f}m** ({tm_tag}) | 실제 이적료: **€{ev['fee_val']/100:.1f}m**")
            if ev.get("evidence"):
                st.markdown(ev["evidence"].replace("\n", "  \n"))
            else:
                st.info("AI가 별도 요약 문구를 반환하지 않았습니다. 1·2번 탭 입력 수치를 직접 검수해 주세요.")
            if ev.get("sources"):
                src_links = " · ".join([f"[{s['title']}]({s['uri']})" for s in ev["sources"]])
                st.markdown(f"🔗 **참고한 실시간 웹 출처**: {src_links}")
            if st.button("✖️ 근거 리포트 닫기", key="close_ai_ev_btn"):
                st.session_state["last_ai_evidence"] = None
                st.rerun()

    if ai_paste_toggle:
        with st.expander("🤖 제미나이 데이터 한 번에 붙여넣기 (1·2번 탭 20여 개 항목 자동 입력)", expanded=True):
            st.caption("제미나이에게 아래 프롬프트를 복사해 질문한 뒤, 답변을 그대로 아래 칸에 붙여넣고 버튼을 누르세요!")
            st.code('Ezri Konsa 선수의 이적 및 직전 시즌 FotMob 스탯을 아래 JSON 형식으로만 출력해줘:\n{"name":"Ezri Konsa","nat":"잉글랜드","age":27,"from_team":"아스톤빌라","to_team":"아스널","tm":4500,"fee":5500,"wage":0,"matches":35,"starts":35,"mins":3100,"rating":7.25,"goals":1,"xg":1.5,"assists":0,"xa":0.8,"shots":15,"sot":5,"chances":0,"dribbles":12,"touches_box":25,"tackles":196}', language="json")
            ai_raw_txt = st.text_area("제미나이 답변 붙여넣기 (JSON 형식)", height=100, key="ai_paste_area")
            if st.button("⚡ 1번 & 2번 탭에 1초 자동 채우기", type="primary", use_container_width=True):
                if ai_raw_txt.strip():
                    try:
                        json_match = re.search(r'\{.*\}', ai_raw_txt, re.DOTALL)
                        parsed = json.loads(json_match.group(0)) if json_match else {}
                        cf_now = st.session_state["current_form"]
                        for k_p in ["name", "nat", "from_team", "to_team", "from_logo", "to_logo"]:
                            if k_p in parsed: cf_now[k_p] = str(parsed[k_p])
                        for k_i in ["age", "tm", "fee"]:
                            if k_i in parsed: cf_now[k_i] = int(float(parsed[k_i]))
                        cf_now["wage"] = float(parsed.get("wage", 0.0))

                        stat_map = {
                            "matches": "f_matches", "starts": "f_starts", "mins": "f_mins", "rating": "f_rating",
                            "goals": "f_goals", "xg": "f_xg", "assists": "f_assists", "xa": "f_xa",
                            "shots": "f_shots", "sot": "f_sot", "chances": "f_chances",
                            "dribbles": "f_dribbles", "touches_box": "f_touches_box", "tackles": "f_tackles"
                        }
                        for s_k, st_k in stat_map.items():
                            if s_k in parsed:
                                val_p = float(parsed[s_k]) if s_k in ["rating", "xg", "xa"] else int(float(parsed[s_k]))
                                if s_k == "matches": val_p = max(1, min(70, val_p))
                                elif s_k == "mins": val_p = max(90, min(5500, val_p))
                                elif s_k == "rating": val_p = max(5.0, min(10.0, val_p if val_p > 0 else 6.80))
                                st.session_state[st_k] = val_p
                        st.session_state["form_key_id"] += 1
                        st.success("✅ 제미나이 데이터가 1·2번 탭에 완벽하게 자동 입력되었습니다!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"⚠️ 텍스트 형식 확인 필요: JSON 중괄호 형식으로 붙여넣어 주세요. ({e})")

    if edit_toggle:
        st.markdown("##### 🔍 불러올 선수 선택")
        if history_df.empty or "선수명" not in history_df.columns:
            st.warning("⚠️ 시트에 저장된 기존 데이터가 없습니다.")
        else:
            c_ld1, c_ld2, c_ld3 = st.columns([1, 2, 1])
            with c_ld1:
                e_seasons = list(history_df["이적시즌"].dropna().unique())
                sel_e_season = st.selectbox("시즌 선택", e_seasons, key="edit_season_box")

            e_season_df = history_df[history_df["이적시즌"] == sel_e_season]
            e_players = list(e_season_df["선수명"].dropna().unique())

            with c_ld2:
                sel_e_player = st.selectbox("선수 선택", e_players, key="edit_player_box") if e_players else None

            with c_ld3:
                st.write("")
                st.write("")
                if st.button("📥 데이터 불러오기", type="primary", use_container_width=True):
                    if sel_e_player:
                        row_raw = e_season_df[e_season_df["선수명"] == sel_e_player].iloc[-1]
                        rd = row_raw.to_dict()

                        pos_saved = str(rd.get("포지션", ""))
                        pos_match = next((p_k for p_k in POSITION_WEIGHTS.keys() if pos_saved and pos_saved in p_k), list(POSITION_WEIGHTS.keys())[4])
                        fl_saved = str(rd.get("원소속리그", ""))
                        from_l_match = next((l_k for l_k in LEAGUE_WEIGHTS.keys() if fl_saved and fl_saved in l_k), list(LEAGUE_WEIGHTS.keys())[0])
                        tl_saved = str(rd.get("이적팀리그", ""))
                        to_l_match = next((l_k for l_k in LEAGUE_WEIGHTS.keys() if tl_saved and tl_saved in l_k), list(LEAGUE_WEIGHTS.keys())[0])

                        notes_val = str(rd.get("스카우팅메모", ""))
                        saved_from_logo, saved_to_logo = extract_logos_from_notes(notes_val)
                        saved_sub_pos = extract_subpos_from_notes(notes_val)
                        cleaned_notes_val = clean_notes_display(notes_val)

                        tier_saved = str(rd.get("영입구단규모", ""))
                        tier_match = next((t_k for t_k in CLUB_TIERS.keys() if tier_saved and tier_saved in t_k), list(CLUB_TIERS.keys())[1])
                        contract_match = next((c_k for c_k in CONTRACT_WEIGHTS.keys() if c_k.split(" (")[0] in notes_val), list(CONTRACT_WEIGHTS.keys())[2])
                        tt_saved = str(rd.get("이적형태", ""))
                        ttype_match = next((tt_k for tt_k in TRANSFER_TYPE_WEIGHTS.keys() if tt_saved and tt_saved in tt_k), list(TRANSFER_TYPE_WEIGHTS.keys())[0])
                        reg_match = next((r_k for r_k in REGISTRATION_WEIGHTS.keys() if r_k.split(" (")[0] in notes_val), list(REGISTRATION_WEIGHTS.keys())[1])
                        urg_match = next((u_k for u_k in URGENCY_WEIGHTS.keys() if u_k.split(" (")[0] in notes_val), list(URGENCY_WEIGHTS.keys())[0])
                        vers_match = list(VERSATILITY_WEIGHTS.keys())[2] if len(saved_sub_pos) >= 2 else (list(VERSATILITY_WEIGHTS.keys())[1] if len(saved_sub_pos) == 1 else list(VERSATILITY_WEIGHTS.keys())[0])

                        saved_seller_tag = extract_tag_from_notes(notes_val, "SELLER")
                        saved_foot_tag = extract_tag_from_notes(notes_val, "FOOT")
                        saved_multi_tag = extract_tag_from_notes(notes_val, "MULTI")
                        seller_match = next((k for k in SELLER_CONTEXT_WEIGHTS.keys() if saved_seller_tag and saved_seller_tag in k), list(SELLER_CONTEXT_WEIGHTS.keys())[0])
                        foot_match = next((k for k in FOOT_OPTIONS if saved_foot_tag and saved_foot_tag in k), FOOT_OPTIONS[0])
                        multi_match = next((k for k in MULTI_SEASON_WEIGHTS.keys() if saved_multi_tag and saved_multi_tag in k), list(MULTI_SEASON_WEIGHTS.keys())[1])

                        st.session_state["current_form"] = {
                            "name": str(rd.get("선수명", "")),
                            "nat": str(rd.get("국적", "")),
                            "age": max(15, min(45, int(find_val(rd, ["나이"], 28)))),
                            "from_team": str(rd.get("원소속팀명", "")),
                            "to_team": str(rd.get("이적팀명", "")),
                            "from_logo": saved_from_logo,
                            "to_logo": saved_to_logo,
                            "sub_pos_list": [sp for sp in SUB_POS_OPTIONS if sp in saved_sub_pos],
                            "tm": int(find_val(rd, ["시장가치", "tm"], 4500)),
                            "fee": int(find_val(rd, ["실제이적료", "이적료", "fee"], 0)),
                            "wage": float(find_val(rd, ["선수주급", "주급", "wage"], 0.0)),
                            "notes": cleaned_notes_val,
                            "season": sel_e_season,
                            "pos": pos_match,
                            "vers": vers_match,
                            "from_league": from_l_match,
                            "to_league": to_l_match,
                            "buying_tier": tier_match,
                            "contract": contract_match,
                            "transfer_type": ttype_match,
                            "trade_type": "🔴 방출 / 판매 (OUT)" if str(rd.get("거래구분", "")).strip() == "OUT" else "🔵 영입 (IN)",
                            "reg_status": reg_match,
                            "big_stage": list(BIG_STAGE_WEIGHTS.keys())[0],
                            "injury": list(INJURY_WEIGHTS.keys())[1],
                            "urgency": urg_match,
                            "seller_context": seller_match,
                            "foot": foot_match,
                            "multi_season": multi_match
                        }

                        st.session_state["f_matches"] = max(1, min(70, int(find_val(rd, ["이전_출전경기", "직전_경기수", "출전경기", "matches"], 28))))
                        st.session_state["f_starts"] = max(0, min(70, int(find_val(rd, ["선발출전", "직전_선발", "선발", "starts"], 25))))
                        st.session_state["f_mins"] = max(90, min(5500, int(find_val(rd, ["이전_출전시간", "직전_출전시간", "출전시간", "mins"], 2206))))
                        st.session_state["f_rating"] = max(5.0, min(10.0, float(find_val(rd, ["이전_FotMob평점", "직전_평점", "이전평점", "FotMob평점", "평점", "rating"], 7.32))))
                        st.session_state["f_goals"] = int(find_val(rd, ["이전_골", "직전_골", "골", "goals"], 16))
                        st.session_state["f_xg"] = float(find_val(rd, ["이전_xg", "직전_xg", "xg"], 17.44))
                        st.session_state["f_shots"] = int(find_val(rd, ["이전_총슈팅", "직전_슈팅", "슈팅", "shots"], 88))
                        st.session_state["f_sot"] = int(find_val(rd, ["이전_유효슈팅", "직전_유효슈팅", "유효슈팅", "sot"], 43))
                        st.session_state["f_assists"] = int(find_val(rd, ["이전_도움", "직전_도움", "도움", "assists"], 4))
                        st.session_state["f_xa"] = float(find_val(rd, ["이전_xa", "직전_xa", "xa"], 3.33))
                        st.session_state["f_chances"] = int(find_val(rd, ["이전_찬스메이킹", "직전_기회창출", "기회창출", "chances"], 25))
                        st.session_state["f_dribbles"] = int(find_val(rd, ["이전_성공드리블", "직전_드리블", "드리블", "dribbles"], 14))
                        st.session_state["f_touches_box"] = int(find_val(rd, ["이전_박스터치", "직전_박스터치", "박스터치", "touches"], 153))
                        st.session_state["f_tackles"] = int(find_val(rd, ["이전_태클성공", "직전_태클", "태클", "tackles"], 24))
                        st.session_state["f_big_chances"] = int(find_val(rd, ["빅찬스메이킹", "big_chances"], 2))
                        st.session_state["f_pk"] = int(find_val(rd, ["pk득점", "pk", "penalties"], 0))
                        st.session_state["f_pass_pct"] = float(find_val(rd, ["패스성공률", "pass_pct"], 88.2))
                        st.session_state["f_duels_pct"] = float(find_val(rd, ["지상경합승률", "duels_pct"], 62.4))
                        st.session_state["f_aerial_pct"] = float(find_val(rd, ["공중볼승률", "aerial_pct"], 65.8))
                        st.session_state["f_gk_saves"] = int(find_val(rd, ["gk선방", "선방", "saves"], 0))
                        st.session_state["f_gk_conceded"] = int(find_val(rd, ["gk실점", "실점", "conceded"], 0))
                        st.session_state["f_gk_prevented"] = float(find_val(rd, ["gk득점차단", "득점차단", "prevented"], 0.0))
                        st.session_state["f_gk_cs"] = int(find_val(rd, ["gk클린시트", "클린시트", "cs"], 0))
                        st.session_state["f_gk_errors"] = int(find_val(rd, ["gk실수", "실수", "errors"], 0))
                        st.session_state["f_gk_claims"] = int(find_val(rd, ["gk공중볼", "공중볼", "claims"], 0))

                        st.session_state["form_key_id"] += 1
                        st.rerun()

    k_id = st.session_state["form_key_id"]
    cf = st.session_state["current_form"]

    st.markdown("---")
    trade_type_choice = st.radio("거래 유형 구분", ["🔵 영입 (IN)", "🔴 방출 / 판매 (OUT)"], index=0 if cf.get("trade_type", "🔵 영입 (IN)") == "🔵 영입 (IN)" else 1, horizontal=True, key=f"trade_type_{k_id}")
    is_out_trade = "방출" in trade_type_choice

    col1, col2 = st.columns([0.85, 1.25])

    with col1:
        st.subheader(f"📝 {'[수정 모드] ' if edit_toggle else ''}{'방출(OUT)' if is_out_trade else '영입(IN)'} 선수 & 계약 정보")
        c_s1, c_s2 = st.columns(2)
        with c_s1: 
            season_val = st.selectbox("이적 시즌 / 시장", ["26/27 여름 (Summer)", "26/27 겨울 (Winter)", "기타"], index=["26/27 여름 (Summer)", "26/27 겨울 (Winter)", "기타"].index(cf.get("season", "26/27 여름 (Summer)")) if cf.get("season", "") in ["26/27 여름 (Summer)", "26/27 겨울 (Winter)", "기타"] else 0, key=f"season_{k_id}")
        with c_s2: 
            transfer_type = st.selectbox("이적 형태 & 계약 조항", list(TRANSFER_TYPE_WEIGHTS.keys()), index=list(TRANSFER_TYPE_WEIGHTS.keys()).index(cf.get("transfer_type", list(TRANSFER_TYPE_WEIGHTS.keys())[0])) if cf.get("transfer_type", "") in TRANSFER_TYPE_WEIGHTS else 0, key=f"ttype_{k_id}")

        c_n1, c_n2, c_n3 = st.columns([2, 1, 1])
        with c_n1: player_name = st.text_input("선수 이름", value=cf.get("name", ""), placeholder="예: Ezri Konsa", key=f"name_{k_id}")
        with c_n2: player_nat = st.text_input("국적", value=cf.get("nat", ""), placeholder="예: 잉글랜드", key=f"nat_{k_id}")
        with c_n3: player_age = st.number_input("나이(만)", min_value=15, max_value=45, value=max(15, min(45, int(cf.get("age", 28)))), key=f"age_{k_id}")

        if not edit_toggle and player_name.strip() and not history_df.empty and "선수명" in history_df.columns:
            dup_matches = history_df[
                (history_df["선수명"].astype(str).str.strip().str.lower() == player_name.strip().lower()) & 
                (history_df["이적시즌"].astype(str).str.strip() == season_val.strip())
            ]
            if not dup_matches.empty:
                last_dup = dup_matches.iloc[-1]
                st.warning(f"⚠️ **중복 등록 알림**: **'{player_name.strip()}'** 선수는 이미 `{season_val}` 시즌에 등록된 내역이 있습니다! (`[{last_dup.get('원소속팀명', '미상')} ➔ {last_dup.get('이적팀명', '미상')}]`)")

        c_t1, c_t2, c_t3 = st.columns(3)
        with c_t1: in_from_team = st.text_input("원소속팀명 (보내는 팀)", value=cf.get("from_team", ""), placeholder="예: 뉴캐슬", key=f"from_team_{k_id}")
        with c_t2: in_to_team = st.text_input("이적팀명 (영입 구단)", value=cf.get("to_team", ""), placeholder="예: 아스널", key=f"to_team_{k_id}")
        with c_t3: in_to_league_choice = st.selectbox("이적팀 리그", list(LEAGUE_WEIGHTS.keys()), index=list(LEAGUE_WEIGHTS.keys()).index(cf.get("to_league", list(LEAGUE_WEIGHTS.keys())[0])) if cf.get("to_league", "") in LEAGUE_WEIGHTS else 0, key=f"to_league_choice_{k_id}")

        auto_from_logo = get_raw_club_logo(in_from_team, cf.get("from_logo", ""))
        auto_to_logo = get_raw_club_logo(in_to_team, cf.get("to_logo", ""))

        with st.expander("🛡️ 구단 로고 자동 매칭 확인 & 수동 변경 (드라이브 폴더 자동 스캔 연동)", expanded=False):
            st.caption("구글 드라이브 로고 폴더에 '구단명.webp' 또는 '구단명.png' 파일을 올려두면 링크 입력 없이 자동 매칭됩니다.")
            lg_c1, lg_c2 = st.columns(2)
            with lg_c1:
                in_from_logo_manual = st.text_input("원소속팀 로고 링크", value=auto_from_logo, placeholder="폴더/사전 자동 매칭됨", key=f"from_logo_{k_id}")
            with lg_c2:
                in_to_logo_manual = st.text_input("이적팀 로고 링크", value=auto_to_logo, placeholder="폴더/사전 자동 매칭됨", key=f"to_logo_{k_id}")

        raw_from_logo = get_raw_club_logo(in_from_team, in_from_logo_manual)
        raw_to_logo = get_raw_club_logo(in_to_team, in_to_logo_manual)
        final_from_logo = url_to_base64_img(raw_from_logo)
        final_to_logo = url_to_base64_img(raw_to_logo)

        is_tracked_target = any(k in in_to_league_choice for k in TRACKED_LEAGUE_NAMES)
        st.caption("✅ **10대 핵심 리그 이적**: 시즌 종료 후 4번 탭 사후 검증 대상에 **자동 등록**됩니다." if is_tracked_target else "ℹ️ **기타 리그 이적**: 메인 결산 장부에만 기록됩니다.")

        pos_col1, pos_col2 = st.columns(2)
        with pos_col1: main_position = st.selectbox("주 포지션 (🟢 천연 포지션)", list(POSITION_WEIGHTS.keys()), index=list(POSITION_WEIGHTS.keys()).index(cf.get("pos", list(POSITION_WEIGHTS.keys())[4])) if cf.get("pos", "") in POSITION_WEIGHTS else 4, key=f"pos_{k_id}")
        with pos_col2: 
            vers_init = cf.get("vers", list(VERSATILITY_WEIGHTS.keys())[0])
            versatility = st.selectbox("멀티 포지션 소화 능력", list(VERSATILITY_WEIGHTS.keys()), index=list(VERSATILITY_WEIGHTS.keys()).index(vers_init) if vers_init in VERSATILITY_WEIGHTS else 0, key=f"vers_{k_id}")

        if "단일" not in versatility:
            manual_sub_positions = st.multiselect(
                "🟡 서브 포지션 선택 (클릭 시 미니 축구장에 노란불 점등 · 비워두면 스탯 기반 자동 추론)",
                options=SUB_POS_OPTIONS,
                default=cf.get("sub_pos_list", []),
                key=f"subpos_{k_id}"
            )
        else:
            manual_sub_positions = []

        c_r1, c_r2 = st.columns(2)
        with c_r1: 
            reg_val = cf.get("reg_status", list(REGISTRATION_WEIGHTS.keys())[1])
            reg_status = st.selectbox("스쿼드 등록 / HG 쿼터", list(REGISTRATION_WEIGHTS.keys()), index=list(REGISTRATION_WEIGHTS.keys()).index(reg_val) if reg_val in REGISTRATION_WEIGHTS else 1, key=f"reg_{k_id}")
        with c_r2: 
            stage_val = cf.get("big_stage", list(BIG_STAGE_WEIGHTS.keys())[0])
            big_stage = st.selectbox("UCL / 빅매치 검증도", list(BIG_STAGE_WEIGHTS.keys()), index=list(BIG_STAGE_WEIGHTS.keys()).index(stage_val) if stage_val in BIG_STAGE_WEIGHTS else 0, key=f"stage_{k_id}")

        c_i1, c_i2 = st.columns(2)
        with c_i1: 
            inj_val = cf.get("injury", list(INJURY_WEIGHTS.keys())[1])
            injury_status = st.selectbox("부상 내구성 & 메디컬 리스크 (직전 1년 기준)", list(INJURY_WEIGHTS.keys()), index=list(INJURY_WEIGHTS.keys()).index(inj_val) if inj_val in INJURY_WEIGHTS else 1, key=f"inj_{k_id}")
        with c_i2: 
            urg_val = cf.get("urgency", list(URGENCY_WEIGHTS.keys())[0])
            urgency_status = st.selectbox("영입 구단 절박성 & 취약 포지션", list(URGENCY_WEIGHTS.keys()), index=list(URGENCY_WEIGHTS.keys()).index(urg_val) if urg_val in URGENCY_WEIGHTS else 0, key=f"urg_{k_id}")

        # [신규 13~15대 가중치 입력] 파는 구단 사정 · 멀티 시즌 검증도 · 주발 희소성
        c_n13, c_n14 = st.columns(2)
        with c_n13:
            sel_ctx_val = cf.get("seller_context", list(SELLER_CONTEXT_WEIGHTS.keys())[0])
            seller_context = st.selectbox("파는 구단 사정 & 라이벌 택스", list(SELLER_CONTEXT_WEIGHTS.keys()), index=list(SELLER_CONTEXT_WEIGHTS.keys()).index(sel_ctx_val) if sel_ctx_val in SELLER_CONTEXT_WEIGHTS else 0, key=f"seller_ctx_{k_id}")
        with c_n14:
            multi_val = cf.get("multi_season", list(MULTI_SEASON_WEIGHTS.keys())[1])
            multi_season = st.selectbox("멀티 시즌 검증도 (원시즌 원더 체크)", list(MULTI_SEASON_WEIGHTS.keys()), index=list(MULTI_SEASON_WEIGHTS.keys()).index(multi_val) if multi_val in MULTI_SEASON_WEIGHTS else 1, key=f"multi_season_{k_id}")

        foot_val = cf.get("foot", FOOT_OPTIONS[0])
        player_foot = st.selectbox("주발 희소성 (왼발 CB·FB·WG/CAM · 양발 프리미엄)", FOOT_OPTIONS, index=FOOT_OPTIONS.index(foot_val) if foot_val in FOOT_OPTIONS else 0, key=f"foot_{k_id}")

        selling_league = st.selectbox("보내는 리그 (원소속 리그)", list(LEAGUE_WEIGHTS.keys()), index=list(LEAGUE_WEIGHTS.keys()).index(cf.get("from_league", list(LEAGUE_WEIGHTS.keys())[0])) if cf.get("from_league", "") in LEAGUE_WEIGHTS else 0, key=f"league_{k_id}")
        buying_club_tier = st.selectbox("영입하는 구단 규모", list(CLUB_TIERS.keys()), index=list(CLUB_TIERS.keys()).index(cf.get("buying_tier", list(CLUB_TIERS.keys())[1])) if cf.get("buying_tier", "") in CLUB_TIERS else 1, key=f"tier_{k_id}")
        remaining_contract = st.selectbox("이적 당시 잔여 계약 기간", list(CONTRACT_WEIGHTS.keys()), index=list(CONTRACT_WEIGHTS.keys()).index(cf.get("contract", list(CONTRACT_WEIGHTS.keys())[2])) if cf.get("contract", "") in CONTRACT_WEIGHTS else 2, key=f"contract_{k_id}")

        st.markdown("---")

        f_p90 = (st.session_state["f_mins"] / 90.0) if st.session_state["f_mins"] > 0 else 1.0
        cur_p90_exp = (st.session_state["f_xg"] + st.session_state["f_xa"]) / f_p90
        raw_tkl_t1 = st.session_state.get("f_tackles", 0)
        eff_tkl_t1 = normalize_tackle_input(raw_tkl_t1)
        cur_p90_tackles = eff_tkl_t1 / f_p90
        cur_duels_avg = (st.session_state.get("f_duels_pct", 60.0) + st.session_state.get("f_aerial_pct", 60.0)) / 2.0
        cur_rating = st.session_state["f_rating"]

        is_def_or_mid = any(k in main_position for k in ["CB", "RB/LB", "CM/CDM"])
        is_gk_pos = "GK" in main_position

        if is_gk_pos:
            gk_prev = st.session_state.get("f_gk_prevented", 0.0)
            if cur_rating >= 7.35 or gk_prev >= 3.5: opta_w, opta_desc = 1.06, "🌟 최상위권 엘리트 선방쇼"
            elif cur_rating >= 7.05 or gk_prev >= 1.5: opta_w, opta_desc = 1.03, "🔥 주전급 안정적 선방"
            elif cur_rating >= 6.75 or gk_prev >= -1.0: opta_w, opta_desc = 1.00, "⚖️ 리그 평균 수준"
            else: opta_w, opta_desc = 0.97, "⚠️ 선방력 저조 / 불안"
        elif is_def_or_mid:
            if cur_rating >= 7.35 or cur_p90_exp >= 0.45 or (cur_duels_avg >= 64.0 and cur_p90_tackles >= 1.6): opta_w, opta_desc = 1.06, "🌟 최상위권 엘리트 수비/중원 지배력"
            elif cur_rating >= 7.08 or cur_p90_exp >= 0.25 or (cur_duels_avg >= 58.0 and cur_p90_tackles >= 1.1): opta_w, opta_desc = 1.03, "🔥 주전급 준수한 경합·수비 활약"
            elif cur_rating >= 6.75 or cur_duels_avg >= 50.0: opta_w, opta_desc = 1.00, "⚖️ 리그 평균 수준"
            else: opta_w, opta_desc = 0.97, "⚠️ 기대 이하 / 부진"
        else:
            if cur_rating >= 7.45 or cur_p90_exp >= 0.75: opta_w, opta_desc = 1.06, "🌟 최상위권 엘리트 공격 생산력"
            elif cur_rating >= 7.15 or cur_p90_exp >= 0.50: opta_w, opta_desc = 1.03, "🔥 주전급 준수한 공격 활약"
            elif cur_rating >= 6.80 or cur_p90_exp >= 0.25: opta_w, opta_desc = 1.00, "⚖️ 리그 평균 수준"
            else: opta_w, opta_desc = 0.97, "⚠️ 기대 이하 / 부진"

        with st.expander("🔗 [FotMob 탭 연동] 지난 시즌 실적 및 포지션 맞춤형 등급", expanded=True):
            if is_gk_pos:
                st.markdown(f"- **골키퍼 실적**: 선방 `{st.session_state.get('f_gk_saves', 78)}회` / 실점 `{st.session_state.get('f_gk_conceded', 28)}` / 클린시트 `{st.session_state.get('f_gk_cs', 10)}경기` | **평점**: `★ {cur_rating:.2f}` ({opta_desc})")
            elif is_def_or_mid:
                tkl_disp_txt = f"수비적행동 `{raw_tkl_t1}회` (태클환산 `{cur_p90_tackles:.2f}/90`)" if raw_tkl_t1 > 120 else f"90분당 태클 `{cur_p90_tackles:.2f}회`"
                st.markdown(f"- **수비/중원 실적**: `{st.session_state['f_goals']}골 {st.session_state['f_assists']}도움` | **{tkl_disp_txt}** | **평균 경합승률**: `{cur_duels_avg:.1f}%` | **평점**: `★ {cur_rating:.2f}` ({opta_desc})")
            else:
                st.markdown(f"- **공격 실적**: `{st.session_state['f_goals']}골 {st.session_state['f_assists']}도움` (xG `{st.session_state['f_xg']:.2f}` / xA `{st.session_state['f_xa']:.2f}`) | **평점**: `★ {cur_rating:.2f}` ({opta_desc})")

        tm_market_value = st.number_input("트랜스퍼마르크트 시장 가치 (만 유로, €)", min_value=0, value=max(0, int(cf.get("tm", 4500))), step=50, key=f"tm_{k_id}")
        if tm_market_value > 0: st.caption(f"💡 시장가치 환산: **{fmt_tm_kor(tm_market_value)}** ({format_currency_desc(tm_market_value)})")

        is_loan_type = "임대" in transfer_type and "의무" not in transfer_type
        is_option_loan = "선택" in transfer_type
        is_obligation_loan = "의무" in transfer_type
        is_undisclosed = "비공개" in transfer_type
        is_fa = "FA" in transfer_type

        if is_loan_type:
            fee_label = "실제 지출/수령 초기 임대료 (Loan Fee, 만 유로, € · 무상 임대 시 0 입력)"
        elif is_obligation_loan:
            fee_label = "임대료 + 의무 완전이적료 합산 총액 (만 유로, €)"
        else:
            fee_label = "실제 방출(판매) 보장 이적료 (만 유로, €)" if is_out_trade else "실제 영입(지출) 보장 이적료 (만 유로, €)"

        actual_transfer_fee = st.number_input(fee_label, min_value=0, value=0 if is_undisclosed else max(0, int(cf.get("fee", 0))), step=50, key=f"fee_{k_id}", disabled=is_undisclosed)

        if is_undisclosed:
            st.info("💡 **비공개 이적 선택됨**: 시장 적정가와 동일하게 추정하여 분석합니다.")
        elif is_loan_type:
            st.caption("💡 **단순/선택 임대 안내**: 초기 임대료만 입력하거나 아래 주급만 입력해도 1년 적정 임대 가치와 공정하게 비교하여 평점이 산출됩니다.")
        elif actual_transfer_fee > 0:
            st.caption(f"💡 실제금액 환산: **{fmt_tm_kor(actual_transfer_fee)}** ({format_currency_desc(actual_transfer_fee)})")

        with st.expander("💼 [선택/수정 입력] 주급(Weekly Wage) & 연간 총비용 분석", expanded=True if cf.get("wage", 0.0) > 0 or is_fa or is_loan_type else False):
            weekly_wage_in = st.number_input("선수 주급 (만 유로, €/주 · 기본 0 통일)", min_value=0.0, value=max(0.0, float(cf.get("wage", 0.0))), step=0.5, key=f"wage_{k_id}")
            annual_wage_eur = weekly_wage_in * 52
            annual_transfer_amort = (actual_transfer_fee / 4.0) if (actual_transfer_fee > 0 and not is_loan_type) else actual_transfer_fee
            total_annual_cost = annual_transfer_amort + annual_wage_eur
            if weekly_wage_in > 0:
                st.caption(f"📌 **주급 환산**: 주당 약 {weekly_wage_in*10000*rate_krw/100000000:.1f}억원 (£{weekly_wage_in*rate_gbp:.1f}만) | **1년 총 부담 비용**: `{fmt_tm_kor(total_annual_cost)}`")

        player_notes = st.text_area("개인 메모 / 스카우팅 코멘트 (시트 저장 전용 · 인포그래픽 미표시)", value=cf.get("notes", ""), placeholder="예: 대인 방어 및 후방 빌드업 우수 (구글 시트에만 기록됩니다)", key=f"note_{k_id}")

    league_w = get_valuation_league_weight(selling_league)
    raw_stat_league_w = LEAGUE_WEIGHTS[selling_league]
    age_w = get_positional_age_weight(player_age, main_position)
    club_w = CLUB_TIERS[buying_club_tier]
    contract_w = CONTRACT_WEIGHTS[remaining_contract]
    pos_w = POSITION_WEIGHTS[main_position]
    vers_w = VERSATILITY_WEIGHTS[versatility]
    reg_w = REGISTRATION_WEIGHTS[reg_status]
    ttype_w = 0.95 if "바이백" in transfer_type else (0.97 if "셀온" in transfer_type else 1.00)
    stage_w = BIG_STAGE_WEIGHTS[big_stage]
    inj_w = INJURY_WEIGHTS[injury_status]
    urg_w = URGENCY_WEIGHTS[urgency_status]
    seller_w = SELLER_CONTEXT_WEIGHTS[seller_context]
    foot_w = get_foot_weight(player_foot, main_position)
    multi_w = MULTI_SEASON_WEIGHTS[multi_season]

    is_winter = "겨울" in season_val
    season_factor = 1.10 if is_winter else 1.00

    full_permanent_fair_val = (
        tm_market_value * league_w * age_w * club_w * contract_w * pos_w * vers_w
        * reg_w * opta_w * ttype_w * stage_w * inj_w * urg_w
        * seller_w * foot_w * multi_w * season_factor
    )

    if is_loan_type:
        fair_value = round(full_permanent_fair_val * 0.16, 1)
        calc_actual_fee = actual_transfer_fee
        diff, overpay_pct, loan_score_delta, status_label = compute_loan_evaluation(
            full_permanent_fair_val, calc_actual_fee, weekly_wage_in, is_option_loan, is_out_trade
        )
        expected_fair_weekly_wage = (full_permanent_fair_val * 0.0025) if full_permanent_fair_val > 0 else 5.0
    elif is_fa:
        fair_value = full_permanent_fair_val
        calc_actual_fee = actual_transfer_fee
        expected_fair_weekly_wage = (fair_value * 0.0025) if fair_value > 0 else 5.0
        if weekly_wage_in > 0:
            overpay_pct = ((weekly_wage_in - expected_fair_weekly_wage) / expected_fair_weekly_wage) * 100
            diff = (weekly_wage_in - expected_fair_weekly_wage) * 52
            status_label = "⚖️ 적정 주급 FA 영입" if abs(overpay_pct) <= 10.0 else (f"⚠️ 주급 오버페이 FA (+{overpay_pct:.1f}%)" if overpay_pct > 0 else f"💎 주급 혜자 FA ({overpay_pct:.1f}%)")
        else:
            overpay_pct, diff, status_label = 0.0, 0.0, "💎 FA 자유계약 영입"
    else:
        fair_value = full_permanent_fair_val
        calc_actual_fee = fair_value if is_undisclosed else actual_transfer_fee
        expected_fair_weekly_wage = (fair_value * 0.0025) if fair_value > 0 else 5.0
        diff = calc_actual_fee - fair_value
        overpay_pct = (diff / fair_value) * 100 if fair_value > 0 else 0.0
        if is_undisclosed: status_label = "⚖️ 비공개 (적정가 추정)"
        elif fair_value == 0 and calc_actual_fee == 0: status_label = "입력 대기 중"
        elif abs(diff) <= (fair_value * 0.05): status_label = "⚖️ 적정가 (Fair Deal)"
        elif diff > 0: status_label = f"⚠️ {'고가 매각 성공' if is_out_trade else '고평가/오버페이'} (+{overpay_pct:.1f}%)"
        else: status_label = f"💎 {'헐값 매각 손해' if is_out_trade else '저평가/혜자'} ({overpay_pct:.1f}%)"

    market_min = fair_value * (1.12 if is_winter else 1.04)
    market_max = fair_value * (1.18 if is_winter else 1.10)
    market_mid = (market_min + market_max) / 2.0
    ext_diff = calc_actual_fee - market_mid
    ext_overpay_pct = (ext_diff / market_mid) * 100 if market_mid > 0 else 0.0

    if tm_market_value > 0 and (calc_actual_fee > 0 or is_loan_type or is_fa or is_undisclosed or weekly_wage_in > 0):
        score_multiplier = 1.0 if is_out_trade else -1.0
        if is_fa:
            base_deal_score = 8.00
            val_score_delta = max(-3.0, min(1.5, -(overpay_pct / 30.0))) if weekly_wage_in > 0 else 0.5
        elif is_loan_type:
            base_deal_score = 7.50
            val_score_delta = loan_score_delta
        else:
            base_deal_score = 7.50
            val_score_delta = 0.0 if is_undisclosed else max(-3.5, min(2.5, score_multiplier * (overpay_pct / 20.0)))
            if is_obligation_loan and not is_out_trade:
                val_score_delta += 0.10
            if weekly_wage_in > 0 and expected_fair_weekly_wage > 0 and weekly_wage_in > expected_fair_weekly_wage * 1.5:
                val_score_delta -= min(0.6, (weekly_wage_in - expected_fair_weekly_wage * 1.5) / 10.0)

        rating_delta = max(-0.8, min(1.0, (cur_rating - 7.00) * 1.5))
        age_delta = max(-0.8, min(0.8, (age_w - 1.00) * 3.2))
        risk_delta = (
            (stage_w - 1.00) * 4.0 + (inj_w - 1.00) * 3.5 + (reg_w - 1.00) * 2.5
            + (urg_w - 1.00) * 1.5 + (multi_w - 1.00) * 3.5 + (foot_w - 1.00) * 2.0
        )

        final_deal_score = round(max(1.00, min(10.00, base_deal_score + val_score_delta + rating_delta + age_delta + risk_delta)), 2)
        ext_val_score_delta = val_score_delta if (is_fa or is_loan_type) else (0.0 if is_undisclosed else max(-3.5, min(2.5, score_multiplier * (ext_overpay_pct / 20.0))))
        ext_deal_score = round(max(1.00, min(10.00, base_deal_score + ext_val_score_delta + rating_delta + age_delta + risk_delta)), 2)

        def get_grade_info(score):
            if score >= 9.00: return "💎 S등급 (Masterclass)", "#10B981"
            elif score >= 8.00: return "🌟 A등급 (Excellent)", "#38BDF8"
            elif score >= 7.00: return "⚖️ B등급 (Solid / Fair)", "#FBBF24"
            elif score >= 6.00: return "⚠️ C등급 (Risky Deal)", "#F97316"
            else: return "🚨 D등급 (Panic / Bad)", "#EF4444"

        deal_grade, grade_hex_color = get_grade_info(final_deal_score)
        ext_deal_grade, ext_hex_color = get_grade_info(ext_deal_score)
    else:
        final_deal_score, ext_deal_score = 0.00, 0.00
        deal_grade, grade_hex_color = "분석 대기 중", "#94A3B8"
        ext_deal_grade, ext_hex_color = "분석 대기 중", "#94A3B8"

    if not is_loan_type and fair_value > 0:
        future_age = player_age + 3
        future_age_w = get_positional_age_weight(future_age, main_position)
        age_retention_ratio = (future_age_w / age_w) if age_w > 0 else 1.0
        pot_growth_bonus = 1.30 if player_age <= 22 else (1.15 if player_age <= 25 else (1.00 if player_age <= 28 else 0.92))
        proj_3yr_val = fair_value * age_retention_ratio * pot_growth_bonus
        recovery_pct = (proj_3yr_val / calc_actual_fee * 100.0) if calc_actual_fee > 0 else 100.0

        boom_mult = 1.38 if player_age <= 23 else (1.25 if player_age <= 27 else 1.12)
        proj_3yr_boom = proj_3yr_val * boom_mult
        proj_3yr_slump = proj_3yr_val * 0.58
        rec_boom_pct = (proj_3yr_boom / calc_actual_fee * 100.0) if calc_actual_fee > 0 else 135.0
        rec_slump_pct = (proj_3yr_slump / calc_actual_fee * 100.0) if calc_actual_fee > 0 else 58.0
    else:
        future_age, proj_3yr_val, recovery_pct = player_age + 3, 0.0, 0.0
        proj_3yr_boom, proj_3yr_slump, rec_boom_pct, rec_slump_pct = 0.0, 0.0, 0.0, 0.0

    is_gk = "GK" in main_position
    f_target_mins_t1 = 1440 if is_winter else 3036
    raw_lf_t1 = raw_stat_league_w / (LEAGUE_WEIGHTS.get(in_to_league_choice, 1.0))
    adapt_p_t1 = max(0.80, 1.0 - (max(0.0, LEAGUE_WEIGHTS.get(in_to_league_choice, 1.0) - raw_stat_league_w) * 0.45))
    final_lf_t1 = raw_lf_t1 * adapt_p_t1
    t_p90_t1 = f_target_mins_t1 / 90.0

    if not is_gk:
        p90_xg_t1 = (float(st.session_state["f_xg"]) / f_p90) * final_lf_t1
        p90_xa_t1 = (float(st.session_state["f_xa"]) / f_p90) * final_lf_t1
        p90_shots_t1 = (float(st.session_state["f_shots"]) / f_p90) * final_lf_t1
        p90_sot_t1 = (float(st.session_state["f_sot"]) / f_p90) * final_lf_t1
        p90_chances_t1 = (float(st.session_state["f_chances"]) / f_p90) * final_lf_t1
        p90_dribbles_t1 = (float(st.session_state["f_dribbles"]) / f_p90) * final_lf_t1
        p90_box_t1 = (float(st.session_state["f_touches_box"]) / f_p90) * final_lf_t1
        p90_tackles_t1 = (float(st.session_state["f_tackles"]) / f_p90) * (1.0 / final_lf_t1)

        fin_ratio_t1 = float(st.session_state["f_goals"]) / float(st.session_state["f_xg"]) if float(st.session_state["f_xg"]) > 0 else 1.0
        pj_goals_t1 = round(p90_xg_t1 * t_p90_t1 * fin_ratio_t1, 1)
        pj_xg_t1 = round(p90_xg_t1 * t_p90_t1, 2)
        pj_assists_t1 = round(p90_xa_t1 * t_p90_t1, 1)
        pj_xa_t1 = round(p90_xa_t1 * t_p90_t1, 2)
        pj_shots_t1 = round(p90_shots_t1 * t_p90_t1, 0)
        pj_sot_t1 = round(p90_sot_t1 * t_p90_t1, 0)
        pj_chances_t1 = round(p90_chances_t1 * t_p90_t1, 0)
        pj_dribbles_t1 = round(p90_dribbles_t1 * t_p90_t1, 0)
        pj_box_t1 = round(p90_box_t1 * t_p90_t1, 0)
        pj_tackles_t1 = round(p90_tackles_t1 * t_p90_t1, 0)
    else:
        pj_goals_t1 = pj_xg_t1 = pj_assists_t1 = pj_xa_t1 = pj_shots_t1 = pj_sot_t1 = pj_chances_t1 = pj_dribbles_t1 = pj_box_t1 = pj_tackles_t1 = 0.0

    pj_rating_t1 = round(max(6.0, cur_rating - (1.0 - final_lf_t1) * 0.9), 2)

    with col2:
        st.subheader("🖼️ [V9 Ultra FM Scouting Edition] 초고화질 스카우팅 인포그래픽 보드")
        display_name = player_name.strip() if player_name.strip() else "선수명 미입력"
        display_nat = f"({player_nat.strip()})" if player_nat.strip() else ""
        pos_short = main_position.split(" (")[0]
        ttype_short = transfer_type.split(" (")[0]
        reg_short = reg_status.split(" (")[0]
        urg_short = urgency_status.split(" (")[0]
        seller_short = seller_context.split(" (")[0]
        foot_short = player_foot.split(" (")[0]
        multi_short = multi_season.split(" (")[0]

        from_t_disp = in_from_team.strip() if in_from_team.strip() else "원소속팀"
        to_t_disp = in_to_team.strip() if in_to_team.strip() else "영입구단"
        tag_badge_txt = "TRANSFER OUT · 방출/매각" if is_out_trade else "TRANSFER IN · 영입/보강"
        badge_bg = "linear-gradient(90deg, #E11D48, #BE123C)" if is_out_trade else "linear-gradient(90deg, #2563EB, #4F46E5)"
        fee_display = "비공개 (추정)" if is_undisclosed else (f"임대료 {fmt_tm_kor(calc_actual_fee)}" if is_loan_type else (fmt_tm_kor(calc_actual_fee) if not is_fa else "FA (€0)"))

        idx_league = to_public_index(raw_stat_league_w, 0.45, 1.00)
        idx_age = to_public_index(age_w, 0.72, 1.25)
        idx_perf = int(round(max(55, min(98, (cur_rating - 6.0) * 22 + 52))))
        idx_stage = to_public_index((stage_w + multi_w) / 2.0, 0.96, 1.04)
        idx_inj = to_public_index(inj_w, 0.92, 1.02)
        idx_tactic = to_public_index((pos_w + vers_w + reg_w + urg_w + foot_w) / 5.0, 0.98, 1.04)

        hex_cats = ['리그 경쟁력', '에이징/포텐', '직전 퍼포먼스', '빅매치/꾸준함', '피지컬 내구성', '전술 적합성']
        hex_scores = [idx_league, idx_age, idx_perf, idx_stage, idx_inj, idx_tactic]
        svg_radar_t1 = build_svg_radar(hex_cats, hex_scores, color_a="#38BDF8" if not is_out_trade else "#F43F5E", size=330)

        donut_main = build_svg_donut_ring(final_deal_score, 10.0, grade_hex_color, "모델 정밀 평점", size=110)
        donut_ext = build_svg_donut_ring(ext_deal_score, 10.0, ext_hex_color, "외부 시장 평점", size=110)

        max_v_ref = max([tm_market_value, fair_value, calc_actual_fee, proj_3yr_val, 1000.0]) * 1.12
        w_tm = min(100, int(tm_market_value / max_v_ref * 100))
        w_fair = min(100, int(fair_value / max_v_ref * 100))
        w_act = min(100, int(calc_actual_fee / max_v_ref * 100))
        w_3yr = min(100, int(proj_3yr_val / max_v_ref * 100))

        mini_from_img = f"<img src='{final_from_logo}' style='width:22px; height:22px; object-fit:contain; vertical-align:middle; margin-right:5px; filter:drop-shadow(0 1px 2px rgba(0,0,0,0.6));'/>" if final_from_logo else "🏟️ "
        mini_to_img = f"<img src='{final_to_logo}' style='width:22px; height:22px; object-fit:contain; vertical-align:middle; margin-right:5px; filter:drop-shadow(0 1px 2px rgba(0,0,0,0.6));'/>" if final_to_logo else "🛡️ "
        route_with_logos_html = f"<span style='display:inline-flex; align-items:center;'>{mini_from_img}<b>{from_t_disp}</b> &nbsp;➔&nbsp; {mini_to_img}<b style='color:#FFFFFF;'>{to_t_disp}</b> &nbsp;<span style='font-size:11.5px; color:#93C5FD;'>({in_to_league_choice.split(' (')[0]})</span></span>"

        hero_logo_url = final_to_logo if final_to_logo else final_from_logo
        hero_club_emblem_html = (
            f"<div style='width:80px; height:80px; border-radius:18px; background:radial-gradient(circle, rgba(30,41,59,0.95) 0%, rgba(9,13,22,0.98) 100%); border:2px solid #38BDF8; box-shadow:0 0 18px rgba(56,189,248,0.45); display:flex; align-items:center; justify-content:center; padding:8px; margin-right:18px; flex-shrink:0;'>"
            f"<img src='{hero_logo_url}' style='width:100%; height:100%; object-fit:contain; filter:drop-shadow(0 2px 4px rgba(0,0,0,0.65));'/></div>"
            if hero_logo_url else
            f"<div style='width:74px; height:74px; border-radius:18px; background:linear-gradient(135deg, #1E293B, #0F172A); border:2px solid #38BDF8; display:flex; align-items:center; justify-content:center; font-size:30px; font-weight:900; color:#38BDF8; margin-right:18px; flex-shrink:0;'>🛡️</div>"
        )

        act_bar_bg = "linear-gradient(90deg, #0284C7, #38BDF8)" if overpay_pct <= 5 else "linear-gradient(90deg, #E11D48, #FB7185)"
        proj_stat_line = (
            f"예상 득점 <b style='color:#10B981;'>{pj_goals_t1:.1f}골</b>(xG {pj_xg_t1:.2f}) · 예상 도움 <b style='color:#A855F7;'>{pj_assists_t1:.1f}도움</b>(xA {pj_xa_t1:.2f}) · 슈팅 <b>{int(pj_shots_t1)}회</b> · 기회창출 <b>{int(pj_chances_t1)}회</b> · 예상 평점 <b style='color:#FBBF24;'>★{pj_rating_t1:.2f}</b>"
            if not is_gk else
            f"골키퍼 첫 시즌 예상 FotMob 평점 <b style='color:#FBBF24;'>★{pj_rating_t1:.2f}</b> (직전 선방 {st.session_state.get('f_gk_saves', 78)}회 · 클린시트 {st.session_state.get('f_gk_cs', 10)}회)"
        )

        if not is_loan_type and fair_value > 0:
            resale_scenarios_html = f"""
            <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:6px; margin-bottom:12px; text-align:center;">
                <div style="background:#090D16; border:1px solid rgba(16,185,129,0.4); border-radius:8px; padding:6px 4px;">
                    <div style="font-size:10px; color:#34D399; font-weight:800;">🔥 대폭발 (★7.4+)</div>
                    <div style="font-size:12px; font-weight:900; color:#FFFFFF; margin-top:2px;">€{proj_3yr_boom/100:.1f}m</div>
                    <div style="font-size:9.5px; color:#6EE7B7; font-weight:700;">회수율 {rec_boom_pct:.0f}%</div>
                </div>
                <div style="background:#090D16; border:1px solid rgba(192,132,252,0.45); border-radius:8px; padding:6px 4px;">
                    <div style="font-size:10px; color:#D8B4FE; font-weight:800;">⚖️ 기대치 부합</div>
                    <div style="font-size:12px; font-weight:900; color:#FFFFFF; margin-top:2px;">€{proj_3yr_val/100:.1f}m</div>
                    <div style="font-size:9.5px; color:#C084FC; font-weight:700;">회수율 {recovery_pct:.0f}%</div>
                </div>
                <div style="background:#090D16; border:1px solid rgba(251,113,133,0.4); border-radius:8px; padding:6px 4px;">
                    <div style="font-size:10px; color:#FB7185; font-weight:800;">⚠️ 부진·부상</div>
                    <div style="font-size:12px; font-weight:900; color:#FFFFFF; margin-top:2px;">€{proj_3yr_slump/100:.1f}m</div>
                    <div style="font-size:9.5px; color:#FDA4AF; font-weight:700;">회수율 {rec_slump_pct:.0f}%</div>
                </div>
            </div>
            """
        else:
            resale_scenarios_html = ""

        fm_mini_pitch_svg = build_fm_mini_pitch_svg(
            main_position, versatility, manual_sub_positions,
            {
                "pass_pct": st.session_state.get("f_pass_pct", 88.2),
                "p90_drib": st.session_state.get("f_dribbles", 14) / f_p90,
                "p90_box": st.session_state.get("f_touches_box", 153) / f_p90,
                "p90_tkl": cur_p90_tackles
            }
        )
        fm_traits, fm_pros, fm_cons = generate_fm_scouting_features(
            main_position, player_age, cur_rating,
            st.session_state["f_goals"], st.session_state["f_xg"],
            st.session_state["f_assists"], st.session_state["f_xa"],
            st.session_state["f_shots"], st.session_state["f_sot"],
            st.session_state["f_chances"], st.session_state.get("f_big_chances", 2),
            st.session_state["f_dribbles"], st.session_state["f_touches_box"],
            st.session_state["f_tackles"], st.session_state.get("f_pass_pct", 88.2),
            st.session_state.get("f_duels_pct", 62.4), st.session_state.get("f_aerial_pct", 65.8),
            st.session_state.get("f_pk", 0),
            st.session_state.get("f_gk_saves", 78), st.session_state.get("f_gk_conceded", 28),
            st.session_state.get("f_gk_prevented", 2.45), st.session_state.get("f_gk_cs", 10),
            st.session_state.get("f_gk_errors", 0), st.session_state.get("f_gk_claims", 18),
            st.session_state["f_matches"], st.session_state.get("f_starts", 25),
            st.session_state["f_mins"], overpay_pct, big_stage, injury_status,
            reg_status, versatility, remaining_contract, urgency_status, raw_stat_league_w,
            seller_str=seller_context, foot_str=player_foot, multi_str=multi_season
        )

        traits_badges_html = "".join([
            f"<span style='background:rgba(56,189,248,0.14); border:1px solid rgba(56,189,248,0.45); color:#E0F2FE; padding:5px 10px; border-radius:8px; font-size:11.5px; font-weight:800; display:inline-block;'>{tr}</span>"
            for tr in fm_traits
        ])
        pros_items_html = "".join([
            f"<div style='display:flex; align-items:center; gap:7px; background:rgba(16,185,129,0.10); border-left:3px solid #10B981; padding:6px 10px; border-radius:6px; margin-bottom:5px; font-size:11.5px; color:#E2E8F0; font-weight:700;'><span style='color:#34D399;'>🟢</span> {pr}</div>"
            for pr in fm_pros
        ])
        cons_items_html = "".join([
            f"<div style='display:flex; align-items:center; gap:7px; background:rgba(244,63,94,0.10); border-left:3px solid #F43F5E; padding:6px 10px; border-radius:6px; margin-bottom:5px; font-size:11.5px; color:#E2E8F0; font-weight:700;'><span style='color:#FB7185;'>🔴</span> {cn}</div>"
            for cn in fm_cons
        ])

        fair_lbl_top = "1년 적정 임대가치" if is_loan_type else "모델 산출 적정가"
        kpi_fee_val = "비공개" if is_undisclosed else ("FA (€0)" if is_fa else fmt_tm_kor(calc_actual_fee, multiline=True))

        tab1_board_html = f"""
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:16px; padding-bottom:12px; border-bottom:1px solid rgba(148,163,184,0.18);">
            <div style="display:flex; align-items:center; gap:10px;">
                <span style="background:{badge_bg}; color:#FFFFFF; font-size:11px; font-weight:900; padding:5px 12px; border-radius:20px; letter-spacing:0.5px;">{tag_badge_txt}</span>
                <span style="background:rgba(30,41,59,0.9); border:1px solid #475569; color:#E2E8F0; font-size:12px; font-weight:700; padding:4px 11px; border-radius:20px;">{season_val.split(' (')[0]} · {ttype_short}</span>
            </div>
            <div style="background:rgba(14,165,233,0.14); border:1px solid rgba(56,189,248,0.45); color:#38BDF8; font-size:13.5px; font-weight:800; padding:6px 15px; border-radius:20px;">
                {route_with_logos_html}
            </div>
        </div>

        <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:16px;">
            <div style="display:flex; align-items:center; flex:1; min-width:260px;">
                {hero_club_emblem_html}
                <div>
                    <div style="font-size:11px; font-weight:800; color:#38BDF8; letter-spacing:1px; margin-bottom:3px;">OFFICIAL TRANSFER SCOUTING REPORT</div>
                    <div style="font-size:30px; font-weight:900; color:#FFFFFF; letter-spacing:-0.8px; line-height:1.15;">
                        {display_name} <span style="font-size:16px; font-weight:600; color:#94A3B8;">{display_nat}</span>
                    </div>
                    <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:9px;">
                        <span style="background:#0F172A; border:1px solid #334155; padding:4px 10px; border-radius:8px; font-size:11.5px; color:#E2E8F0;">🎂 <b>만 {player_age}세</b></span>
                        <span style="background:#0F172A; border:1px solid #38BDF8; padding:4px 10px; border-radius:8px; font-size:11.5px; color:#7DD3FC;">⚽ <b>{pos_short}</b></span>
                        <span style="background:#0F172A; border:1px solid #334155; padding:4px 10px; border-radius:8px; font-size:11.5px; color:#E2E8F0;"><b>{foot_short}</b></span>
                        <span style="background:#0F172A; border:1px solid #334155; padding:4px 10px; border-radius:8px; font-size:11.5px; color:#E2E8F0;">🌍 출발: <b>{selling_league.split(' (')[0]}</b></span>
                    </div>
                </div>
            </div>
            <div style="display:flex; gap:14px; align-items:center;">
                <div style="text-align:center;">{donut_main}</div>
                <div style="text-align:center;">{donut_ext}</div>
            </div>
        </div>

        <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; margin-bottom:16px;">
            <div class="kpi-card" style="border-top:3px solid #64748B;">
                <div style="font-size:11px; color:#94A3B8; font-weight:700;">TM 기준 시장가치</div>
                <div style="font-size:19px; font-weight:900; color:#F8FAFC; margin-top:4px;">{fmt_tm_kor(tm_market_value, multiline=True)}</div>
                <div style="font-size:11px; color:#64748B; margin-top:2px;">{format_currency_desc(tm_market_value).split(' | ')[0]}</div>
            </div>
            <div class="kpi-card" style="border-top:3px solid #10B981;">
                <div style="font-size:11px; color:#6EE7B7; font-weight:700;">{fair_lbl_top}</div>
                <div style="font-size:19px; font-weight:900; color:#10B981; margin-top:4px;">{fmt_tm_kor(fair_value, multiline=True)}</div>
                <div style="font-size:11px; color:#64748B; margin-top:2px;">{format_currency_desc(fair_value).split(' | ')[0]}</div>
            </div>
            <div class="kpi-card" style="border-top:3px solid #38BDF8;">
                <div style="font-size:11px; color:#7DD3FC; font-weight:700;">실제 거래 금액</div>
                <div style="font-size:19px; font-weight:900; color:#38BDF8; margin-top:4px;">{kpi_fee_val}</div>
                <div style="font-size:11px; color:#94A3B8; margin-top:2px;">적정 대비 {fmt_tm_kor(diff, signed=True)}</div>
            </div>
            <div class="kpi-card" style="border-top:3px solid #F59E0B;">
                <div style="font-size:11px; color:#FCD34D; font-weight:700;">현실 시장 적정 범위</div>
                <div style="font-size:16px; font-weight:900; color:#FBBF24; margin-top:6px;">€{market_min/100:.1f}m ~ €{market_max/100:.1f}m</div>
                <div style="font-size:11px; color:#94A3B8; margin-top:2px;">({int(market_min):,}만~{int(market_max):,}만)</div>
                <div style="font-size:11px; color:#E2E8F0; margin-top:2px;">{status_label.split(' (')[0]} ({overpay_pct:+.1f}%)</div>
            </div>
        </div>

        <div style="display:grid; grid-template-columns: 1.02fr 1.12fr; gap:14px; margin-bottom:16px; align-items:stretch;">
            <div class="glass-panel" style="padding:16px; text-align:center; display:flex; flex-direction:column; justify-content:center;">
                <div style="font-size:13.5px; font-weight:900; color:#38BDF8; letter-spacing:0.3px; margin-bottom:6px;">💠 6각형 스카우팅 밸런스 인덱스</div>
                {svg_radar_t1}
            </div>
            <div class="glass-panel" style="padding:18px; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                    <div style="font-size:13.5px; font-weight:900; color:#10B981; margin-bottom:12px;">💰 이적료 밸류에이션 & 3년 후(만 {future_age}세) 시나리오</div>
                    <div style="margin-bottom:10px;">
                        <div style="display:flex; justify-content:space-between; font-size:11.5px; margin-bottom:4px;"><span style="color:#94A3B8; font-weight:700;">TM 시장가치</span><b style="color:#F8FAFC;">{fmt_tm_kor(tm_market_value)} ({format_currency_desc(tm_market_value).split(' | ')[0]})</b></div>
                        <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_tm}%; background:linear-gradient(90deg, #475569, #94A3B8); height:100%; border-radius:5px;"></div></div>
                    </div>
                    <div style="margin-bottom:10px;">
                        <div style="display:flex; justify-content:space-between; font-size:11.5px; margin-bottom:4px;"><span style="color:#6EE7B7; font-weight:700;">{fair_lbl_top}</span><b style="color:#10B981;">{fmt_tm_kor(fair_value)} ({format_currency_desc(fair_value).split(' | ')[0]})</b></div>
                        <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_fair}%; background:linear-gradient(90deg, #059669, #34D399); height:100%; border-radius:5px;"></div></div>
                    </div>
                    <div style="margin-bottom:10px;">
                        <div style="display:flex; justify-content:space-between; font-size:11.5px; margin-bottom:4px;"><span style="color:#7DD3FC; font-weight:700;">실제 거래 금액 ({status_label.split(' (')[0]})</span><b style="color:#38BDF8;">{fee_display}</b></div>
                        <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_act}%; background:{act_bar_bg}; height:100%; border-radius:5px;"></div></div>
                    </div>
                    <div style="margin-bottom:8px;">
                        <div style="display:flex; justify-content:space-between; font-size:11.5px; margin-bottom:4px;"><span style="color:#D8B4FE; font-weight:700;">3년 후 기준 리세일 (회수율 {recovery_pct:.0f}%)</span><b style="color:#C084FC;">{fmt_tm_kor(proj_3yr_val)}</b></div>
                        <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_3yr}%; background:linear-gradient(90deg, #7E22CE, #C084FC); height:100%; border-radius:5px;"></div></div>
                    </div>
                    {resale_scenarios_html}
                </div>
                <div style="background:linear-gradient(135deg, rgba(2,132,199,0.18), rgba(15,23,42,0.9)); border:1px solid rgba(56,189,248,0.35); border-radius:12px; padding:11px 13px;">
                    <div style="font-size:11px; font-weight:900; color:#38BDF8; margin-bottom:4px;">📱 FOTMOB 이적 첫 시즌 예상 성적 ({f_target_mins_t1:,}분 출전 기준)</div>
                    <div style="font-size:12px; color:#F8FAFC; line-height:1.45;">{proj_stat_line}</div>
                </div>
            </div>
        </div>

        <div class="glass-panel" style="padding:16px 18px; margin-bottom:16px;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
                <div style="font-size:13px; font-weight:900; color:#34D399; letter-spacing:0.3px;">🎮 FM SCOUTING INTELLIGENCE · 포지션 숙련도 & 전술 아키타입 & 장단점 리포트</div>
                <div style="font-size:11px; color:#94A3B8; font-weight:700;"><span style="color:#10B981;">●</span> 천연(주포지션) &nbsp;<span style="color:#FBBF24;">●</span> 능숙(서브포지션)</div>
            </div>
            <div style="display:grid; grid-template-columns: 165px 1fr; gap:16px; align-items:center;">
                <div style="background:#090D16; border:1px solid #1E293B; border-radius:12px; padding:10px; text-align:center;">
                    {fm_mini_pitch_svg}
                </div>
                <div style="display:flex; flex-direction:column; gap:10px;">
                    <div style="background:#090D16; border:1px solid #1E293B; border-radius:10px; padding:10px 12px;">
                        <div style="font-size:11px; font-weight:800; color:#38BDF8; margin-bottom:6px;">🧬 전술 롤 아키타입 & 선호하는 플레이 (Tactical Role & Player Traits)</div>
                        <div style="display:flex; flex-wrap:wrap; gap:6px;">{traits_badges_html}</div>
                    </div>
                    <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px;">
                        <div style="background:#090D16; border:1px solid rgba(16,185,129,0.28); border-radius:10px; padding:10px 12px;">
                            <div style="font-size:11px; font-weight:900; color:#34D399; margin-bottom:6px;">🟢 핵심 강점 (PROS)</div>
                            {pros_items_html}
                        </div>
                        <div style="background:#090D16; border:1px solid rgba(244,63,94,0.28); border-radius:10px; padding:10px 12px;">
                            <div style="font-size:11px; font-weight:900; color:#FB7185; margin-bottom:6px;">🔴 약점 및 리스크 (CONS)</div>
                            {cons_items_html}
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="glass-panel" style="padding:16px 18px;">
            <div style="font-size:12.5px; font-weight:900; color:#94A3B8; margin-bottom:12px; letter-spacing:0.3px;">📋 15대 세부 스카우팅 프로파일링 (가중치 알고리즘 반영 · 배율 비공개)</div>
            <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:8px; font-size:11.5px;">
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #38BDF8;"><div style="color:#64748B; font-size:10px; font-weight:700;">01. 출발 리그 수준</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{selling_league.split(' (')[0]}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #10B981;"><div style="color:#64748B; font-size:10px; font-weight:700;">02. 에이징 커브 구간</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">만 {player_age}세 ({pos_short})</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #A855F7;"><div style="color:#64748B; font-size:10px; font-weight:700;">03. 영입 구단 스케일</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{buying_club_tier.split(':')[0]}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #F59E0B;"><div style="color:#64748B; font-size:10px; font-weight:700;">04. 잔여 계약 기간</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{remaining_contract.split(' (')[0]}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #EC4899;"><div style="color:#64748B; font-size:10px; font-weight:700;">05. 주 포지션 가치</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{pos_short}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #2DD4BF;"><div style="color:#64748B; font-size:10px; font-weight:700;">06. 멀티 포지션 소화</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{versatility.split(' (')[0]}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #38BDF8;"><div style="color:#64748B; font-size:10px; font-weight:700;">07. 등록 쿼터 / HG</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{reg_short}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #10B981;"><div style="color:#64748B; font-size:10px; font-weight:700;">08. 직전 시즌 활약도</div><div style="color:#38BDF8; font-weight:800; margin-top:2px;">★{cur_rating:.2f} ({opta_desc.split(' ')[1]})</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #A855F7;"><div style="color:#64748B; font-size:10px; font-weight:700;">09. 계약 및 이적 형태</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{ttype_short}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #F59E0B;"><div style="color:#64748B; font-size:10px; font-weight:700;">10. 빅매치 / UCL 검증</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{big_stage.split(' (')[0]}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #EC4899;"><div style="color:#64748B; font-size:10px; font-weight:700;">11. 메디컬 (직전 1년)</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{injury_status.split(' (')[0]}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #2DD4BF;"><div style="color:#64748B; font-size:10px; font-weight:700;">12. 구단 영입 절박성</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{urg_short}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #FB7185;"><div style="color:#64748B; font-size:10px; font-weight:700;">13. 파는 구단 사정</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{seller_short}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #FBBF24;"><div style="color:#64748B; font-size:10px; font-weight:700;">14. 주발 희소성</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{foot_short}</div></div>
                <div style="background:#090D16; padding:8px 10px; border-radius:10px; border-left:3px solid #C084FC;"><div style="color:#64748B; font-size:10px; font-weight:700;">15. 멀티 시즌 검증</div><div style="color:#F8FAFC; font-weight:800; margin-top:2px;">{multi_short}</div></div>
            </div>
        </div>
        """
        render_copyable_infographic(tab1_board_html, filename=f"scouting_{display_name}", height=1200)

        with st.expander("🔍 [내부 관리용] 15대 세부 가중치 적용 현황표 & 누적 배율 (외부 비공개 확인용)", expanded=False):
            eff_ttype_disp = 0.16 if is_loan_type else ttype_w
            total_multiplier = (
                league_w * age_w * club_w * contract_w * pos_w * vers_w * reg_w
                * opta_w * eff_ttype_disp * stage_w * inj_w * urg_w
                * seller_w * foot_w * multi_w * season_factor
            )
            df_weights_live = pd.DataFrame({
                "가중치 세부 항목": [
                    "① 원소속 리그 (이적료 보정 가중치)", "② 포지션별 나이(에이징 커브)", "③ 영입 구단 규모 (클럽 티어)",
                    "④ 이적 당시 잔여 계약 기간", "⑤ 주 포지션 시장 희소성", "⑥ 멀티 포지션 소화 능력",
                    "⑦ 스쿼드 등록 / HG 쿼터", "⑧ FotMob 실적 및 평점 가중치", "⑨ 이적 형태 & 계약 조항",
                    "⑩ UCL / 빅매치 검증도", "⑪ 부상 내구성 (직전 1년 기준)", "⑫ 영입 구단 절박성 & 취약 포지션",
                    "⑬ 파는 구단 사정 & 라이벌 택스", "⑭ 주발 희소성 (왼발/양발 프리미엄)", "⑮ 멀티 시즌 검증도 (원시즌 원더)",
                    "❄️ 계절성 프리미엄 (겨울 특수)", "🎯 [종합] 최종 누적 가중치 배율"
                ],
                "선택된 조건 / 등급": [
                    selling_league.split(" (")[0], f"만 {player_age}세 ({pos_short})", buying_club_tier.split(":")[0],
                    remaining_contract.split(" (")[0], pos_short, versatility.split(" (")[0],
                    reg_status.split(" (")[0], f"★{cur_rating:.2f} ({opta_desc})", ttype_short,
                    big_stage.split(" (")[0], injury_status.split(" (")[0], urgency_status.split(" (")[0],
                    seller_short, foot_short, multi_short,
                    "+10% 겨울 프리미엄" if is_winter else "여름 표준 시장", "15대 가중치 총 곱셈 합산"
                ],
                "실시간 배율": [
                    f"{league_w:.2f}x (스탯용 {raw_stat_league_w:.2f}x)", f"{age_w:.2f}x", f"{club_w:.2f}x", f"{contract_w:.2f}x",
                    f"{pos_w:.2f}x", f"{vers_w:.2f}x", f"{reg_w:.2f}x", f"{opta_w:.2f}x",
                    f"{eff_ttype_disp:.2f}x", f"{stage_w:.2f}x", f"{inj_w:.2f}x", f"{urg_w:.2f}x",
                    f"{seller_w:.2f}x", f"{foot_w:.2f}x", f"{multi_w:.2f}x",
                    f"{season_factor:.2f}x", f"✨ {total_multiplier:.3f}x"
                ]
            })
            st.table(df_weights_live)

    st.markdown("---")
    display_pname_t1 = player_name.strip() if player_name.strip() else "선수명 미입력"
    tag_btn_name_t1 = "🔴 방출(OUT) 데이터" if is_out_trade else "🔵 영입(IN) 데이터"
    btn_label_t1 = f"🔄 '{display_pname_t1}' 수정된 데이터 구글 시트에 업데이트(덮어쓰기)" if edit_toggle else f"💾 {tag_btn_name_t1} 구글 시트에 바로 저장하기 (15대 가중치·구단 로고 자동 저장)"

    if st.button(btn_label_t1, type="primary", use_container_width=True, key="save_btn_tab1"):
        if not player_name.strip():
            st.warning("⚠️ 선수 이름을 먼저 입력해 주세요.")
        else:
            action_type = "update_existing" if edit_toggle else "save_all"
            with st.spinner("구글 시트에 데이터를 기록 중입니다..."):
                if in_from_team.strip() and raw_from_logo:
                    st.session_state["custom_club_logos"][in_from_team.strip()] = raw_from_logo
                if in_to_team.strip() and raw_to_logo:
                    st.session_state["custom_club_logos"][in_to_team.strip()] = raw_to_logo

                contract_desc = remaining_contract.split(" (")[0]
                nat_str = player_nat if player_nat.strip() else "미상"
                clean_user_note = clean_notes_display(player_notes)
                detailed_notes = f"[{'방출' if is_out_trade else '영입'}|{ttype_short}|{reg_short}|{urg_short}|UCL:{stage_w:.2f}|메디컬:{inj_w:.2f}] 계약:{contract_desc}"
                if clean_user_note: detailed_notes += f" | {clean_user_note}"
                if is_gk: detailed_notes += f" | GK[선방:{st.session_state.get('f_gk_saves', 78)}|실점:{st.session_state.get('f_gk_conceded', 28)}]"
                detailed_notes += f" ||SELLER:{seller_short}|| ||FOOT:{foot_short}|| ||MULTI:{multi_short}||"
                if manual_sub_positions: detailed_notes += f" ||SUBPOS:{','.join(manual_sub_positions)}||"
                if raw_from_logo: detailed_notes += f" ||LOGO_FROM:{raw_from_logo}||"
                if raw_to_logo: detailed_notes += f" ||LOGO_TO:{raw_to_logo}||"

                payload = {
                    "action": action_type, "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "season": season_val, "name": player_name, "nat": nat_str, "age": int(player_age),
                    "pos": pos_short, "from_league": selling_league.split(" (")[0],
                    "buying_tier": buying_club_tier.split(":")[0], "transfer_type": ttype_short,
                    "tm_val": float(tm_market_value), "fee": float(calc_actual_fee),
                    "fair_val": round(fair_value, 1), "diff": round(diff, 1),
                    "status": status_label, "deal_score": float(final_deal_score),
                    "prev_matches": int(st.session_state["f_matches"]), "prev_mins": int(st.session_state["f_mins"]),
                    "prev_goals": int(st.session_state["f_goals"]), "prev_xg": float(st.session_state["f_xg"]),
                    "prev_assists": int(st.session_state["f_assists"]), "prev_xa": float(st.session_state["f_xa"]),
                    "prev_shots": int(st.session_state["f_shots"]), "prev_sot": int(st.session_state["f_sot"]),
                    "prev_chances": int(st.session_state["f_chances"]), "prev_dribbles": int(st.session_state["f_dribbles"]),
                    "prev_touches_box": int(st.session_state["f_touches_box"]), "prev_tackles": int(st.session_state["f_tackles"]),
                    "prev_rating": float(cur_rating), "prev_starts": int(st.session_state.get("f_starts", 25)),
                    "prev_big_chances": int(st.session_state.get("f_big_chances", 2)), "prev_pk": int(st.session_state.get("f_pk", 0)),
                    "prev_pass_pct": float(st.session_state.get("f_pass_pct", 88.2)), "prev_duels_pct": float(st.session_state.get("f_duels_pct", 62.4)),
                    "prev_aerial_pct": float(st.session_state.get("f_aerial_pct", 65.8)),
                    "to_league": in_to_league_choice.split(" (")[0], "proj_mins": int(f_target_mins_t1),
                    "proj_goals": float(pj_goals_t1), "proj_xg": float(pj_xg_t1),
                    "proj_assists": float(pj_assists_t1), "proj_xa": float(pj_xa_t1),
                    "proj_shots": float(pj_shots_t1), "proj_sot": float(pj_sot_t1),
                    "proj_chances": float(pj_chances_t1), "proj_dribbles": float(pj_dribbles_t1),
                    "proj_box": float(pj_box_t1), "proj_tackles": float(pj_tackles_t1),
                    "proj_rating": float(pj_rating_t1), "notes": detailed_notes,
                    "from_team": in_from_team.strip(), "to_team": in_to_team.strip(),
                    "to_league_name": in_to_league_choice.split(" (")[0],
                    "trade_type": "OUT" if is_out_trade else "IN",
                    "weekly_wage": float(weekly_wage_in) if 'weekly_wage_in' in locals() else 0.0,
                    "gk_saves": int(st.session_state.get("f_gk_saves", 0)) if is_gk else 0,
                    "gk_conceded": int(st.session_state.get("f_gk_conceded", 0)) if is_gk else 0,
                    "gk_prevented": float(st.session_state.get("f_gk_prevented", 0.0)) if is_gk else 0.0,
                    "gk_cs": int(st.session_state.get("f_gk_cs", 0)) if is_gk else 0,
                    "gk_errors": int(st.session_state.get("f_gk_errors", 0)) if is_gk else 0,
                    "gk_claims": int(st.session_state.get("f_gk_claims", 0)) if is_gk else 0
                }
                try:
                    res = requests.post(GOOGLE_SHEET_WEBAPP_URL, data=json.dumps(payload), headers={"Content-Type": "text/plain;charset=utf-8"}, timeout=30, allow_redirects=True)
                    res_json = res.json()
                    if res.status_code in [200, 302] and res_json.get("status") == "success":
                        st.session_state["last_saved_msg"] = f"✅ '{player_name}' 선수의 15대 가중치 데이터와 구단 로고가 성공적으로 {'수정' if edit_toggle else '저장'}되었습니다!"
                        st.cache_data.clear()
                        st.session_state["current_form"] = default_form_template.copy()
                        st.session_state["form_key_id"] += 1
                        st.rerun()
                    else: st.error(f"⚠️ 저장 실패: {res_json.get('message', '통신 오류')}")
                except Exception as e: st.error(f"⚠️ 저장 오류: {e}")

_part1b_end = True
# ==============================================================================
# [PART 2-A] TAB 2 (FotMob 영어 스샷 자동 번역·입력 + 시즌 성적 프로젝션)
# ==============================================================================

# ================= TAB 2: FotMob 시즌 성적 & 이적 예측 =================
with tab2:
    st.subheader("📱 FotMob 스타일 시즌 스탯 입력 & 이적 첫 시즌 성적 프로젝션")

    if st.session_state.get("last_fotmob_ocr_msg"):
        st.success(st.session_state["last_fotmob_ocr_msg"])
        st.session_state["last_fotmob_ocr_msg"] = None

    with st.container(border=True):
        st.markdown("##### 📸 FotMob 영어 스탯 스크린샷 업로드 ➔ 자동 번역 & 100% 정확 입력")
        if not st.session_state.get("gemini_api_key_val"):
            st.warning("⚠️ 좌측 사이드바에서 Gemini API 키를 먼저 입력해 주세요.")
        else:
            fm_up_c1, fm_up_c2 = st.columns([2.2, 1])
            with fm_up_c1:
                fotmob_imgs = st.file_uploader(
                    "FotMob 선수 시즌 스탯 스샷 업로드 (길면 2~3장 동시 업로드 가능 · 영어/한글 모두 인식)",
                    type=["png", "jpg", "jpeg", "webp"],
                    accept_multiple_files=True,
                    key=f"fotmob_ocr_uploader_{k_id}"
                )
            with fm_up_c2:
                st.write("")
                st.write("")
                if st.button("⚡ FotMob 스샷 읽고 스탯 자동 채우기", type="primary", use_container_width=True, disabled=not fotmob_imgs, key=f"fotmob_ocr_btn_{k_id}"):
                    img_payload_list = [(f.getvalue(), f.type) for f in fotmob_imgs]
                    is_gk_hint = "GK" in main_position
                    with st.spinner(f"AI({active_gemini_model or '자동 탐색'})가 FotMob 스샷 {len(img_payload_list)}장을 번역·판독 중입니다..."):
                        fm_data, used_m_fm, err_fm = gemini_extract_fotmob_stats_from_images(
                            st.session_state["gemini_api_key_val"], img_payload_list, is_gk=is_gk_hint, preferred_model=active_gemini_model
                        )
                        if err_fm:
                            st.error(f"⚠️ 스샷 인식 실패: {err_fm}")
                        elif fm_data:
                            int_bounds_fm = {
                                "matches": ("f_matches", 1, 70),
                                "starts": ("f_starts", 0, 70),
                                "mins": ("f_mins", 90, 5500),
                                "goals": ("f_goals", 0, 80),
                                "shots": ("f_shots", 0, 350),
                                "sot": ("f_sot", 0, 200),
                                "pk": ("f_pk", 0, 30),
                                "assists": ("f_assists", 0, 60),
                                "chances": ("f_chances", 0, 250),
                                "big_chances": ("f_big_chances", 0, 80),
                                "dribbles": ("f_dribbles", 0, 250),
                                "touches_box": ("f_touches_box", 0, 600),
                                "tackles": ("f_tackles", 0, 1500),
                                "gk_saves": ("f_gk_saves", 0, 300),
                                "gk_conceded": ("f_gk_conceded", 0, 150),
                                "gk_cs": ("f_gk_cs", 0, 45),
                                "gk_errors": ("f_gk_errors", 0, 20),
                                "gk_claims": ("f_gk_claims", 0, 120)
                            }
                            flt_bounds_fm = {
                                "rating": ("f_rating", 5.0, 10.0),
                                "xg": ("f_xg", 0.0, 80.0),
                                "xa": ("f_xa", 0.0, 60.0),
                                "pass_pct": ("f_pass_pct", 30.0, 100.0),
                                "duels_pct": ("f_duels_pct", 20.0, 100.0),
                                "aerial_pct": ("f_aerial_pct", 20.0, 100.0),
                                "gk_prevented": ("f_gk_prevented", -30.0, 40.0)
                            }
                            updated_cnt = 0
                            for k_src, (k_dst, lo, hi) in int_bounds_fm.items():
                                if fm_data.get(k_src) is not None:
                                    try:
                                        st.session_state[k_dst] = max(lo, min(hi, int(float(fm_data[k_src]))))
                                        updated_cnt += 1
                                    except Exception:
                                        pass
                            for k_src, (k_dst, lo, hi) in flt_bounds_fm.items():
                                if fm_data.get(k_src) is not None:
                                    try:
                                        v_f = float(fm_data[k_src])
                                        if k_src == "rating" and v_f <= 0:
                                            continue
                                        st.session_state[k_dst] = round(max(lo, min(hi, v_f)), 2)
                                        updated_cnt += 1
                                    except Exception:
                                        pass

                            sum_txt = str(fm_data.get("summary", "")).strip()
                            st.session_state["last_fotmob_ocr_msg"] = f"✅ FotMob 스샷 {len(img_payload_list)}장 인식 완료 ({used_m_fm} · {updated_cnt}개 항목 자동 입력)! {sum_txt}"
                            st.session_state["form_key_id"] += 1
                            st.rerun()
                        else:
                            st.warning("⚠️ 스샷에서 스탯을 읽지 못했습니다. 숫자가 잘 보이는지 확인해 주세요.")

    winter_data_source = st.radio(
        "📋 데이터 입력 기준 모드 선택",
        [
            "☀️ 직전 풀 시즌 스탯 (여름 이적 표준 / 1년 전체)",
            "❄️ 이번 시즌 전반기 스탯 (겨울 이적 표준, 8월~1월)",
            "⚠️ 직전 풀 시즌 스탯 (겨울 이적생 중 전반기 300~400분 미만 결장/부상 시)"
        ],
        index=1 if is_winter else 0, horizontal=True, key=f"global_data_source_radio_{k_id}"
    )
    is_winter_mode = "겨울" in winter_data_source

    role_options = [
        "🔥 1티어 핵심 주전 (메인 스타터)",
        "⭐ 2티어 일반 주전 (로테이션 핵심)",
        "⚖️ 3티어 스쿼드 뎁스 / 로테이션 (백업)",
        "🌱 4티어 유망주 / 컵대회 자원 (신예)",
        "✏️ 직접 분 단위로 입력하기"
    ]
    selected_role = st.selectbox("선수의 팀 내 예상 위상 (역할군 선택)", role_options, index=0, key=f"role_selector_{k_id}")

    state_mins_key = f"target_mins_state_{k_id}"
    last_mode_key = f"last_mode_state_{k_id}"
    current_mode_sig = f"{is_winter_mode}_{selected_role}"
    if last_mode_key not in st.session_state or st.session_state[last_mode_key] != current_mode_sig:
        st.session_state[last_mode_key] = current_mode_sig
        if "1티어" in selected_role: st.session_state[state_mins_key] = 1440 if is_winter_mode else 3000
        elif "2티어" in selected_role: st.session_state[state_mins_key] = 1200 if is_winter_mode else 2500
        elif "3티어" in selected_role: st.session_state[state_mins_key] = 900 if is_winter_mode else 1800
        elif "4티어" in selected_role: st.session_state[state_mins_key] = 400 if is_winter_mode else 800

    f_c1, f_c2, f_c3, f_c4 = st.columns(4)
    with f_c1: f_pos = st.selectbox("선수 포지션 분류", ["⚽ 필드 플레이어 (공격수/미드필더/수비수)", "🧤 골키퍼 (Goalkeeper)"], index=1 if "GK" in main_position else 0, key=f"f_tab_pos_{k_id}")
    with f_c2: f_from_l = st.selectbox("원소속 리그 (기록 기준)", list(LEAGUE_WEIGHTS.keys()), index=list(LEAGUE_WEIGHTS.keys()).index(selling_league) if selling_league in LEAGUE_WEIGHTS else 0, key=f"f_tab_from_l_{k_id}")
    with f_c3: f_to_l = st.selectbox("이적할 리그", list(LEAGUE_WEIGHTS.keys()), index=list(LEAGUE_WEIGHTS.keys()).index(in_to_league_choice) if in_to_league_choice in LEAGUE_WEIGHTS else 0, key=f"f_tab_to_l_{k_id}")
    with f_c4:
        default_input_val = st.session_state.get(state_mins_key, 1440 if is_winter_mode else 3000)
        f_target_mins = st.number_input("이적 팀 예상 출전 시간(분)", min_value=90, max_value=4500, value=max(90, min(4500, int(default_input_val))), step=90, key=state_mins_key)

    raw_l_factor = LEAGUE_WEIGHTS[f_from_l] / LEAGUE_WEIGHTS[f_to_l]
    if LEAGUE_WEIGHTS[f_to_l] > LEAGUE_WEIGHTS[f_from_l]:
        adapt_penalty = max(0.80, 1.0 - ((LEAGUE_WEIGHTS[f_to_l] - LEAGUE_WEIGHTS[f_from_l]) * 0.45))
        adapt_desc = "상위 리그 스텝업 적응 과정 반영"
    else:
        adapt_penalty = 1.00
        adapt_desc = "동급/하위 리그 이적 (즉시 전력감)"
    final_l_factor = raw_l_factor * adapt_penalty

    st.divider()
    b1, b2, b3, b4 = st.columns(4)
    with b1: in_matches = st.number_input("출전 경기 (Matches)", 1, 70, value=max(1, min(int(st.session_state["f_matches"]), 70)), key=f"in_matches_box_{k_id}")
    with b2: in_starts = st.number_input("선발 출전 (Starts)", 0, 70, value=max(0, min(int(st.session_state["f_starts"]), 70)), key=f"in_starts_box_{k_id}")
    with b3: in_mins = st.number_input("출전 시간 (Minutes)", 90, 5500, value=max(90, min(int(st.session_state["f_mins"]), 5500)), key=f"in_mins_box_{k_id}")
    with b4: in_rating = st.number_input("FotMob 평균 평점", 5.0, 10.0, value=max(5.0, min(10.0, float(st.session_state["f_rating"]))), step=0.01, key=f"in_rating_box_{k_id}")

    st.session_state["f_mins"] = in_mins
    st.session_state["f_rating"] = in_rating
    st.session_state["f_matches"] = in_matches
    st.session_state["f_starts"] = in_starts

    base_p90 = in_mins / 90.0 if in_mins > 0 else 1.0
    target_p90 = f_target_mins / 90.0

    if "골키퍼" not in f_pos:
        s1, s2, s3, s4, s5 = st.columns(5)
        with s1: in_goals = st.number_input("득점 (Goals)", 0, 80, value=max(0, min(int(st.session_state["f_goals"]), 80)), key=f"in_goals_box_{k_id}")
        with s2: in_xg = st.number_input("기대 득점 (xG)", 0.0, 80.0, value=max(0.0, min(float(st.session_state["f_xg"]), 80.0)), step=0.01, key=f"in_xg_box_{k_id}")
        with s3: in_shots = st.number_input("총 슈팅 (Shots)", 0, 350, value=max(0, min(int(st.session_state["f_shots"]), 350)), key=f"in_shots_box_{k_id}")
        with s4: in_sot = st.number_input("유효 슈팅 (On Target)", 0, 200, value=max(0, min(int(st.session_state["f_sot"]), 200)), key=f"in_sot_box_{k_id}")
        with s5: in_pk_goals = st.number_input("PK 득점 (Penalty)", 0, 30, value=max(0, min(int(st.session_state.get("f_pk", 0)), 30)), key=f"in_pk_box_{k_id}")

        st.session_state["f_goals"], st.session_state["f_xg"], st.session_state["f_shots"], st.session_state["f_sot"], st.session_state["f_pk"] = in_goals, in_xg, in_shots, in_sot, in_pk_goals

        p1, p2, p3, p4, p5 = st.columns(5)
        with p1: in_assists = st.number_input("도움 (Assists)", 0, 60, value=max(0, min(int(st.session_state["f_assists"]), 60)), key=f"in_assists_box_{k_id}")
        with p2: in_xa = st.number_input("기대 도움 (xA)", 0.0, 60.0, value=max(0.0, min(float(st.session_state["f_xa"]), 60.0)), step=0.01, key=f"in_xa_box_{k_id}")
        with p3: in_chances = st.number_input("기회 창출 (Chances)", 0, 250, value=max(0, min(int(st.session_state["f_chances"]), 250)), key=f"in_chances_box_{k_id}")
        with p4: in_big_chances = st.number_input("빅 찬스 메이킹", 0, 80, value=max(0, min(int(st.session_state.get("f_big_chances", 2)), 80)), key=f"in_bc_box_{k_id}")
        with p5: in_pass_pct = st.number_input("패스 성공률 (%)", 30.0, 100.0, value=max(30.0, min(100.0, float(st.session_state.get("f_pass_pct", 88.2)))), step=0.1, key=f"in_pass_pct_box_{k_id}")

        st.session_state["f_assists"], st.session_state["f_xa"], st.session_state["f_chances"], st.session_state["f_big_chances"], st.session_state["f_pass_pct"] = in_assists, in_xa, in_chances, in_big_chances, in_pass_pct

        d1, d2, d3, d4, d5 = st.columns(5)
        with d1: in_dribbles = st.number_input("성공한 드리블", 0, 250, value=max(0, min(int(st.session_state["f_dribbles"]), 250)), key=f"in_dribbles_box_{k_id}")
        with d2: in_touches_box = st.number_input("박스 안 터치", 0, 600, value=max(0, min(int(st.session_state["f_touches_box"]), 600)), key=f"in_touches_box_{k_id}")
        with d3: in_duels_pct = st.number_input("지상 경합 승률 (%)", 20.0, 100.0, value=max(20.0, min(100.0, float(st.session_state.get("f_duels_pct", 62.4)))), step=0.1, key=f"in_duels_box_{k_id}")
        with d4: in_aerial_pct = st.number_input("공중볼 승률 (%)", 20.0, 100.0, value=max(20.0, min(100.0, float(st.session_state.get("f_aerial_pct", 65.8)))), step=0.1, key=f"in_aerial_box_{k_id}")
        with d5: in_tackles = st.number_input("태클 성공 / 수비적 행동", 0, 1500, value=max(0, min(int(st.session_state["f_tackles"]), 1500)), key=f"in_tackles_box_{k_id}")

        st.session_state["f_dribbles"], st.session_state["f_touches_box"], st.session_state["f_tackles"], st.session_state["f_duels_pct"], st.session_state["f_aerial_pct"] = in_dribbles, in_touches_box, in_tackles, in_duels_pct, in_aerial_pct
    else:
        gk1, gk2, gk3, gk4, gk5, gk6 = st.columns(6)
        with gk1: in_gk_saves = st.number_input("선방", 0, 300, value=max(0, min(int(st.session_state["f_gk_saves"]), 300)), key=f"in_gk_saves_box_{k_id}")
        with gk2: in_gk_conceded = st.number_input("실점 수", 0, 150, value=max(0, min(int(st.session_state["f_gk_conceded"]), 150)), key=f"in_gk_conceded_box_{k_id}")
        with gk3: in_gk_prevented = st.number_input("득점 차단", -30.0, 40.0, value=max(-30.0, min(40.0, float(st.session_state["f_gk_prevented"]))), step=0.01, key=f"in_gk_prevented_box_{k_id}")
        with gk4: in_gk_cs = st.number_input("클린 시트", 0, 45, value=max(0, min(int(st.session_state["f_gk_cs"]), 45)), key=f"in_gk_cs_box_{k_id}")
        with gk5: in_gk_errors = st.number_input("골 실수", 0, 20, value=max(0, min(int(st.session_state["f_gk_errors"]), 20)), key=f"in_gk_errors_box_{k_id}")
        with gk6: in_gk_claims = st.number_input("공중볼 잡기", 0, 120, value=max(0, min(int(st.session_state["f_gk_claims"]), 120)), key=f"in_gk_claims_box_{k_id}")

        st.session_state["f_gk_saves"], st.session_state["f_gk_conceded"], st.session_state["f_gk_prevented"], st.session_state["f_gk_cs"], st.session_state["f_gk_errors"], st.session_state["f_gk_claims"] = in_gk_saves, in_gk_conceded, in_gk_prevented, in_gk_cs, in_gk_errors, in_gk_claims
        in_goals = in_shots = in_sot = in_assists = in_chances = in_dribbles = in_touches_box = in_tackles = 0
        in_xg = in_xa = 0.0

    st.divider()

    if "골키퍼" not in f_pos:
        p90_xg = (in_xg / base_p90) * final_l_factor
        p90_xa = (in_xa / base_p90) * final_l_factor
        p90_shots = (in_shots / base_p90) * final_l_factor
        p90_sot = (in_sot / base_p90) * final_l_factor
        p90_chances = (in_chances / base_p90) * final_l_factor
        p90_dribbles = (in_dribbles / base_p90) * final_l_factor
        p90_box_touches = (in_touches_box / base_p90) * final_l_factor
        p90_tackles = (in_tackles / base_p90) * (1.0 / raw_l_factor)

        eff_in_tkl_p90 = normalize_tackle_input(in_tackles) / base_p90
        eff_proj_tkl_p90 = eff_in_tkl_p90 * (1.0 / raw_l_factor)

        finishing_ratio = in_goals / in_xg if in_xg > 0 else 1.0
        proj_goals = round(p90_xg * target_p90 * finishing_ratio, 1)
        proj_xg = round(p90_xg * target_p90, 2)
        proj_assists = round(p90_xa * target_p90, 1)
        proj_xa = round(p90_xa * target_p90, 2)
        proj_shots = round(p90_shots * target_p90, 0)
        proj_sot = round(p90_sot * target_p90, 0)
        proj_chances = round(p90_chances * target_p90, 0)
        proj_dribbles = round(p90_dribbles * target_p90, 0)
        proj_box_touches = round(p90_box_touches * target_p90, 0)
        proj_tackles = round(p90_tackles * target_p90, 0)
        proj_rating = round(max(6.0, in_rating - (1.0 - final_l_factor) * 0.9), 2)

        season_type_desc = "후반기 잔여 시즌(약 16~19경기)" if is_winter_mode else "1시즌 풀 타임"

        def make_comp_bar_row(label, prev_v, proj_v, max_v, unit=""):
            s_max = max(float(max_v), float(prev_v) * 1.15, float(proj_v) * 1.15, 1.0)
            w1 = min(100, int((prev_v / s_max) * 100)) if s_max > 0 else 10
            w2 = min(100, int((proj_v / s_max) * 100)) if s_max > 0 else 10
            return f"""
            <div style="margin-bottom:11px;">
                <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;">
                    <span style="color:#E2E8F0; font-weight:700;">{label}</span>
                    <span><span style="color:#94A3B8;">직전 {prev_v}{unit}</span> &nbsp;➔&nbsp; <b style="color:#38BDF8;">예측 {proj_v}{unit}</b></span>
                </div>
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                    <div style="background:#090D16; height:9px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w1}%; background:linear-gradient(90deg, #475569, #94A3B8); height:100%;"></div></div>
                    <div style="background:#090D16; height:9px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w2}%; background:linear-gradient(90deg, #0284C7, #38BDF8); height:100%;"></div></div>
                </div>
            </div>
            """

        tab2_rad_cats = ['예상 평점', '득점력(xG)', '기회창출(xA)', '슈팅 볼륨', '돌파/박스터치', '수비/경합']
        t2_prev_rad = [int(min(98, max(50, (in_rating - 6.0) * 22 + 52))), int(min(98, max(45, (in_xg / base_p90) * 115 + 45))), int(min(98, max(45, (in_xa / base_p90) * 140 + 45))), int(min(98, max(45, (in_shots / base_p90) * 22 + 40))), int(min(98, max(45, ((in_dribbles + in_touches_box * 0.3) / base_p90) * 18 + 45))), int(min(98, max(45, eff_in_tkl_p90 * 25 + 48)))]
        t2_proj_rad = [int(min(98, max(50, (proj_rating - 6.0) * 22 + 52))), int(min(98, max(45, p90_xg * 115 + 45))), int(min(98, max(45, p90_xa * 140 + 45))), int(min(98, max(45, p90_shots * 22 + 40))), int(min(98, max(45, (p90_dribbles + p90_box_touches * 0.3) * 18 + 45))), int(min(98, max(45, eff_proj_tkl_p90 * 25 + 48)))]
        svg_t2_radar = build_svg_radar(tab2_rad_cats, t2_proj_rad, color_a="#38BDF8", values_b=t2_prev_rad, color_b="#64748B", size=310)
        donut_t2_rat = build_svg_donut_ring(proj_rating, 10.0, "#38BDF8", "예상 FotMob 평점", size=105)
        tkl_row_label = "수비적 행동 (Defensive Actions)" if in_tackles > 120 else "태클 성공 (Tackles Won)"

        tab2_board_html = f"""
        <div class="glass-panel" style="padding:16px 20px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
            <div style="display:flex; align-items:center;">
                {hero_club_emblem_html}
                <div>
                    <div style="font-size:11px; font-weight:800; color:#38BDF8; letter-spacing:1px;">FOTMOB FIRST-SEASON STATISTICAL PROJECTION</div>
                    <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:2px;">📱 {display_name} · 이적 첫 시즌 성적 예측 리포트</div>
                    <div style="font-size:13px; color:#94A3B8; margin-top:4px;">{route_with_logos_html} &nbsp;|&nbsp; 예상 출전: <b>{f_target_mins:,}분 (약 {target_p90:.0f}경기)</b></div>
                </div>
            </div>
            <div>{donut_t2_rat}</div>
        </div>
        <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; margin-bottom:16px;">
            <div class="kpi-card" style="border-top:3px solid #10B981;"><div style="font-size:11px; color:#94A3B8;">예상 득점 (기대득점)</div><div style="font-size:22px; font-weight:900; color:#10B981; margin-top:4px;">{proj_goals:.1f} 골</div><div style="font-size:11px; color:#64748B;">xG {proj_xg:.2f} (직전 {in_goals}골)</div></div>
            <div class="kpi-card" style="border-top:3px solid #A855F7;"><div style="font-size:11px; color:#94A3B8;">예상 도움 (기대도움)</div><div style="font-size:22px; font-weight:900; color:#C084FC; margin-top:4px;">{proj_assists:.1f} 도움</div><div style="font-size:11px; color:#64748B;">xA {proj_xa:.2f} (직전 {in_assists}도움)</div></div>
            <div class="kpi-card" style="border-top:3px solid #F59E0B;"><div style="font-size:11px; color:#94A3B8;">예상 총 공격포인트</div><div style="font-size:22px; font-weight:900; color:#FBBF24; margin-top:4px;">{proj_goals + proj_assists:.1f} P</div><div style="font-size:11px; color:#64748B;">직전 시즌 {in_goals + in_assists} P</div></div>
            <div class="kpi-card" style="border-top:3px solid #EC4899;"><div style="font-size:11px; color:#94A3B8;">예상 슈팅 (유효슈팅)</div><div style="font-size:22px; font-weight:900; color:#F472B6; margin-top:4px;">{int(proj_shots)} 회</div><div style="font-size:11px; color:#64748B;">유효 슈팅 {int(proj_sot)}회</div></div>
        </div>
        <div style="display:grid; grid-template-columns: 0.95fr 1.15fr; gap:14px; align-items:stretch;">
            <div class="glass-panel" style="padding:14px; text-align:center; display:flex; flex-direction:column; justify-content:center;">
                <div style="font-size:13px; font-weight:900; color:#38BDF8; margin-bottom:4px;">💠 첫 시즌 예측(청색) vs 직전 시즌(회색)</div>
                {svg_t2_radar}
            </div>
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:13px; font-weight:900; color:#10B981; margin-bottom:12px;">📊 핵심 스탯 직전 기록(좌) vs 첫 시즌 예측(우)</div>
                {make_comp_bar_row("득점 (Goals)", in_goals, proj_goals, 30, "골")}
                {make_comp_bar_row("기대 득점 (xG)", round(in_xg,1), round(proj_xg,1), 30, "")}
                {make_comp_bar_row("도움 (Assists)", in_assists, proj_assists, 20, "도움")}
                {make_comp_bar_row("총 슈팅 / 유효 슈팅", in_shots, int(proj_shots), 120, "회")}
                {make_comp_bar_row("기회 창출 (Chances)", in_chances, int(proj_chances), 90, "회")}
                {make_comp_bar_row("박스 안 터치 (Box Touches)", in_touches_box, int(proj_box_touches), 200, "회")}
                {make_comp_bar_row(tkl_row_label, in_tackles, int(proj_tackles), 90, "회")}
            </div>
        </div>
        """
        render_copyable_infographic(tab2_board_html, filename=f"projection_{display_name}", height=780)
    else:
        proj_gk_saves = round((in_gk_saves / base_p90) * target_p90 * (1.0 / raw_l_factor), 0)
        proj_gk_conceded = round((in_gk_conceded / base_p90) * target_p90 * (1.0 / final_l_factor), 0)
        proj_gk_prevented = round((in_gk_prevented / base_p90) * target_p90 * final_l_factor, 2)
        proj_gk_cs = round((in_gk_cs / base_p90) * target_p90 * final_l_factor, 0)
        proj_rating = round(max(6.0, in_rating - (1.0 - final_l_factor) * 0.9), 2)
        season_type_desc = "후반기 잔여 시즌" if is_winter_mode else "1시즌 풀 타임"

        gk_board_html = f"""
        <div class="glass-panel" style="padding:16px 20px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center;">
            <div style="font-size:22px; font-weight:900; color:#FFFFFF;">🧤 {display_name} · 골키퍼 첫 시즌 성적 예측 ({season_type_desc})</div>
            <div style="font-size:13px; color:#34D399; font-weight:700;">{route_with_logos_html} | 예상 {f_target_mins:,}분</div>
        </div>
        <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:10px; text-align:center;">
            <div class="kpi-card" style="border-top:3px solid #38BDF8;"><div style="font-size:11px; color:#94A3B8;">예상 평점</div><div style="font-size:22px; font-weight:900; color:#38BDF8; margin-top:4px;">★ {proj_rating:.2f}</div><div style="font-size:11px; color:#64748B;">직전 ★{in_rating:.2f}</div></div>
            <div class="kpi-card" style="border-top:3px solid #10B981;"><div style="font-size:11px; color:#94A3B8;">예상 클린시트</div><div style="font-size:22px; font-weight:900; color:#10B981; margin-top:4px;">{int(proj_gk_cs)} 경기</div><div style="font-size:11px; color:#64748B;">직전 {in_gk_cs}경기</div></div>
            <div class="kpi-card" style="border-top:3px solid #A855F7;"><div style="font-size:11px; color:#94A3B8;">예상 득점차단</div><div style="font-size:22px; font-weight:900; color:#C084FC; margin-top:4px;">{proj_gk_prevented:+.2f}</div><div style="font-size:11px; color:#64748B;">직전 {in_gk_prevented:+.2f}</div></div>
            <div class="kpi-card" style="border-top:3px solid #F59E0B;"><div style="font-size:11px; color:#94A3B8;">예상 선방</div><div style="font-size:22px; font-weight:900; color:#FBBF24; margin-top:4px;">{int(proj_gk_saves)} 회</div><div style="font-size:11px; color:#64748B;">직전 {in_gk_saves}회</div></div>
            <div class="kpi-card" style="border-top:3px solid #EF4444;"><div style="font-size:11px; color:#94A3B8;">예상 실점</div><div style="font-size:22px; font-weight:900; color:#F87171; margin-top:4px;">{int(proj_gk_conceded)} 실점</div><div style="font-size:11px; color:#64748B;">직전 {in_gk_conceded}실점</div></div>
        </div>
        """
        render_copyable_infographic(gk_board_html, filename=f"gk_projection_{display_name}", height=360)
        # ==============================================================================
# [PART 2-B] TAB 3 (유사 사례 Comps) · TAB 4 (사후 검증)
# ==============================================================================

# ================= TAB 3: 과거 유사 이적 사례 비교 (m + 억·만 동시 표기 탑재) =================
with tab3:
    st.subheader("🔍 과거 유사 이적 사례 검색 및 벤치마크 비교 (Comps TOP 5 & 10 · 하이엔드 인포그래픽)")

    c_in1, c_in2, c_in3, c_in4, c_in5 = st.columns(5)
    with c_in1: target_fee = st.number_input("비교 기준 이적료 (만 €)", min_value=0, value=int(calc_actual_fee) if calc_actual_fee > 0 else 5000, step=100, key=f"comps_fee_{k_id}")
    with c_in2: target_score = st.number_input("비교 기준 이적 평점", min_value=1.00, max_value=10.00, value=float(final_deal_score) if final_deal_score > 0 else 7.50, step=0.1, key=f"comps_score_{k_id}")
    with c_in3: target_overpay = st.number_input("비교 기준 평가율 (%)", min_value=-100.0, max_value=200.0, value=float(overpay_pct), step=1.0, key=f"comps_overpay_{k_id}")
    with c_in4: pos_filter = st.selectbox("포지션 필터", ["전체 포지션", "스트라이커 (ST/CF)", "윙어/공미 (WG/CAM)", "미드필더 (CM/CDM)", "수비수 (CB/FB/WB)", "골키퍼 (GK)"], index=0, key=f"comps_pos_filter_{k_id}")
    with c_in5: league_filter = st.selectbox("원소속 리그 필터", ["전체 리그"] + list(LEAGUE_WEIGHTS.keys()), index=0, key=f"comps_league_filter_{k_id}")

    st.markdown("---")
    if history_df.empty or "선수명" not in history_df.columns:
        st.info("💡 아직 구글 시트에 누적된 과거 이적 데이터가 없습니다.")
    else:
        valid_rows = []
        for idx, row in history_df.iterrows():
            try:
                rd_c = row.to_dict()
                p_name = str(row.get("선수명", f"선수 {idx+1}"))
                p_fee = float(row.get("실제이적료(만€)", 0))
                p_fair = float(row.get("산출적정가(만€)", 0))
                p_pos = str(row.get("포지션", "기타"))
                p_league = str(row.get("원소속리그", "기타"))
                p_season = str(row.get("이적시즌", "26/27"))
                p_score = float(row.get("이적평점", 7.50))
                p_age_c = int(find_val(rd_c, ["나이"], 25))
                p_rat_c = float(find_val(rd_c, ["이전_FotMob평점", "직전_평점", "이전평점", "FotMob평점"], 7.10))
                p_from_t = str(row.get("원소속팀명", "")).strip()
                p_to_t = str(row.get("이적팀명", "")).strip()
                p_notes_raw = str(row.get("스카우팅메모", ""))
                saved_fl, saved_tl = extract_logos_from_notes(p_notes_raw)
                p_overpay = ((p_fee - p_fair) / p_fair * 100) if p_fair > 0 else 0.0

                if pos_filter != "전체 포지션":
                    pos_match_map = {
                        "스트라이커 (ST/CF)": ["스트라이커", "센터포워드", "ST", "CF"],
                        "윙어/공미 (WG/CAM)": ["윙어", "공격형", "WG", "CAM"],
                        "미드필더 (CM/CDM)": ["중앙", "수비형", "미드필더", "CM", "CDM"],
                        "수비수 (CB/FB/WB)": ["센터백", "풀백", "윙백", "수비", "CB", "RB", "LB", "WB"],
                        "골키퍼 (GK)": ["골키퍼", "GK"]
                    }
                    if not any(kw in p_pos for kw in pos_match_map.get(pos_filter, [])): continue

                if league_filter != "전체 리그" and league_filter.split(" (")[0] not in p_league: continue

                fee_diff_norm = abs(p_fee - target_fee) / (max(target_fee, 1000) * 1.5)
                score_diff_norm = abs(p_score - target_score) / 5.0
                overpay_diff_norm = abs(p_overpay - target_overpay) / 50.0
                target_l_w = LEAGUE_WEIGHTS.get(selling_league, 1.0)
                row_l_w = next((l_v for l_k, l_v in LEAGUE_WEIGHTS.items() if p_league in l_k), 0.80)
                league_diff_norm = abs(target_l_w - row_l_w) / 0.70

                total_dist = (fee_diff_norm * 0.30) + (score_diff_norm * 0.25) + (overpay_diff_norm * 0.25) + (league_diff_norm * 0.20)
                sim_pct = max(0.0, round((1.0 - total_dist) * 100, 1))

                valid_rows.append({
                    "시즌": p_season, "선수명": p_name, "나이": p_age_c, "포지션": p_pos,
                    "원소속팀": p_from_t, "이적팀": p_to_t, "원소속리그": p_league,
                    "실제이적료(만€)": p_fee, "산출적정가(만€)": p_fair, "평가율(%)": round(p_overpay, 1),
                    "이적평점": round(p_score, 2), "직전평점": round(p_rat_c, 2), "유사도(%)": sim_pct,
                    "_from_logo": saved_fl, "_to_logo": saved_tl, "_lw": row_l_w,
                    "스카우팅메모": clean_notes_display(p_notes_raw)
                })
            except Exception: continue

        if valid_rows:
            match_df = pd.DataFrame(valid_rows).sort_values(by="유사도(%)", ascending=False).head(10)
            top5_df = match_df.head(5).reset_index(drop=True)

            top1_row = top5_df.iloc[0]
            avg_sim_top5 = round(top5_df["유사도(%)"].mean(), 1)
            avg_fee_top5 = round(top5_df["실제이적료(만€)"].mean(), 0)
            avg_score_top5 = round(top5_df["이적평점"].mean(), 2)

            donut_t3_score = build_svg_donut_ring(target_score, 10.0, "#38BDF8", "기준 거래평점", size=105)
            donut_t3_sim = build_svg_donut_ring(avg_sim_top5, 100.0, "#10B981", "TOP5 평균일치도", size=105)

            comp_rad_cats = ['거래 평점', '이적료 스케일', '적정가 가치', '가성비 지수', '직전 FotMob', '리그 경쟁력']
            curr_rad_vals = [
                int(min(98, max(45, target_score * 10))),
                int(min(98, max(45, target_fee / 130 + 42))),
                int(min(98, max(45, fair_value / 130 + 42))),
                int(min(98, max(45, 78 - target_overpay * 0.7))),
                int(min(98, max(50, (cur_rating - 6.0) * 22 + 52))),
                to_public_index(raw_stat_league_w, 0.45, 1.00)
            ]
            top1_rad_vals = [
                int(min(98, max(45, float(top1_row["이적평점"]) * 10))),
                int(min(98, max(45, float(top1_row["실제이적료(만€)"]) / 130 + 42))),
                int(min(98, max(45, float(top1_row["산출적정가(만€)"]) / 130 + 42))),
                int(min(98, max(45, 78 - float(top1_row["평가율(%)"]) * 0.7))),
                int(min(98, max(50, (float(top1_row["직전평점"]) - 6.0) * 22 + 52))),
                to_public_index(float(top1_row["_lw"]), 0.45, 1.00)
            ]
            svg_t3_radar = build_svg_radar(comp_rad_cats, curr_rad_vals, color_a="#38BDF8", values_b=top1_rad_vals, color_b="#F97316", size=315)

            def render_comp_card_html(rank_num, r_c):
                sim_v = float(r_c["유사도(%)"])
                f_team_c = r_c["원소속팀"] if r_c["원소속팀"] else r_c["원소속리그"]
                t_team_c = r_c["이적팀"] if r_c["이적팀"] else "영입구단"
                fl_b64 = resolve_club_logo(r_c["원소속팀"], r_c["_from_logo"])
                tl_b64 = resolve_club_logo(r_c["이적팀"], r_c["_to_logo"])
                fl_img = f"<img src='{fl_b64}' style='width:18px; height:18px; object-fit:contain; vertical-align:middle; margin-right:4px;'/>" if fl_b64 else "🏟️ "
                tl_img = f"<img src='{tl_b64}' style='width:20px; height:20px; object-fit:contain; vertical-align:middle; margin-right:4px;'/>" if tl_b64 else "🛡️ "
                main_emblem_c = tl_b64 if tl_b64 else fl_b64
                emblem_box = (
                    f"<div style='width:46px; height:46px; border-radius:12px; background:#090D16; border:1.5px solid #38BDF8; display:flex; align-items:center; justify-content:center; padding:5px; margin-right:10px; flex-shrink:0;'>"
                    f"<img src='{main_emblem_c}' style='width:100%; height:100%; object-fit:contain;'/></div>"
                    if main_emblem_c else
                    f"<div style='width:44px; height:44px; border-radius:12px; background:#090D16; border:1.5px solid #334155; display:flex; align-items:center; justify-content:center; font-size:16px; font-weight:900; color:#38BDF8; margin-right:10px; flex-shrink:0;'>#{rank_num}</div>"
                )
                fee_c = float(r_c["실제이적료(만€)"])
                fair_c = float(r_c["산출적정가(만€)"])
                ov_c = float(r_c["평가율(%)"])
                sc_c = float(r_c["이적평점"])
                ref_m = max(fee_c, fair_c, target_fee, 1500.0) * 1.15
                w_fc = min(100, int(fee_c / ref_m * 100))
                w_frc = min(100, int(fair_c / ref_m * 100))
                ov_col = "#FB7185" if ov_c > 5 else "#34D399"
                rank_col = "#FBBF24" if rank_num == 1 else "#38BDF8"

                return f"""
                <div class="glass-panel" style="padding:14px 16px; border-top:3px solid {rank_col};">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <div style="display:flex; align-items:center;">
                            {emblem_box}
                            <div>
                                <div style="font-size:15.5px; font-weight:900; color:#FFFFFF;"><span style="color:{rank_col};">#{rank_num}.</span> {r_c['선수명']} <span style="font-size:11.5px; color:#94A3B8;">(만 {r_c['나이']}세 · {r_c['시즌']})</span></div>
                                <div style="font-size:11.5px; color:#CBD5E1; margin-top:2px;">{fl_img}<b>{f_team_c}</b> ➔ {tl_img}<b style="color:#7DD3FC;">{t_team_c}</b> · {r_c['포지션']}</div>
                            </div>
                        </div>
                        <div style="text-align:right;">
                            <span style="background:rgba(16,185,129,0.18); border:1px solid #10B981; color:#34D399; font-weight:900; padding:4px 10px; border-radius:20px; font-size:12px;">일치도 {sim_v:.1f}%</span>
                            <div style="font-size:12.5px; font-weight:900; color:#FBBF24; margin-top:4px;">★ {sc_c:.2f} <span style="font-size:11px; color:#94A3B8;">(직전 ★{r_c['직전평점']:.2f})</span></div>
                        </div>
                    </div>
                    <div style="background:#090D16; padding:9px 12px; border-radius:10px; border:1px solid #1E293B;">
                        <div style="display:flex; justify-content:space-between; font-size:11px; margin-bottom:4px;">
                            <span style="color:#94A3B8;">적정 <b style="color:#10B981;">{fmt_tm_kor(fair_c)}</b></span>
                            <span style="color:#E2E8F0;">실제 <b style="color:#38BDF8;">{fmt_tm_kor(fee_c)}</b> <span style="color:{ov_col}; font-weight:800;">({ov_c:+.1f}%)</span></span>
                        </div>
                        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                            <div style="background:#1E293B; height:7px; border-radius:4px; overflow:hidden;"><div style="width:{w_frc}%; background:linear-gradient(90deg, #059669, #34D399); height:100%;"></div></div>
                            <div style="background:#1E293B; height:7px; border-radius:4px; overflow:hidden;"><div style="width:{w_fc}%; background:linear-gradient(90deg, #0284C7, #38BDF8); height:100%;"></div></div>
                        </div>
                    </div>
                </div>
                """

            top2_right_html = render_comp_card_html(1, top5_df.iloc[0])
            if len(top5_df) >= 2:
                top2_right_html += "<div style='height:10px;'></div>" + render_comp_card_html(2, top5_df.iloc[1])

            bottom_cards_html = ""
            if len(top5_df) >= 3:
                cols_cnt = len(top5_df) - 2
                cards_inner = "".join([render_comp_card_html(idx_b + 3, top5_df.iloc[idx_b + 2]) for idx_b in range(cols_cnt)])
                bottom_cards_html = f"<div style='display:grid; grid-template-columns:repeat({cols_cnt}, 1fr); gap:12px; margin-top:14px;'>{cards_inner}</div>"

            tab3_board_html = f"""
            <div class="glass-panel" style="padding:16px 20px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
                <div style="display:flex; align-items:center;">
                    {hero_club_emblem_html}
                    <div>
                        <div style="font-size:11px; font-weight:900; color:#38BDF8; letter-spacing:1px;">HISTORICAL TRANSFER COMPARABLES & BENCHMARK ANALYTICS</div>
                        <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:2px;">🔍 '{display_name}' 과거 유사 이적 사례 TOP {len(top5_df)} 비교 보드</div>
                        <div style="font-size:13px; color:#94A3B8; margin-top:4px;">{route_with_logos_html} &nbsp;|&nbsp; 기준액: <b style="color:#38BDF8;">{fmt_tm_kor(target_fee)}</b> ({target_overpay:+.1f}%)</div>
                    </div>
                </div>
                <div style="display:flex; gap:12px;">
                    <div>{donut_t3_score}</div>
                    <div>{donut_t3_sim}</div>
                </div>
            </div>

            <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; margin-bottom:16px;">
                <div class="kpi-card" style="border-top:3px solid #38BDF8;">
                    <div style="font-size:11px; color:#94A3B8;">비교 기준 이적료 (현재)</div>
                    <div style="font-size:19px; font-weight:900; color:#38BDF8; margin-top:4px;">{fmt_tm_kor(target_fee, multiline=True)}</div>
                    <div style="font-size:11px; color:#64748B;">적정가 {fmt_tm_kor(fair_value)}</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #F59E0B;">
                    <div style="font-size:11px; color:#94A3B8;">1순위 최유사 사례 (Best Match)</div>
                    <div style="font-size:20px; font-weight:900; color:#FBBF24; margin-top:4px;">{top1_row['선수명']}</div>
                    <div style="font-size:11px; color:#34D399; font-weight:700;">일치도 {top1_row['유사도(%)']:.1f}% · ★{top1_row['이적평점']:.2f}</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #10B981;">
                    <div style="font-size:11px; color:#94A3B8;">유사 TOP {len(top5_df)} 평균 이적료</div>
                    <div style="font-size:19px; font-weight:900; color:#10B981; margin-top:4px;">{fmt_tm_kor(avg_fee_top5, multiline=True)}</div>
                    <div style="font-size:11px; color:#64748B;">현재 대비 {fmt_tm_kor(target_fee - avg_fee_top5, signed=True)}</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #A855F7;">
                    <div style="font-size:11px; color:#94A3B8;">유사 TOP {len(top5_df)} 평균 평점</div>
                    <div style="font-size:21px; font-weight:900; color:#C084FC; margin-top:4px;">★ {avg_score_top5:.2f}</div>
                    <div style="font-size:11px; color:#64748B;">현재 평점 ★{target_score:.2f} ({target_score - avg_score_top5:+.2f})</div>
                </div>
            </div>

            <div style="display:grid; grid-template-columns: 0.95fr 1.15fr; gap:14px; align-items:stretch;">
                <div class="glass-panel" style="padding:14px; text-align:center; display:flex; flex-direction:column; justify-content:center;">
                    <div style="font-size:13px; font-weight:900; color:#38BDF8; margin-bottom:4px;">💠 현재 선수(청색) vs 1순위 '{top1_row['선수명']}'(주황)</div>
                    {svg_t3_radar}
                </div>
                <div style="display:flex; flex-direction:column; justify-content:space-between;">
                    {top2_right_html}
                </div>
            </div>
            {bottom_cards_html}
            """
            render_copyable_infographic(tab3_board_html, filename=f"comps_{display_name}", height=870 if len(top5_df) >= 3 else 690)

            st.markdown("##### 📋 과거 유사 이적 사례 TOP 10 상세 데이터 테이블")
            st.dataframe(match_df.drop(columns=["_from_logo", "_to_logo", "_lw"], errors="ignore"), use_container_width=True)

# ================= TAB 4: 이적 첫 시즌 최종 성적 입력 & 모델 검증 =================
with tab4:
    st.subheader("🎯 시즌 종료 후 최종 실제 성적 입력 & 모델 예측 정확도 사후 검증")

    @st.cache_data(ttl=60)
    def fetch_validation_data():
        try:
            df = pd.read_csv(VAL_SHEET_CSV_URL)
            if not df.empty and "선수명" in df.columns:
                return df
        except Exception:
            pass
        return pd.DataFrame()

    val_df = fetch_validation_data()

    if val_df.empty or "이적시즌" not in val_df.columns:
        st.info("💡 아직 [검증데이터] 시트에 저장된 데이터가 없습니다. 1번 탭에서 10대 핵심 리그 이적생을 저장하면 자동으로 이곳에 등록됩니다.")
    else:
        def check_val_status(r):
            r_str = str(r.get("실제평점", "")).strip()
            m_str = str(r.get("실제출전시간", "")).strip()
            if r_str not in ["", "nan"] and m_str not in ["", "nan", "0"]:
                return "✅ 검증 완료"
            return "⏳ 검증 대기"

        val_df["입력상태"] = val_df.apply(check_val_status, axis=1)
        available_seasons = list(val_df["이적시즌"].dropna().unique())
        v_top1, v_top2 = st.columns([1, 1])
        with v_top1:
            sel_val_season = st.selectbox("이적 시즌 선택", available_seasons, key="val_sel_season")
        filtered_season_df = val_df[val_df["이적시즌"] == sel_val_season]

        completed_df = filtered_season_df[filtered_season_df["입력상태"] == "✅ 검증 완료"].copy()
        completed_cnt = len(completed_df)
        total_in_season = len(filtered_season_df)
        with v_top2:
            st.info(f"📊 **`{sel_val_season}` 검증 진행도**: **총 {total_in_season}명 중 {completed_cnt}명 완료**")

        if completed_cnt > 0:
            with st.expander(f"🏆 [{sel_val_season} 시즌] 내 예측 모델 전체 적중률 종합 성적표 ({completed_cnt}명 검증 완료 기준)", expanded=True):
                try:
                    c_proj_r = completed_df["예측평점"].astype(float)
                    c_act_r = completed_df["실제평점"].astype(float)
                    r_errors = (c_act_r - c_proj_r).abs()
                    r_acc_series = ((1.0 - (r_errors / 1.5)) * 100.0).clip(lower=0.0)
                    completed_df["_개별적중률"] = r_acc_series.round(1)
                    best_pred_row = completed_df.sort_values(by="_개별적중률", ascending=False).iloc[0]

                    va1, va2, va3 = st.columns(3)
                    va1.metric("모델 전체 평균 평점 적중률", f"{r_acc_series.mean():.1f}%", f"{completed_cnt}명 표본 평균")
                    va2.metric("평점 평균 절대 오차 (MAE)", f"±{r_errors.mean():.2f}점", "0.00에 가까울수록 정밀")
                    va3.metric("최고 적중 선수 (Best Hit)", f"{best_pred_row.get('선수명', '-')}", f"적중률 {best_pred_row['_개별적중률']:.1f}%")
                except Exception:
                    pass

        show_pending_only = st.checkbox("⏳ 실제 성적 미입력(검증 대기) 선수만 모아보기", value=False, key="filter_pending_only")
        target_player_pool = filtered_season_df[filtered_season_df["입력상태"] == "⏳ 검증 대기"] if show_pending_only else filtered_season_df
        available_players = list(target_player_pool["선수명"].dropna().unique())

        if available_players:
            sel_val_player = st.selectbox(f"선수 선택 ({len(available_players)}명 대상)", available_players, key="val_sel_player")
            target_row = target_player_pool[target_player_pool["선수명"] == sel_val_player].iloc[-1]
            tr_dict = target_row.to_dict()
            v_ukey = f"{sel_val_season}_{sel_val_player}"

            hist_match_team = ""
            hist_match_fee = 0.0
            hist_dict = {}
            if not history_df.empty and "선수명" in history_df.columns:
                h_sub = history_df[history_df["선수명"].astype(str).str.strip() == str(sel_val_player).strip()]
                if not h_sub.empty:
                    hist_dict = h_sub.iloc[-1].to_dict()
                    hist_match_team = str(hist_dict.get("이적팀명", "")).strip()
                    hist_match_fee = float(find_val(hist_dict, ["실제이적료", "이적료"], 0.0))

            p_pos = str(target_row.get("포지션", hist_dict.get("포지션", "CB")))
            p_to_l = str(target_row.get("이적리그", hist_dict.get("이적팀리그", "EPL")))
            p_team_disp = hist_match_team if hist_match_team else p_to_l

            proj_m = float(find_val(tr_dict, ["예측출전시간", "proj_mins"], find_val(hist_dict, ["예측출전시간", "proj_mins"], 3000.0)))
            proj_g = float(find_val(tr_dict, ["예측득점", "proj_goals"], find_val(hist_dict, ["예측득점", "proj_goals"], 0.0)))
            proj_xg = float(find_val(tr_dict, ["예측xg", "proj_xg"], find_val(hist_dict, ["예측xg", "proj_xg"], proj_g)))
            proj_a = float(find_val(tr_dict, ["예측도움", "proj_assists"], find_val(hist_dict, ["예측도움", "proj_assists"], 0.0)))
            proj_xa = float(find_val(tr_dict, ["예측xa", "proj_xa"], find_val(hist_dict, ["예측xa", "proj_xa"], proj_a)))
            proj_r = float(find_val(tr_dict, ["예측평점", "proj_rating"], find_val(hist_dict, ["예측평점", "proj_rating"], 7.00)))

            proj_sh = int(find_val(tr_dict, ["예측총슈팅", "예측슈팅", "proj_shots"], find_val(hist_dict, ["예측총슈팅", "예측슈팅", "proj_shots"], 45)))
            proj_sot = int(find_val(tr_dict, ["예측유효슈팅", "proj_sot"], find_val(hist_dict, ["예측유효슈팅", "proj_sot"], 18)))
            proj_ch = int(find_val(tr_dict, ["예측기회창출", "proj_chances"], find_val(hist_dict, ["예측기회창출", "proj_chances"], 25)))
            proj_dr = int(find_val(tr_dict, ["예측성공드리블", "예측드리블", "proj_dribbles"], find_val(hist_dict, ["예측성공드리블", "예측드리블", "proj_dribbles"], 15)))
            proj_bx = int(find_val(tr_dict, ["예측박스터치", "proj_box"], find_val(hist_dict, ["예측박스터치", "proj_box"], 60)))
            proj_tk = int(find_val(tr_dict, ["예측태클성공", "예측태클", "proj_tackles"], find_val(hist_dict, ["예측태클성공", "예측태클", "proj_tackles"], 28)))

            exist_act_mins = int(target_row.get("실제출전시간", proj_m)) if pd.notnull(target_row.get("실제출전시간")) and str(target_row.get("실제출전시간")).strip() not in ["", "nan"] else int(proj_m)
            exist_act_rating = float(target_row.get("실제평점", proj_r)) if pd.notnull(target_row.get("실제평점")) and str(target_row.get("실제평점")).strip() not in ["", "nan"] else float(proj_r)
            exist_act_notes = str(target_row.get("검증메모", "")) if pd.notnull(target_row.get("검증메모")) else ""
            is_gk_target = "GK" in p_pos or "골키퍼" in p_pos

            def get_int_val(col, def_v):
                v = target_row.get(col, def_v)
                if pd.notnull(v) and str(v).strip() not in ["", "nan"]:
                    return int(float(v))
                return def_v

            def get_flt_val(col, def_v):
                v = target_row.get(col, def_v)
                if pd.notnull(v) and str(v).strip() not in ["", "nan"]:
                    return float(v)
                return def_v

            if not is_gk_target:
                in_ac1, in_ac2, in_ac3, in_ac4, in_ac5, in_ac6 = st.columns(6)
                with in_ac1: act_mins_val = st.number_input("실제 출전 시간(분)", 0, 5500, value=min(exist_act_mins, 5500), step=90, key=f"val_act_mins_{v_ukey}")
                with in_ac2: act_goals_val = st.number_input("실제 득점(Goals)", 0, 80, value=min(get_int_val("실제득점", int(round(proj_g))), 80), step=1, key=f"val_act_goals_{v_ukey}")
                with in_ac3: act_xg_val = st.number_input("실제 기대득점(xG)", 0.0, 80.0, value=min(get_flt_val("실제xG", float(proj_xg)), 80.0), step=0.01, key=f"val_act_xg_{v_ukey}")
                with in_ac4: act_assists_val = st.number_input("실제 도움(Assists)", 0, 60, value=min(get_int_val("실제도움", int(round(proj_a))), 60), step=1, key=f"val_act_assists_{v_ukey}")
                with in_ac5: act_xa_val = st.number_input("실제 기대도움(xA)", 0.0, 60.0, value=min(get_flt_val("실제xA", float(proj_xa)), 60.0), step=0.01, key=f"val_act_xa_{v_ukey}")
                with in_ac6: act_rating_val = st.number_input("실제 FotMob 평점", 4.0, 10.0, value=exist_act_rating, step=0.01, key=f"val_act_rating_{v_ukey}")

                in_bc1, in_bc2, in_bc3, in_bc4, in_bc5, in_bc6 = st.columns(6)
                with in_bc1: act_shots_val = st.number_input("실제 총 슈팅", 0, 350, value=min(get_int_val("실제총슈팅", proj_sh), 350), key=f"val_act_shots_{v_ukey}")
                with in_bc2: act_sot_val = st.number_input("실제 유효 슈팅", 0, 200, value=min(get_int_val("실제유효슈팅", proj_sot), 200), key=f"val_act_sot_{v_ukey}")
                with in_bc3: act_chances_val = st.number_input("실제 기회 창출", 0, 250, value=min(get_int_val("실제기회창출", proj_ch), 250), key=f"val_act_chances_{v_ukey}")
                with in_bc4: act_dribbles_val = st.number_input("실제 성공 드리블", 0, 250, value=min(get_int_val("실제성공드리블", proj_dr), 250), key=f"val_act_dribbles_{v_ukey}")
                with in_bc5: act_box_val = st.number_input("실제 박스 터치", 0, 600, value=min(get_int_val("실제박스터치", proj_bx), 600), key=f"val_act_box_{v_ukey}")
                with in_bc6: act_tackles_val = st.number_input("실제 태클 / 수비적 행동", 0, 1500, value=min(get_int_val("실제태클성공", proj_tk), 1500), key=f"val_act_tackles_{v_ukey}")

                in_cc1, in_cc2, in_cc3, in_cc4, in_cc5 = st.columns(5)
                with in_cc1: act_big_chances_val = st.number_input("실제 빅찬스 메이킹", 0, 80, value=min(get_int_val("실제빅찬스메이킹", 5), 80), key=f"val_act_bc_{v_ukey}")
                with in_cc2: act_pk_val = st.number_input("실제 PK 득점", 0, 30, value=min(get_int_val("실제PK득점", 0), 30), key=f"val_act_pk_{v_ukey}")
                with in_cc3: act_pass_pct_val = st.number_input("실제 패스 성공률(%)", 30.0, 100.0, value=get_flt_val("실제패스성공률", 85.0), step=0.1, key=f"val_act_pass_{v_ukey}")
                with in_cc4: act_duels_pct_val = st.number_input("실제 지상경합승률(%)", 20.0, 100.0, value=get_flt_val("실제지상경합승률", 60.0), step=0.1, key=f"val_act_duels_{v_ukey}")
                with in_cc5: act_aerial_pct_val = st.number_input("실제 공중볼승률(%)", 20.0, 100.0, value=get_flt_val("실제공중볼승률", 55.0), step=0.1, key=f"val_act_aerial_{v_ukey}")
                act_gk_saves_val = act_gk_conceded_val = act_gk_cs_val = act_gk_errors_val = act_gk_claims_val = 0
                act_gk_prevented_val = 0.0
            else:
                gk_c1, gk_c2, gk_c3, gk_c4 = st.columns(4)
                with gk_c1: act_mins_val = st.number_input("실제 출전 시간(분)", 0, 5500, value=min(exist_act_mins, 5500), step=90, key=f"val_act_mins_gk_{v_ukey}")
                with gk_c2: act_rating_val = st.number_input("실제 FotMob 평점", 4.0, 10.0, value=exist_act_rating, step=0.01, key=f"val_act_rating_gk_{v_ukey}")
                with gk_c3: act_gk_saves_val = st.number_input("실제 선방", 0, 300, value=min(get_int_val("실제선방", 80), 300), key=f"val_act_gksaves_{v_ukey}")
                with gk_c4: act_gk_conceded_val = st.number_input("실제 실점 수", 0, 150, value=min(get_int_val("실제실점", 35), 150), key=f"val_act_gkconc_{v_ukey}")
                gk_c5, gk_c6, gk_c7, gk_c8 = st.columns(4)
                with gk_c5: act_gk_prevented_val = st.number_input("실제 득점 차단", -30.0, 40.0, value=get_flt_val("실제득점차단", 1.5), step=0.01, key=f"val_act_gkprev_{v_ukey}")
                with gk_c6: act_gk_cs_val = st.number_input("실제 클린 시트", 0, 45, value=min(get_int_val("실제클린시트", 10), 45), key=f"val_act_gkcs_{v_ukey}")
                with gk_c7: act_gk_errors_val = st.number_input("실제 골 실수", 0, 20, value=min(get_int_val("실제실수", 0), 20), key=f"val_act_gkerr_{v_ukey}")
                with gk_c8: act_gk_claims_val = st.number_input("실제 공중볼 잡기", 0, 120, value=min(get_int_val("실제공중볼", 15), 120), key=f"val_act_gkclaims_{v_ukey}")
                act_goals_val = act_assists_val = act_shots_val = act_sot_val = act_chances_val = act_dribbles_val = act_box_val = act_tackles_val = act_big_chances_val = act_pk_val = 0
                act_xg_val = act_xa_val = act_pass_pct_val = act_duels_pct_val = act_aerial_pct_val = 0.0

            act_notes_val = st.text_input("사후 검증 스카우팅 총평 / 비고 (인포그래픽 하단 총평 배너에 표시됩니다)", value=exist_act_notes, placeholder="예: 후반기 완벽 적응하며 핵심 주전 도약", key=f"val_act_notes_{v_ukey}")

            rating_accuracy = max(0.0, round((1.0 - (abs(act_rating_val - proj_r) / 1.5)) * 100, 1))
            mins_accuracy = max(0.0, min(100.0, round((1.0 - (abs(act_mins_val - proj_m) / max(1500.0, proj_m))) * 100, 1)))
            mins_diff = act_mins_val - proj_m
            r_diff_val = act_rating_val - proj_r

            m_ratio_v = min(1.25, act_mins_val / max(300.0, proj_m))
            ap_diff_v = (act_goals_val + act_assists_val) - (proj_g + proj_a) if not is_gk_target else (act_gk_cs_val - 10) * 0.5
            final_perf_grade_score = round(max(1.0, min(10.0, 7.50 + r_diff_val * 3.0 + ap_diff_v * 0.15 + (m_ratio_v - 1.0) * 1.5)), 2)

            if rating_accuracy >= 90.0 and final_perf_grade_score >= 7.8:
                val_verdict_txt, val_v_col = "🏆 모델 완벽 적중 & 성공적인 영입 (Masterclass Hit)", "#10B981"
            elif final_perf_grade_score >= 8.5:
                val_verdict_txt, val_v_col = "🔥 시즌 전 예측치를 뛰어넘은 초대박 영입 (Outperformed)", "#34D399"
            elif rating_accuracy >= 82.0:
                val_verdict_txt, val_v_col = "✅ 예측 범위 내 순항 & 기대치 부합 (On-Target)", "#38BDF8"
            elif final_perf_grade_score >= 6.3:
                val_verdict_txt, val_v_col = "⚠️ 예측치 대비 다소 아쉬운 첫 시즌 (Underperformed)", "#FBBF24"
            else:
                val_verdict_txt, val_v_col = "🚨 예측 하회 / 부상·부진으로 인한 실패 (Flop Risk)", "#EF4444"

            donut_val_acc = build_svg_donut_ring(rating_accuracy, 100.0, "#10B981" if rating_accuracy >= 85 else "#38BDF8", "평점 적중률", size=105)
            donut_val_perf = build_svg_donut_ring(final_perf_grade_score, 10.0, val_v_col, "최종 활약 평점", size=105)

            val_logo_url = resolve_club_logo(p_team_disp)
            val_emblem_html = (
                f"<div style='width:72px; height:72px; border-radius:16px; background:radial-gradient(circle, rgba(30,41,59,0.95) 0%, rgba(9,13,22,0.98) 100%); border:2px solid #10B981; box-shadow:0 0 16px rgba(16,185,129,0.4); display:flex; align-items:center; justify-content:center; padding:7px; margin-right:16px; flex-shrink:0;'>"
                f"<img src='{val_logo_url}' style='width:100%; height:100%; object-fit:contain; filter:drop-shadow(0 2px 4px rgba(0,0,0,0.65));'/></div>"
                if val_logo_url else
                f"<div style='width:68px; height:68px; border-radius:16px; background:#0F172A; border:2px solid #10B981; display:flex; align-items:center; justify-content:center; font-size:28px; margin-right:16px; flex-shrink:0;'>🎯</div>"
            )

            def make_val_comp_bar_row(label, p_v, a_v, max_ref, unit=""):
                s_max = max(3.0, float(max_ref), float(p_v) * 1.25, float(a_v) * 1.25)
                w_p = min(100, int((float(p_v) / s_max) * 100)) if s_max > 0 else 10
                w_a = min(100, int((float(a_v) / s_max) * 100)) if s_max > 0 else 10
                d_val = float(a_v) - float(p_v)
                d_str = f"{d_val:+.1f}" if isinstance(p_v, float) or isinstance(a_v, float) else f"{int(d_val):+d}"
                r_grad = "linear-gradient(90deg, #059669, #10B981)" if d_val >= 0 else "linear-gradient(90deg, #0284C7, #38BDF8)"
                v_col = "#34D399" if d_val >= 0 else "#38BDF8"
                return f"""
                <div style="margin-bottom:10px;">
                    <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;">
                        <span style="color:#E2E8F0; font-weight:700;">{label}</span>
                        <span><span style="color:#94A3B8;">시즌전 예측 {p_v}{unit}</span> &nbsp;➔&nbsp; <b style="color:{v_col};">최종 실제 {a_v}{unit} ({d_str})</b></span>
                    </div>
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                        <div style="background:#090D16; height:9px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_p}%; background:linear-gradient(90deg, #475569, #94A3B8); height:100%;"></div></div>
                        <div style="background:#090D16; height:9px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_a}%; background:{r_grad}; height:100%;"></div></div>
                    </div>
                </div>
                """

            p_p90_div = max(1.0, proj_m / 90.0)
            a_p90_div = max(1.0, act_mins_val / 90.0)

            if not is_gk_target:
                val_rad_cats = ['FotMob 평점', '득점력(xG)', '기회창출(xA)', '슈팅 볼륨', '돌파/박스터치', '수비/경합']
                val_proj_rad = [
                    int(min(98, max(50, (proj_r - 6.0) * 22 + 52))),
                    int(min(98, max(45, (proj_xg / p_p90_div) * 115 + 45))),
                    int(min(98, max(45, (proj_xa / p_p90_div) * 140 + 45))),
                    int(min(98, max(45, (proj_sh / p_p90_div) * 22 + 40))),
                    int(min(98, max(45, ((proj_dr + proj_bx * 0.3) / p_p90_div) * 18 + 45))),
                    int(min(98, max(45, (normalize_tackle_input(proj_tk) / p_p90_div) * 25 + 48)))
                ]
                val_act_rad = [
                    int(min(98, max(50, (act_rating_val - 6.0) * 22 + 52))),
                    int(min(98, max(45, (act_xg_val / a_p90_div) * 115 + 45))),
                    int(min(98, max(45, (act_xa_val / a_p90_div) * 140 + 45))),
                    int(min(98, max(45, (act_shots_val / a_p90_div) * 22 + 40))),
                    int(min(98, max(45, ((act_dribbles_val + act_box_val * 0.3) / a_p90_div) * 18 + 45))),
                    int(min(98, max(45, (normalize_tackle_input(act_tackles_val) / a_p90_div) * 25 + 48)))
                ]
                val_tkl_lbl = "수비적 행동 (Defensive Actions)" if (proj_tk > 120 or act_tackles_val > 120) else "태클 성공 (Tackles Won)"
                val_bars_html = (
                    make_val_comp_bar_row("출전 시간 (Minutes)", int(proj_m), act_mins_val, 3600, "분") +
                    make_val_comp_bar_row("득점 (Goals)", round(proj_g, 1), act_goals_val, 25, "골") +
                    make_val_comp_bar_row("기대 득점 (xG)", round(proj_xg, 1), round(act_xg_val, 1), 25, "") +
                    make_val_comp_bar_row("도움 (Assists)", round(proj_a, 1), act_assists_val, 18, "도움") +
                    make_val_comp_bar_row("총 슈팅 (Shots)", proj_sh, act_shots_val, 100, "회") +
                    make_val_comp_bar_row("기회 창출 (Chances)", proj_ch, act_chances_val, 75, "회") +
                    make_val_comp_bar_row("박스 안 터치 (Box Touches)", proj_bx, act_box_val, 160, "회") +
                    make_val_comp_bar_row(val_tkl_lbl, proj_tk, act_tackles_val, 75, "회")
                )
            else:
                val_rad_cats = ['FotMob 평점', '선방 볼륨', '득점 차단', '클린시트', '공중볼 장악', '무실책 안정감']
                val_proj_rad = [int(min(98, max(50, (proj_r - 6.0) * 22 + 52))), 78, 75, 76, 75, 82]
                val_act_rad = [
                    int(min(98, max(50, (act_rating_val - 6.0) * 22 + 52))),
                    int(min(98, max(45, act_gk_saves_val * 0.6 + 40))),
                    int(min(98, max(45, 70 + act_gk_prevented_val * 5.0))),
                    int(min(98, max(45, act_gk_cs_val * 3.2 + 45))),
                    int(min(98, max(45, act_gk_claims_val * 2.0 + 48))),
                    int(min(98, max(45, 92 - act_gk_errors_val * 12)))
                ]
                val_bars_html = (
                    make_val_comp_bar_row("출전 시간 (Minutes)", int(proj_m), act_mins_val, 3600, "분") +
                    make_val_comp_bar_row("선방 횟수 (Saves)", 80, act_gk_saves_val, 130, "회") +
                    make_val_comp_bar_row("클린 시트 (Clean Sheets)", 11, act_gk_cs_val, 22, "경기") +
                    make_val_comp_bar_row("기대실점 대비 차단 (Prevented)", 1.5, round(act_gk_prevented_val, 2), 10.0, "") +
                    make_val_comp_bar_row("공중볼 처리 (High Claims)", 15, act_gk_claims_val, 40, "회") +
                    make_val_comp_bar_row("실점 허용 (Conceded)", 35, act_gk_conceded_val, 65, "실점")
                )

            svg_val_radar = build_svg_radar(val_rad_cats, val_act_rad, color_a="#10B981", values_b=val_proj_rad, color_b="#64748B", size=310)

            kpi3_title = "최종 득점 (기대득점)" if not is_gk_target else "최종 선방 (실점)"
            kpi3_val = f"{act_goals_val}골 <span style='font-size:12px; color:#6EE7B7;'>(xG {act_xg_val:.2f})</span>" if not is_gk_target else f"{act_gk_saves_val}회 <span style='font-size:12px; color:#FCA5A5;'>({act_gk_conceded_val}실점)</span>"
            kpi3_sub = f"시즌전 예측 {proj_g:.1f}골 ({act_goals_val - proj_g:+.1f})" if not is_gk_target else f"득점차단 {act_gk_prevented_val:+.2f}"

            kpi4_title = "최종 도움 (기대도움)" if not is_gk_target else "최종 클린시트"
            kpi4_val = f"{act_assists_val}도움 <span style='font-size:12px; color:#D8B4FE;'>(xA {act_xa_val:.2f})</span>" if not is_gk_target else f"{act_gk_cs_val} 경기"
            kpi4_sub = f"시즌전 예측 {proj_a:.1f}도움 ({act_assists_val - proj_a:+.1f})" if not is_gk_target else f"공중볼 처리 {act_gk_claims_val}회"

            fee_tag_str = f" · 이적료 {fmt_tm_kor(hist_match_fee)}" if hist_match_fee > 0 else ""
            notes_banner_txt = act_notes_val.strip() if act_notes_val.strip() else f"평점 적중률 {rating_accuracy:.1f}% · 출전시간 적중률 {mins_accuracy:.1f}% 기록 ({val_verdict_txt})"

            val_board_html = f"""
            <div class="glass-panel" style="padding:16px 20px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
                <div style="display:flex; align-items:center;">
                    {val_emblem_html}
                    <div>
                        <div style="font-size:11px; font-weight:900; color:#10B981; letter-spacing:1px;">END-OF-SEASON FINAL PERFORMANCE & MODEL VALIDATION</div>
                        <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:2px;">🎯 {sel_val_player} · 시즌 최종 성적 & 예측 모델 검증 리포트</div>
                        <div style="font-size:13px; color:#94A3B8; margin-top:4px;">소속: <b style="color:#F8FAFC;">{p_team_disp}</b> ({sel_val_season} · {p_pos}{fee_tag_str}) &nbsp;|&nbsp; 판정: <b style="color:{val_v_col};">{val_verdict_txt}</b></div>
                    </div>
                </div>
                <div style="display:flex; gap:12px;">
                    <div>{donut_val_acc}</div>
                    <div>{donut_val_perf}</div>
                </div>
            </div>

            <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; margin-bottom:16px;">
                <div class="kpi-card" style="border-top:3px solid #10B981;">
                    <div style="font-size:11px; color:#6EE7B7;">최종 FotMob 평점 (적중률 {rating_accuracy}%)</div>
                    <div style="font-size:22px; font-weight:900; color:#10B981; margin-top:4px;">★ {act_rating_val:.2f}</div>
                    <div style="font-size:11px; color:#94A3B8;">시즌전 예측 ★{proj_r:.2f} ({r_diff_val:+.2f})</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #38BDF8;">
                    <div style="font-size:11px; color:#94A3B8;">최종 출전 시간 (적중률 {mins_accuracy}%)</div>
                    <div style="font-size:22px; font-weight:900; color:#38BDF8; margin-top:4px;">{act_mins_val:,} 분</div>
                    <div style="font-size:11px; color:#64748B;">시즌전 예측 {int(proj_m):,}분 ({mins_diff:+,.0f}분)</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #A855F7;">
                    <div style="font-size:11px; color:#94A3B8;">{kpi3_title}</div>
                    <div style="font-size:22px; font-weight:900; color:#C084FC; margin-top:4px;">{kpi3_val}</div>
                    <div style="font-size:11px; color:#64748B;">{kpi3_sub}</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #F59E0B;">
                    <div style="font-size:11px; color:#94A3B8;">{kpi4_title}</div>
                    <div style="font-size:22px; font-weight:900; color:#FBBF24; margin-top:4px;">{kpi4_val}</div>
                    <div style="font-size:11px; color:#64748B;">{kpi4_sub}</div>
                </div>
            </div>

            <div style="display:grid; grid-template-columns: 0.95fr 1.15fr; gap:14px; margin-bottom:16px; align-items:stretch;">
                <div class="glass-panel" style="padding:14px; text-align:center; display:flex; flex-direction:column; justify-content:center;">
                    <div style="font-size:13px; font-weight:900; color:#10B981; margin-bottom:4px;">💠 최종 실제 성적(녹색) vs 시즌전 예측(회색)</div>
                    {svg_val_radar}
                </div>
                <div class="glass-panel" style="padding:16px;">
                    <div style="font-size:13px; font-weight:900; color:#38BDF8; margin-bottom:12px;">📊 시즌전 예측 목표치(좌·회색) vs 시즌 종료 최종 실제 기록(우·컬러)</div>
                    {val_bars_html}
                </div>
            </div>

            <div class="glass-panel" style="padding:14px 18px;">
                <div style="font-size:12.5px; font-weight:900; color:#34D399; margin-bottom:6px;">📝 사후 검증 종합 스카우팅 총평 & 모델 피드백</div>
                <div style="background:#090D16; border-left:3px solid {val_v_col}; padding:10px 14px; border-radius:8px; font-size:13px; color:#F8FAFC; font-weight:700;">
                    {notes_banner_txt}
                </div>
            </div>
            """
            render_copyable_infographic(val_board_html, filename=f"validation_{sel_val_player}", height=890)

            if st.button("🚀 '검증데이터' 시트에 최종 실제 성적 전체 업데이트하기", type="primary", use_container_width=True, key=f"update_actual_btn_{v_ukey}"):
                update_payload = {
                    "action": "update_actual", "season": sel_val_season, "name": sel_val_player,
                    "act_mins": int(act_mins_val), "act_goals": int(act_goals_val), "act_xg": float(act_xg_val),
                    "act_assists": int(act_assists_val), "act_xa": float(act_xa_val), "act_shots": int(act_shots_val),
                    "act_sot": int(act_sot_val), "act_chances": int(act_chances_val), "act_dribbles": int(act_dribbles_val),
                    "act_box": int(act_box_val), "act_tackles": int(act_tackles_val), "act_rating": float(act_rating_val),
                    "act_big_chances": int(act_big_chances_val), "act_pk": int(act_pk_val), "act_pass_pct": float(act_pass_pct_val),
                    "act_duels_pct": float(act_duels_pct_val), "act_aerial_pct": float(act_aerial_pct_val),
                    "act_gk_saves": int(act_gk_saves_val), "act_gk_conceded": int(act_gk_conceded_val),
                    "act_gk_prevented": float(act_gk_prevented_val), "act_gk_cs": int(act_gk_cs_val),
                    "act_gk_errors": int(act_gk_errors_val), "act_gk_claims": int(act_gk_claims_val),
                    "rating_accuracy": float(rating_accuracy), "notes": act_notes_val
                }
                res = requests.post(GOOGLE_SHEET_WEBAPP_URL, data=json.dumps(update_payload), headers={"Content-Type": "text/plain;charset=utf-8"}, timeout=30, allow_redirects=True)
                if res.json().get("status") == "success":
                    st.success("✅ 실제 성적이 업데이트되었습니다!")
                    st.cache_data.clear()
                    st.rerun()

        st.markdown("---")
        st.dataframe(val_df, use_container_width=True)

_part2_end = True
# ==============================================================================
# [PART 3] TAB 5 · TAB 6 · TAB 7 (포지션/연령 투자 비중 바 + 구단 간 협상 손익 영수증 탑재판)
# ==============================================================================

# ================= TAB 5: 시즌 중 라운드별 중간 점검 시뮬레이터 =================
with tab5:
    st.subheader("⏱️ 시즌 중 라운드별 중간 점검 시뮬레이터 (In-Season Pace Tracker · 시트 미저장)")
    st.info("💡 **구글 시트에 저장하지 않고** 시즌 도중(예: 10R, 19R 반환점, 25R 등)에 선수의 현재 기록을 넣으면, **2번 탭처럼 [좌측: 현재 라운드 기대 목표치 vs 우측: 현재 실제 기록] 듀얼 비교 바 & 6각형 레이더 차트**가 장착된 초고화질 인포그래픽을 생성합니다.")

    use_sheet_player = st.toggle("📂 시트에 저장된 기존 선수 목표치 불러오기", value=True if not history_df.empty else False)

    if use_sheet_player and not history_df.empty and "선수명" in history_df.columns:
        p_list_ms = [str(x).strip() for x in history_df["선수명"].dropna().unique() if str(x).strip() not in ["", "nan"]]
        sel_ms_p = st.selectbox("점검할 선수 선택", p_list_ms, key="ms_sel_p")
        ms_row = history_df[history_df["선수명"] == sel_ms_p].iloc[-1].to_dict()
        ms_ukey = f"sheet_{sel_ms_p}"
        ms_name_def = str(ms_row.get("선수명", "선수"))
        ms_team_def = str(ms_row.get("이적팀명", "소속팀"))
        ms_from_def = str(ms_row.get("원소속팀명", "원소속팀"))
        ms_pos_def = str(ms_row.get("포지션", "ST"))
        ms_fee_def = float(find_val(ms_row, ["실제이적료", "이적료"], 5000.0))
        ms_proj_m_def = int(find_val(ms_row, ["예측출전시간", "proj_mins"], 3000))
        ms_proj_g_def = float(find_val(ms_row, ["예측득점", "proj_goals"], 12.0))
        ms_proj_xg_def = float(find_val(ms_row, ["예측xg", "proj_xg"], ms_proj_g_def))
        ms_proj_a_def = float(find_val(ms_row, ["예측도움", "proj_assists"], 5.0))
        ms_proj_xa_def = float(find_val(ms_row, ["예측xa", "proj_xa"], ms_proj_a_def))
        ms_proj_sh_def = int(find_val(ms_row, ["예측총슈팅", "예측슈팅", "proj_shots"], 65))
        ms_proj_sot_def = int(find_val(ms_row, ["예측유효슈팅", "proj_sot"], 28))
        ms_proj_ch_def = int(find_val(ms_row, ["예측기회창출", "proj_chances"], 35))
        ms_proj_dr_def = int(find_val(ms_row, ["예측성공드리블", "예측드리블", "proj_dribbles"], 22))
        ms_proj_bx_def = int(find_val(ms_row, ["예측박스터치", "proj_box"], 110))
        ms_proj_tk_def = int(find_val(ms_row, ["예측태클성공", "예측태클", "proj_tackles"], 32))
        ms_proj_r_def = float(find_val(ms_row, ["예측평점", "proj_rating"], 7.15))
    else:
        ms_ukey = f"tab1_{k_id}"
        ms_name_def = player_name.strip() if player_name.strip() else "중간점검 선수"
        ms_team_def = in_to_team.strip() if in_to_team.strip() else "영입 구단"
        ms_from_def = in_from_team.strip() if in_from_team.strip() else "원소속팀"
        ms_pos_def = pos_short
        ms_fee_def = float(calc_actual_fee)
        ms_proj_m_def = int(f_target_mins_t1)
        ms_proj_g_def = float(pj_goals_t1)
        ms_proj_xg_def = float(pj_xg_t1)
        ms_proj_a_def = float(pj_assists_t1)
        ms_proj_xa_def = float(pj_xa_t1)
        ms_proj_sh_def = int(pj_shots_t1)
        ms_proj_sot_def = int(pj_sot_t1)
        ms_proj_ch_def = int(pj_chances_t1)
        ms_proj_dr_def = int(pj_dribbles_t1)
        ms_proj_bx_def = int(pj_box_t1)
        ms_proj_tk_def = int(pj_tackles_t1)
        ms_proj_r_def = float(pj_rating_t1)

    st.markdown("##### 1️⃣ 시즌 진행 라운드 및 1시즌 전체 예측 목표치(기준점) 설정")
    r_col1, r_col2, r_col3, r_col4, r_col5, r_col6 = st.columns(6)
    with r_col1: ms_name = st.text_input("선수명", value=ms_name_def, key=f"ms_in_name_{ms_ukey}")
    with r_col2: ms_total_r = st.number_input("리그 총 라운드", 20, 46, value=38, step=2, key=f"ms_tot_r_{ms_ukey}")
    with r_col3: ms_curr_r = st.number_input("현재 진행 라운드(R)", 1, 46, value=19, step=1, key=f"ms_cur_r_{ms_ukey}")
    with r_col4: ms_full_m = st.number_input("1시즌 목표 출전(분)", 300, 5500, value=max(300, min(ms_proj_m_def, 5500)), step=90, key=f"ms_fm_{ms_ukey}")
    with r_col5: ms_full_g = st.number_input("1시즌 목표 득점", 0.0, 80.0, value=float(ms_proj_g_def), step=0.5, key=f"ms_fg_{ms_ukey}")
    with r_col6: ms_full_a = st.number_input("1시즌 목표 도움", 0.0, 60.0, value=float(ms_proj_a_def), step=0.5, key=f"ms_fa_{ms_ukey}")

    with st.expander("⚙️ 세부 스탯(슈팅·기회창출·드리블·박스터치·태클/수비행동) 1시즌 목표치 확인 / 수정", expanded=False):
        sub_c1, sub_c2, sub_c3, sub_c4, sub_c5, sub_c6 = st.columns(6)
        with sub_c1: ms_full_sh = st.number_input("1시즌 목표 총슈팅", 0, 350, value=min(ms_proj_sh_def, 350), key=f"ms_fsh_{ms_ukey}")
        with sub_c2: ms_full_sot = st.number_input("1시즌 목표 유효슈팅", 0, 200, value=min(ms_proj_sot_def, 200), key=f"ms_fsot_{ms_ukey}")
        with sub_c3: ms_full_ch = st.number_input("1시즌 목표 기회창출", 0, 250, value=min(ms_proj_ch_def, 250), key=f"ms_fch_{ms_ukey}")
        with sub_c4: ms_full_dr = st.number_input("1시즌 목표 드리블", 0, 250, value=min(ms_proj_dr_def, 250), key=f"ms_fdr_{ms_ukey}")
        with sub_c5: ms_full_bx = st.number_input("1시즌 목표 박스터치", 0, 600, value=min(ms_proj_bx_def, 600), key=f"ms_fbx_{ms_ukey}")
        with sub_c6: ms_full_tk = st.number_input("1시즌 목표 태클/수비행동", 0, 1500, value=min(ms_proj_tk_def, 1500), key=f"ms_ftk_{ms_ukey}")

    prog_ratio = min(1.0, ms_curr_r / ms_total_r) if ms_total_r > 0 else 0.5
    exp_now_m = round(ms_full_m * prog_ratio, 0)
    exp_now_g = round(ms_full_g * prog_ratio, 1)
    exp_now_xg = round(ms_proj_xg_def * prog_ratio, 2)
    exp_now_a = round(ms_full_a * prog_ratio, 1)
    exp_now_xa = round(ms_proj_xa_def * prog_ratio, 2)
    exp_now_p = round(exp_now_g + exp_now_a, 1)
    exp_now_sh = round(ms_full_sh * prog_ratio, 1)
    exp_now_sot = round(ms_full_sot * prog_ratio, 1)
    exp_now_ch = round(ms_full_ch * prog_ratio, 1)
    exp_now_dr = round(ms_full_dr * prog_ratio, 1)
    exp_now_bx = round(ms_full_bx * prog_ratio, 1)
    exp_now_tk = round(ms_full_tk * prog_ratio, 1)

    st.markdown(f"##### 2️⃣ 현재 {ms_curr_r}라운드까지의 실제 기록 입력 (FotMob 기준 · 우측 인포그래픽 실시간 반영)")
    a_col1, a_col2, a_col3, a_col4, a_col5, a_col6 = st.columns(6)
    with a_col1: ms_act_m = st.number_input("현재 실제 출전(분)", 0, 5500, value=int(exp_now_m), step=45, key=f"ms_am_{ms_ukey}_{ms_curr_r}")
    with a_col2: ms_act_g = st.number_input("현재 실제 득점", 0, 80, value=int(round(exp_now_g)), step=1, key=f"ms_ag_{ms_ukey}_{ms_curr_r}")
    with a_col3: ms_act_xg = st.number_input("현재 실제 xG", 0.0, 80.0, value=float(exp_now_xg), step=0.1, key=f"ms_axg_{ms_ukey}_{ms_curr_r}")
    with a_col4: ms_act_a = st.number_input("현재 실제 도움", 0, 60, value=int(round(exp_now_a)), step=1, key=f"ms_aa_{ms_ukey}_{ms_curr_r}")
    with a_col5: ms_act_xa = st.number_input("현재 실제 xA", 0.0, 60.0, value=float(exp_now_xa), step=0.1, key=f"ms_axa_{ms_ukey}_{ms_curr_r}")
    with a_col6: ms_act_r = st.number_input("현재 FotMob 평점", 4.0, 10.0, value=ms_proj_r_def, step=0.01, key=f"ms_ar_{ms_ukey}_{ms_curr_r}")

    b_col1, b_col2, b_col3, b_col4, b_col5, b_col6 = st.columns(6)
    with b_col1: ms_act_sh = st.number_input("현재 총 슈팅", 0, 350, value=int(round(exp_now_sh)), step=1, key=f"ms_ash_{ms_ukey}_{ms_curr_r}")
    with b_col2: ms_act_sot = st.number_input("현재 유효 슈팅", 0, 200, value=int(round(exp_now_sot)), step=1, key=f"ms_asot_{ms_ukey}_{ms_curr_r}")
    with b_col3: ms_act_ch = st.number_input("현재 기회 창출", 0, 250, value=int(round(exp_now_ch)), step=1, key=f"ms_ach_{ms_ukey}_{ms_curr_r}")
    with b_col4: ms_act_dr = st.number_input("현재 성공 드리블", 0, 250, value=int(round(exp_now_dr)), step=1, key=f"ms_adr_{ms_ukey}_{ms_curr_r}")
    with b_col5: ms_act_bx = st.number_input("현재 박스 안 터치", 0, 600, value=int(round(exp_now_bx)), step=1, key=f"ms_abx_{ms_ukey}_{ms_curr_r}")
    with b_col6: ms_act_tk = st.number_input("현재 태클 / 수비적 행동", 0, 1500, value=int(round(exp_now_tk)), step=1, key=f"ms_atk_{ms_ukey}_{ms_curr_r}")

    pace_full_m = int(round(ms_act_m / prog_ratio)) if prog_ratio > 0 else 0
    pace_full_g = round(ms_act_g / prog_ratio, 1) if prog_ratio > 0 else 0.0
    pace_full_a = round(ms_act_a / prog_ratio, 1) if prog_ratio > 0 else 0.0
    pace_full_p = round(pace_full_g + pace_full_a, 1)

    m_ratio = min(1.25, ms_act_m / max(180.0, exp_now_m))
    p_diff_now = (ms_act_g + ms_act_a) - exp_now_p
    r_diff_now = ms_act_r - ms_proj_r_def
    in_season_score = round(max(1.0, min(10.0, 7.50 + r_diff_now * 3.0 + p_diff_now * 0.25 + (m_ratio - 1.0) * 1.5)), 2)

    if in_season_score >= 8.5: ms_verdict, ms_col = "🔥 기대치 초과 폭격 (초대박 페이스)", "#10B981"
    elif in_season_score >= 7.3: ms_verdict, ms_col = "✅ 소프트 랜딩 & 순항 중 (기대치 부합)", "#38BDF8"
    elif in_season_score >= 6.2: ms_verdict, ms_col = "⚠️ 적응기 지연 (분발 필요)", "#FBBF24"
    else: ms_verdict, ms_col = "🚨 심각한 부진 / 먹튀 경보", "#EF4444"

    donut_ms = build_svg_donut_ring(in_season_score, 10.0, ms_col, f"{ms_curr_r}R 중간평점", size=105)
    donut_prog = build_svg_donut_ring(prog_ratio * 100.0, 100.0, "#38BDF8", f"{ms_curr_r}/{ms_total_r}R 진행률", size=105)

    ms_logo_url = resolve_club_logo(ms_team_def)
    ms_emblem_html = (
        f"<div style='width:72px; height:72px; border-radius:16px; background:radial-gradient(circle, rgba(30,41,59,0.95) 0%, rgba(9,13,22,0.98) 100%); border:2px solid #38BDF8; box-shadow:0 0 16px rgba(56,189,248,0.4); display:flex; align-items:center; justify-content:center; padding:7px; margin-right:16px; flex-shrink:0;'>"
        f"<img src='{ms_logo_url}' style='width:100%; height:100%; object-fit:contain; filter:drop-shadow(0 2px 4px rgba(0,0,0,0.65));'/></div>"
        if ms_logo_url else
        f"<div style='width:68px; height:68px; border-radius:16px; background:#0F172A; border:2px solid #38BDF8; display:flex; align-items:center; justify-content:center; font-size:28px; margin-right:16px; flex-shrink:0;'>⏱️</div>"
    )

    exp_p90_div = max(1.0, ms_full_m / 90.0)
    act_p90_div = max(1.0, ms_act_m / 90.0)

    ms_rad_cats = ['FotMob 평점', '득점력(xG)', '기회창출(xA)', '슈팅 볼륨', '돌파/박스터치', '수비/경합']
    ms_exp_rad = [
        int(min(98, max(50, (ms_proj_r_def - 6.0) * 22 + 52))),
        int(min(98, max(45, (ms_proj_xg_def / exp_p90_div) * 115 + 45))),
        int(min(98, max(45, (ms_proj_xa_def / exp_p90_div) * 140 + 45))),
        int(min(98, max(45, (ms_full_sh / exp_p90_div) * 22 + 40))),
        int(min(98, max(45, ((ms_full_dr + ms_full_bx * 0.3) / exp_p90_div) * 18 + 45))),
        int(min(98, max(45, (normalize_tackle_input(ms_full_tk) / exp_p90_div) * 25 + 48)))
    ]
    ms_act_rad = [
        int(min(98, max(50, (ms_act_r - 6.0) * 22 + 52))),
        int(min(98, max(45, (ms_act_xg / act_p90_div) * 115 + 45))),
        int(min(98, max(45, (ms_act_xa / act_p90_div) * 140 + 45))),
        int(min(98, max(45, (ms_act_sh / act_p90_div) * 22 + 40))),
        int(min(98, max(45, ((ms_act_dr + ms_act_bx * 0.3) / act_p90_div) * 18 + 45))),
        int(min(98, max(45, (normalize_tackle_input(ms_act_tk) / act_p90_div) * 25 + 48)))
    ]
    svg_ms_radar = build_svg_radar(ms_rad_cats, ms_act_rad, color_a="#38BDF8", values_b=ms_exp_rad, color_b="#64748B", size=310)

    def make_ms_comp_bar_row(label, exp_v, act_v, full_max_v, unit=""):
        scaled_max = max(3.0, full_max_v * prog_ratio * 1.35, float(exp_v) * 1.25, float(act_v) * 1.25)
        w_exp = min(100, int((float(exp_v) / scaled_max) * 100)) if scaled_max > 0 else 10
        w_act = min(100, int((float(act_v) / scaled_max) * 100)) if scaled_max > 0 else 10
        diff_v = float(act_v) - float(exp_v)
        diff_str = f"{diff_v:+.1f}" if isinstance(exp_v, float) or isinstance(act_v, float) else f"{int(diff_v):+d}"
        right_bar_grad = "linear-gradient(90deg, #059669, #10B981)" if diff_v >= 0 else "linear-gradient(90deg, #0284C7, #38BDF8)"
        val_col = "#34D399" if diff_v >= 0 else "#38BDF8"
        return f"""
        <div style="margin-bottom:10px;">
            <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;">
                <span style="color:#E2E8F0; font-weight:700;">{label}</span>
                <span><span style="color:#94A3B8;">{ms_curr_r}R 목표 {exp_v}{unit}</span> &nbsp;➔&nbsp; <b style="color:{val_col};">현재 실제 {act_v}{unit} ({diff_str})</b></span>
            </div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                <div style="background:#090D16; height:9px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_exp}%; background:linear-gradient(90deg, #475569, #94A3B8); height:100%;"></div></div>
                <div style="background:#090D16; height:9px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_act}%; background:{right_bar_grad}; height:100%;"></div></div>
            </div>
        </div>
        """

    ms_tkl_lbl = "수비적 행동 (Defensive Actions)" if (ms_full_tk > 120 or ms_act_tk > 120) else "태클 성공 (Tackles Won)"

    ms_board_html = f"""
    <div class="glass-panel" style="padding:16px 20px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
        <div style="display:flex; align-items:center;">
            {ms_emblem_html}
            <div>
                <div style="font-size:11px; font-weight:900; color:#38BDF8; letter-spacing:1px;">IN-SEASON PACE & PERFORMANCE TRACKER ({ms_curr_r}R / {ms_total_r}R · 진행률 {prog_ratio*100:.1f}%)</div>
                <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:2px;">⏱️ {ms_name} · {ms_curr_r}라운드 중간 점검 리포트</div>
                <div style="font-size:13px; color:#94A3B8; margin-top:4px;">소속: <b style="color:#F8FAFC;">{ms_team_def}</b> ({ms_pos_def} · 이적료 {fmt_tm_kor(ms_fee_def)}) &nbsp;|&nbsp; 판정: <b style="color:{ms_col};">{ms_verdict}</b></div>
            </div>
        </div>
        <div style="display:flex; gap:12px;">
            <div>{donut_prog}</div>
            <div>{donut_ms}</div>
        </div>
    </div>

    <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; margin-bottom:16px;">
        <div class="kpi-card" style="border-top:3px solid #38BDF8;">
            <div style="font-size:11px; color:#94A3B8;">출전 시간 (현재 vs {ms_curr_r}R 목표)</div>
            <div style="font-size:22px; font-weight:900; color:#38BDF8; margin-top:4px;">{ms_act_m:,} 분</div>
            <div style="font-size:11px; color:#64748B;">{ms_curr_r}R 기대치 {int(exp_now_m):,}분 ({ms_act_m - int(exp_now_m):+,}분)</div>
        </div>
        <div class="kpi-card" style="border-top:3px solid #10B981;">
            <div style="font-size:11px; color:#94A3B8;">현재 득점 (실제 vs {ms_curr_r}R 목표)</div>
            <div style="font-size:22px; font-weight:900; color:#10B981; margin-top:4px;">{ms_act_g} 골 <span style="font-size:12px; color:#6EE7B7;">(xG {ms_act_xg:.2f})</span></div>
            <div style="font-size:11px; color:#64748B;">{ms_curr_r}R 기대치 {exp_now_g:.1f}골 ({ms_act_g - exp_now_g:+.1f})</div>
        </div>
        <div class="kpi-card" style="border-top:3px solid #A855F7;">
            <div style="font-size:11px; color:#94A3B8;">현재 도움 (실제 vs {ms_curr_r}R 목표)</div>
            <div style="font-size:22px; font-weight:900; color:#C084FC; margin-top:4px;">{ms_act_a} 도움 <span style="font-size:12px; color:#D8B4FE;">(xA {ms_act_xa:.2f})</span></div>
            <div style="font-size:11px; color:#64748B;">{ms_curr_r}R 기대치 {exp_now_a:.1f}도움 ({ms_act_a - exp_now_a:+.1f})</div>
        </div>
        <div class="kpi-card" style="border-top:3px solid #F59E0B;">
            <div style="font-size:11px; color:#94A3B8;">FotMob 평점 (현재 vs 예상)</div>
            <div style="font-size:22px; font-weight:900; color:#FBBF24; margin-top:4px;">★ {ms_act_r:.2f}</div>
            <div style="font-size:11px; color:#64748B;">시즌전 예상 ★{ms_proj_r_def:.2f} ({r_diff_now:+.2f})</div>
        </div>
    </div>

    <div style="display:grid; grid-template-columns: 0.95fr 1.15fr; gap:14px; margin-bottom:16px; align-items:stretch;">
        <div class="glass-panel" style="padding:14px; text-align:center; display:flex; flex-direction:column; justify-content:center;">
            <div style="font-size:13px; font-weight:900; color:#38BDF8; margin-bottom:4px;">💠 현재 실제 페이스(청색) vs 시즌전 예측(회색)</div>
            {svg_ms_radar}
        </div>
        <div class="glass-panel" style="padding:16px;">
            <div style="font-size:13px; font-weight:900; color:#10B981; margin-bottom:12px;">📊 {ms_curr_r}R 시점 기대 목표치(좌·회색) vs 현재 실제 기록(우·컬러)</div>
            {make_ms_comp_bar_row("출전 시간 (Minutes)", int(exp_now_m), ms_act_m, ms_full_m, "분")}
            {make_ms_comp_bar_row("득점 (Goals)", exp_now_g, ms_act_g, max(15.0, ms_full_g), "골")}
            {make_ms_comp_bar_row("기대 득점 (xG)", round(exp_now_xg, 1), round(ms_act_xg, 1), max(15.0, ms_proj_xg_def), "")}
            {make_ms_comp_bar_row("도움 (Assists)", exp_now_a, ms_act_a, max(12.0, ms_full_a), "도움")}
            {make_ms_comp_bar_row("총 슈팅 (Shots)", exp_now_sh, ms_act_sh, max(60, ms_full_sh), "회")}
            {make_ms_comp_bar_row("기회 창출 (Chances)", exp_now_ch, ms_act_ch, max(50, ms_full_ch), "회")}
            {make_ms_comp_bar_row("박스 안 터치 (Box Touches)", exp_now_bx, ms_act_bx, max(100, ms_full_bx), "회")}
            {make_ms_comp_bar_row(ms_tkl_lbl, exp_now_tk, ms_act_tk, max(50, ms_full_tk), "회")}
        </div>
    </div>

    <div class="glass-panel" style="padding:14px 18px;">
        <div style="font-size:13px; font-weight:900; color:#34D399; margin-bottom:8px;">🚀 현재 페이스 유지 시 {ms_total_r}라운드 완주 최종 예상 성적 (Full-Season On-Pace Projection)</div>
        <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:10px; background:#090D16; padding:10px 12px; border-radius:10px; text-align:center; font-size:12.5px;">
            <div><span style="color:#94A3B8; font-size:11px;">최종 출전 페이스</span><br><b style="font-size:15.5px; color:#F8FAFC;">{pace_full_m:,}분</b> <span style="font-size:11px; color:#64748B;">(목표 {ms_full_m:,}분)</span></div>
            <div><span style="color:#94A3B8; font-size:11px;">최종 득점 페이스</span><br><b style="font-size:15.5px; color:#10B981;">{pace_full_g:.1f}골</b> <span style="font-size:11px; color:#64748B;">(목표 {ms_full_g:.1f}골)</span></div>
            <div><span style="color:#94A3B8; font-size:11px;">최종 도움 페이스</span><br><b style="font-size:15.5px; color:#C084FC;">{pace_full_a:.1f}도움</b> <span style="font-size:11px; color:#64748B;">(목표 {ms_full_a:.1f}도움)</span></div>
            <div><span style="color:#94A3B8; font-size:11px;">최종 공포 페이스</span><br><b style="font-size:15.5px; color:#FBBF24;">{pace_full_p:.1f} P</b> <span style="font-size:11px; color:#64748B;">(목표 {ms_full_g+ms_full_a:.1f}P)</span></div>
        </div>
    </div>
    """
    render_copyable_infographic(ms_board_html, filename=f"midseason_{ms_name}_{ms_curr_r}R", height=900)

    with st.expander("📋 [블로그/카페 본문용] 시즌 중 라운드별 중간 점검 텍스트 메모장 복사", expanded=True):
        memo_txt = (
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"⏱️ [{ms_curr_r}R / {ms_total_r}R 중간 점검] {ms_name} ({ms_team_def} · 진행률 {prog_ratio*100:.1f}%)\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"• 현재 라운드 성적 : {ms_act_m:,}분 출전 | {ms_act_g}골(xG {ms_act_xg:.2f}) · {ms_act_a}도움(xA {ms_act_xa:.2f}) | 슈팅 {ms_act_sh}회 · 기회창출 {ms_act_ch}회 | 평점 ★{ms_act_r:.2f}\n"
            f"• {ms_curr_r}R 시점 기대치 : {int(exp_now_m):,}분 출전 | {exp_now_g:.1f}골 · {exp_now_a:.1f}도움 (공격P {p_diff_now:+.1f}P 격차)\n"
            f"• {ms_total_r}R 완주 환산 페이스 : 최종 {pace_full_m:,}분 · {pace_full_g:.1f}골 {pace_full_a:.1f}도움 ({pace_full_p:.1f}P) 페이스\n"
            f"• 중간 점검 평점 : ★ {in_season_score:.2f} / 10.00 ({ms_verdict})\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
        )
        st.code(memo_txt, language="text")

# ================= TAB 6: 과거 선수 대조 & 영입 후보 A vs B 비교 시뮬레이터 =================
with tab6:
    st.subheader("👥 과거 선수 1:1 대조 & 영입 후보 A vs B 즉석 동시 비교 시뮬레이터")

    def calc_pos_custom_metric(pos_text, p90_xg_xa, duels_avg_pct, p90_tkl, pass_pct, gk_prev, gk_cs_or_saves):
        eff_p90_tkl = p90_tkl / 6.5 if p90_tkl > 4.5 else p90_tkl
        if any(k in pos_text for k in ["GK", "골키퍼"]):
            idx = int(round(min(98, max(45, 70 + gk_prev * 4.5 + gk_cs_or_saves * 0.4))))
            return "선방·골문 지배력", idx, f"득점차단 {gk_prev:+.2f}"
        elif any(k in pos_text for k in ["CB", "RB", "LB", "WB", "CM", "CDM", "센터백", "풀백", "윙백", "중앙", "수비형", "미드필더"]):
            raw_sc = (duels_avg_pct - 45.0) * 1.15 + (eff_p90_tkl * 11.5) + max(0.0, (pass_pct - 75.0) * 0.5) + 46.0
            idx = int(round(min(98, max(45, raw_sc))))
            return "수비·경합 지배력", idx, f"경합 {duels_avg_pct:.1f}% · 태클 {eff_p90_tkl:.2f}"
        else:
            idx = int(round(min(98, max(45, p90_xg_xa * 95.0 + 42.0))))
            return "90분당 공격생산력", idx, f"90분당 xG+xA {p90_xg_xa:.2f}"

    bench_mode = st.radio(
        "비교 분석 모드 선택",
        [
            "⚖️ 영입 후보 A vs 후보 B 즉석 동시 비교 시뮬레이터 (포지션 맞춤형 스탯 자동 적용)",
            "🗂️ 신규 분석 선수 (1번 탭) vs 구글 시트 과거 저장 선수 1:1 대조 (Historical Head-to-Head)"
        ],
        horizontal=True, key="tab6_mode_radio"
    )
    st.markdown("---")

    p_curr_name = player_name.strip() if player_name.strip() else "영입 후보 A (1번 탭)"
    p_curr_age = int(player_age)
    p_curr_pos = main_position.split(" (")[0]
    p_curr_fee = float(calc_actual_fee) if calc_actual_fee > 0 else 5000.0
    p_curr_score = float(final_deal_score) if final_deal_score > 0 else 7.50
    p_curr_mins_p90 = (st.session_state["f_mins"] / 90.0) if st.session_state["f_mins"] > 0 else 1.0
    p_curr_p90 = (st.session_state["f_xg"] + st.session_state["f_xa"]) / p_curr_mins_p90
    p_curr_tkl_p90 = normalize_tackle_input(st.session_state.get("f_tackles", 24)) / p_curr_mins_p90
    p_curr_duels = (st.session_state.get("f_duels_pct", 62.4) + st.session_state.get("f_aerial_pct", 65.8)) / 2.0
    p_curr_pass = st.session_state.get("f_pass_pct", 88.2)
    p_curr_gk_prev = st.session_state.get("f_gk_prevented", 2.45)
    p_curr_gk_cs = st.session_state.get("f_gk_cs", 10)
    p_curr_rating = float(st.session_state["f_rating"])

    a_axis_label, a_pos_metric_idx, a_stat_summary = calc_pos_custom_metric(
        main_position, p_curr_p90, p_curr_duels, p_curr_tkl_p90, p_curr_pass, p_curr_gk_prev, p_curr_gk_cs
    )

    if "후보 A vs 후보 B" in bench_mode:
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown(f"##### 🔵 **후보 A: {p_curr_name}** *(1번·2번 탭 자동 연동)*")
            st.write(f"- **나이 / 포지션**: 만 `{p_curr_age}세` / `{p_curr_pos}` | **리그**: `{selling_league.split(' (')[0]}`")
            st.write(f"- **산출 적정가**: `{fmt_tm_kor(fair_value)}` vs **요구액**: `{fmt_tm_kor(p_curr_fee)}` (`{overpay_pct:+.1f}%`)")
            st.write(f"- **포지션 핵심 지표 ({a_axis_label})**: `{a_stat_summary}` (지수 `{a_pos_metric_idx}점`)")
            st.write(f"- **최종 거래 평점**: **`★ {p_curr_score:.2f} / 10.00`**")

        with col_b:
            st.markdown("##### 🟠 **후보 B: 비교 대상 타겟 스펙 입력**")
            b_c1, b_c2, b_c3 = st.columns([2, 1, 1])
            with b_c1: b_name = st.text_input("후보 B 이름", value="영입 후보 B", key="sim_b_name")
            with b_c2: b_age = st.number_input("후보 B 나이(만)", 15, 45, value=24, key="sim_b_age")
            with b_c3: b_pos_full = st.selectbox("후보 B 포지션", list(POSITION_WEIGHTS.keys()), index=list(POSITION_WEIGHTS.keys()).index(main_position), key="sim_b_pos")

            b_c4, b_c5, b_c6, b_c7 = st.columns(4)
            with b_c4: b_from_l = st.selectbox("후보 B 리그", list(LEAGUE_WEIGHTS.keys()), index=0, key="sim_b_league")
            with b_c5: b_contract = st.selectbox("후보 B 계약", list(CONTRACT_WEIGHTS.keys()), index=2, key="sim_b_contract")
            with b_c6: b_tm = st.number_input("후보 B TM가치(만€)", 0, 30000, value=4500, step=100, key="sim_b_tm")
            with b_c7: b_fee = st.number_input("후보 B 요구액(만€)", 0, 30000, value=5500, step=100, key="sim_b_fee")

            b_is_gk = "GK" in b_pos_full
            b_is_def_mid = any(k in b_pos_full for k in ["CB", "RB/LB", "CM/CDM"])

            if b_is_gk:
                b_c8, b_c9, b_c10 = st.columns(3)
                with b_c8: b_rating = st.number_input("후보 B FotMob 평점", 5.0, 10.0, value=7.15, step=0.01, key="sim_b_rating_gk")
                with b_c9: b_gk_prev = st.number_input("후보 B 득점 차단", -15.0, 25.0, value=2.0, step=0.1, key="sim_b_gk_prev")
                with b_c10: b_gk_cs = st.number_input("후보 B 클린시트", 0, 35, value=10, step=1, key="sim_b_gk_cs")
                b_p90, b_duels, b_tkl_p90, b_pass = 0.0, 60.0, 0.0, 80.0
            elif b_is_def_mid:
                b_c8, b_c9, b_c10, b_c11 = st.columns(4)
                with b_c8: b_rating = st.number_input("후보 B FotMob 평점", 5.0, 10.0, value=7.20, step=0.01, key="sim_b_rating_dm")
                with b_c9: b_duels = st.number_input("후보 B 평균 경합승률(%)", 30.0, 90.0, value=63.0, step=0.5, key="sim_b_duels")
                with b_c10: b_tkl_p90 = st.number_input("후보 B 90분당 태클(또는 수비행동)", 0.0, 30.0, value=1.80, step=0.1, key="sim_b_tkl")
                with b_c11: b_pass = st.number_input("후보 B 패스 성공률(%)", 50.0, 98.0, value=87.5, step=0.5, key="sim_b_pass")
                b_p90, b_gk_prev, b_gk_cs = 0.20, 0.0, 0
            else:
                b_c8, b_c9 = st.columns(2)
                with b_c8: b_rating = st.number_input("후보 B 직전 FotMob 평점", 5.0, 10.0, value=7.25, step=0.01, key="sim_b_rating")
                with b_c9: b_p90 = st.number_input("후보 B 90분당 xG+xA", 0.0, 2.5, value=0.55, step=0.05, key="sim_b_p90")
                b_duels, b_tkl_p90, b_pass, b_gk_prev, b_gk_cs = 55.0, 0.8, 82.0, 0.0, 0

        b_lw = get_valuation_league_weight(b_from_l)
        b_raw_lw = LEAGUE_WEIGHTS[b_from_l]
        b_aw = get_positional_age_weight(b_age, b_pos_full)
        b_cw = CONTRACT_WEIGHTS[b_contract]
        b_pw = POSITION_WEIGHTS[b_pos_full]
        eff_b_tkl = b_tkl_p90 / 6.5 if b_tkl_p90 > 4.5 else b_tkl_p90

        if b_is_gk:
            b_opta_w = 1.06 if (b_rating >= 7.35 or b_gk_prev >= 3.5) else (1.03 if (b_rating >= 7.05 or b_gk_prev >= 1.5) else (1.00 if b_rating >= 6.75 else 0.97))
        elif b_is_def_mid:
            b_opta_w = 1.06 if (b_rating >= 7.35 or (b_duels >= 64.0 and eff_b_tkl >= 1.6)) else (1.03 if (b_rating >= 7.08 or (b_duels >= 58.0 and eff_b_tkl >= 1.1)) else (1.00 if b_rating >= 6.75 else 0.97))
        else:
            b_opta_w = 1.06 if (b_rating >= 7.45 or b_p90 >= 0.75) else (1.03 if (b_rating >= 7.15 or b_p90 >= 0.50) else (1.00 if b_rating >= 6.80 else 0.97))

        b_fair = b_tm * b_lw * b_aw * club_w * b_cw * b_pw * b_opta_w * season_factor
        b_diff = b_fee - b_fair
        b_overpay = (b_diff / b_fair * 100.0) if b_fair > 0 else 0.0

        b_val_delta = max(-3.5, min(2.5, -(b_overpay / 20.0)))
        b_rat_delta = max(-0.8, min(1.0, (b_rating - 7.00) * 1.5))
        b_age_delta = max(-0.8, min(0.8, (b_aw - 1.00) * 3.2))
        b_score = round(max(1.00, min(10.00, 7.50 + b_val_delta + b_rat_delta + b_age_delta)), 2)
        b_pos_short = b_pos_full.split(" (")[0]

        b_axis_label, b_pos_metric_idx, b_stat_summary = calc_pos_custom_metric(
            b_pos_full, b_p90, b_duels, eff_b_tkl, b_pass, b_gk_prev, b_gk_cs
        )
        radar_4th_label = a_axis_label if a_axis_label == b_axis_label else "포지션 핵심기여도"

        winner_str = f"🏆 최종 추천 타겟: {p_curr_name} (평점 +{p_curr_score - b_score:.2f}점 우위)" if p_curr_score > b_score else (f"🏆 최종 추천 타겟: {b_name} (평점 +{b_score - p_curr_score:.2f}점 우위)" if b_score > p_curr_score else "⚖️ 두 후보의 종합 거래 평점이 동률입니다.")

        ab_cats = ['거래 평점', '가성비 지수', 'FotMob 평점', radar_4th_label, '나이 포텐셜', '리그 경쟁력']
        a_radar = [int(round(p_curr_score * 10)), int(round(max(45, min(98, 78 - overpay_pct * 0.7)))), int(round(max(50, min(98, (p_curr_rating - 6.0) * 22 + 52)))), a_pos_metric_idx, to_public_index(age_w, 0.72, 1.25), to_public_index(raw_stat_league_w, 0.45, 1.00)]
        b_radar = [int(round(b_score * 10)), int(round(max(45, min(98, 78 - b_overpay * 0.7)))), int(round(max(50, min(98, (b_rating - 6.0) * 22 + 52)))), b_pos_metric_idx, to_public_index(b_aw, 0.72, 1.25), to_public_index(b_raw_lw, 0.45, 1.00)]
        svg_ab_radar = build_svg_radar(ab_cats, a_radar, color_a="#38BDF8", values_b=b_radar, color_b="#F97316", size=330)
        donut_a = build_svg_donut_ring(p_curr_score, 10.0, "#38BDF8", "CANDIDATE A", size=100)
        donut_b = build_svg_donut_ring(b_score, 10.0, "#F97316", "CANDIDATE B", size=100)

        tab6_ab_board_html = f"""
        <div style="text-align:center; background:linear-gradient(90deg, rgba(16,185,129,0.12), rgba(16,185,129,0.28), rgba(16,185,129,0.12)); border:1px solid #10B981; border-radius:12px; padding:12px; font-size:18px; font-weight:900; color:#34D399; margin-bottom:16px;">
            {winner_str}
        </div>
        <div style="display:grid; grid-template-columns: 1fr 1.15fr 1fr; gap:14px; align-items:center;">
            <div class="glass-panel" style="border-top:3px solid #38BDF8; padding:18px; text-align:center;">
                <div style="font-size:11px; color:#38BDF8; font-weight:900;">🔵 CANDIDATE A</div>
                <div style="font-size:23px; font-weight:900; color:#FFFFFF; margin-top:4px;">{p_curr_name}</div>
                <div style="font-size:12px; color:#94A3B8; margin-bottom:12px;">만 {p_curr_age}세 · {p_curr_pos}<br>{selling_league.split(' (')[0]}</div>
                <div style="margin-bottom:10px;">{donut_a}</div>
                <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px; margin-bottom:6px;">적정가: <b style="color:#10B981;">{fmt_tm_kor(fair_value)}</b></div>
                <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px; margin-bottom:6px;">요구액: <b style="color:#38BDF8;">{fmt_tm_kor(p_curr_fee)}</b> ({overpay_pct:+.1f}%)</div>
                <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px;">직전 ★{p_curr_rating:.2f} | {a_stat_summary}</div>
            </div>
            <div class="glass-panel" style="padding:12px; text-align:center;">
                <div style="font-size:13.5px; font-weight:900; color:#F8FAFC; margin-bottom:4px;">⚔️ 포지션 맞춤형 6각형 맞대결</div>
                {svg_ab_radar}
            </div>
            <div class="glass-panel" style="border-top:3px solid #F97316; padding:18px; text-align:center;">
                <div style="font-size:11px; color:#F97316; font-weight:900;">🟠 CANDIDATE B</div>
                <div style="font-size:23px; font-weight:900; color:#FFFFFF; margin-top:4px;">{b_name}</div>
                <div style="font-size:12px; color:#94A3B8; margin-bottom:12px;">만 {b_age}세 · {b_pos_short}<br>{b_from_l.split(' (')[0]}</div>
                <div style="margin-bottom:10px;">{donut_b}</div>
                <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px; margin-bottom:6px;">적정가: <b style="color:#10B981;">{fmt_tm_kor(b_fair)}</b></div>
                <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px; margin-bottom:6px;">요구액: <b style="color:#F97316;">{fmt_tm_kor(b_fee)}</b> ({b_overpay:+.1f}%)</div>
                <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px;">직전 ★{b_rating:.2f} | {b_stat_summary}</div>
            </div>
        </div>
        """
        render_copyable_infographic(tab6_ab_board_html, filename=f"matchup_{p_curr_name}_vs_{b_name}", height=590)

    else:
        if history_df.empty or "선수명" not in history_df.columns:
            st.info("💡 아직 구글 시트에 누적된 과거 이적 데이터가 없습니다.")
        else:
            past_player_names = [str(n).strip() for n in history_df["선수명"].dropna().unique() if str(n).strip() not in ["", "nan"]]
            if past_player_names:
                selected_past_player = st.selectbox("과거 비교 대상 선수 선택", past_player_names, index=0, key="bench_player_select")
                pt_dict = history_df[history_df["선수명"] == selected_past_player].iloc[-1].to_dict()

                t_name, t_season = str(pt_dict.get("선수명", "선수")), str(pt_dict.get("이적시즌", "26/27"))
                t_age, t_pos = int(find_val(pt_dict, ["나이"], 25)), str(pt_dict.get("포지션", "CB"))
                t_fee, t_fair = float(find_val(pt_dict, ["실제이적료", "이적료"], 0.0)), float(find_val(pt_dict, ["산출적정가", "적정가"], 0.0))
                t_score = float(find_val(pt_dict, ["이적평점"], 7.50))
                t_xg, t_xa = float(find_val(pt_dict, ["이전_xg", "직전_xg", "xg"], 0.0)), float(find_val(pt_dict, ["이전_xa", "직전_xa", "xa"], 0.0))
                t_mins = float(find_val(pt_dict, ["이전_출전시간", "직전_출전시간", "출전시간"], 2500.0))
                t_rating = float(find_val(pt_dict, ["이전_FotMob평점", "직전_평점", "이전평점", "FotMob평점"], 7.0))
                t_p90_mins = (t_mins / 90.0) if t_mins > 0 else 1.0
                t_p90 = (t_xg + t_xa) / t_p90_mins
                t_tkl_p90 = normalize_tackle_input(float(find_val(pt_dict, ["이전_태클성공", "직전_태클", "태클", "tackles"], 24.0))) / t_p90_mins
                t_duels = (float(find_val(pt_dict, ["지상경합승률", "duels_pct"], 60.0)) + float(find_val(pt_dict, ["공중볼승률", "aerial_pct"], 60.0))) / 2.0
                t_pass = float(find_val(pt_dict, ["패스성공률", "pass_pct"], 85.0))
                t_gk_prev = float(find_val(pt_dict, ["gk득점차단", "득점차단", "prevented"], 1.5))
                t_gk_cs = float(find_val(pt_dict, ["gk클린시트", "클린시트", "cs"], 10.0))

                t_axis_label, t_pos_metric_idx, t_stat_summary = calc_pos_custom_metric(
                    t_pos, t_p90, t_duels, t_tkl_p90, t_pass, t_gk_prev, t_gk_cs
                )
                h2h_4th_label = a_axis_label if a_axis_label == t_axis_label else "포지션 핵심기여도"

                h2h_cats = ['거래 평점', '이적료 규모', 'FotMob 평점', h2h_4th_label, '나이 적정성', '적정가 가치']
                p_rad = [int(final_deal_score*10), int(min(98, max(45, p_curr_fee/120))), int(min(98, max(50, (p_curr_rating-6)*22+52))), a_pos_metric_idx, int(max(45, min(98, (35-p_curr_age)*5))), int(min(98, max(45, fair_value/120)))]
                t_rad = [int(t_score*10), int(min(98, max(45, t_fee/120))), int(min(98, max(50, (t_rating-6)*22+52))), t_pos_metric_idx, int(max(45, min(98, (35-t_age)*5))), int(min(98, max(45, t_fair/120)))]
                svg_h2h = build_svg_radar(h2h_cats, p_rad, color_a="#38BDF8", values_b=t_rad, color_b="#F97316", size=325)

                h2h_board_html = f"""
                <div style="display:grid; grid-template-columns: 1fr 1.15fr 1fr; gap:14px; align-items:center;">
                    <div class="glass-panel" style="border-top:3px solid #38BDF8; padding:18px; text-align:center;">
                        <div style="font-size:11px; color:#38BDF8; font-weight:800;">🔵 신규 분석 대상</div>
                        <div style="font-size:22px; font-weight:900; color:#FFFFFF; margin-top:4px;">{p_curr_name}</div>
                        <div style="font-size:12px; color:#94A3B8; margin-bottom:12px;">만 {p_curr_age}세 · {p_curr_pos}</div>
                        <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px; margin-bottom:6px;">적정가: <b style="color:#10B981;">{fmt_tm_kor(fair_value)}</b></div>
                        <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px; margin-bottom:6px;">실제액: <b style="color:#38BDF8;">{fmt_tm_kor(p_curr_fee)}</b></div>
                        <div style="background:#090D16; padding:7px; border-radius:8px; font-size:11.5px; color:#CBD5E1;">★{p_curr_rating:.2f} | {a_stat_summary}</div>
                        <div style="font-size:24px; font-weight:900; color:#38BDF8; margin-top:8px;">★ {final_deal_score:.2f}</div>
                    </div>
                    <div class="glass-panel" style="padding:12px; text-align:center;">
                        <div style="font-size:13px; font-weight:900; color:#F8FAFC; margin-bottom:4px;">⚔️ 과거 사례 1:1 6각형 비교</div>
                        {svg_h2h}
                    </div>
                    <div class="glass-panel" style="border-top:3px solid #F97316; padding:18px; text-align:center;">
                        <div style="font-size:11px; color:#F97316; font-weight:800;">🟠 과거 비교 사례 ({t_season})</div>
                        <div style="font-size:22px; font-weight:900; color:#FFFFFF; margin-top:4px;">{t_name}</div>
                        <div style="font-size:12px; color:#94A3B8; margin-bottom:12px;">만 {t_age}세 · {t_pos}</div>
                        <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px; margin-bottom:6px;">적정가: <b style="color:#10B981;">{fmt_tm_kor(t_fair)}</b></div>
                        <div style="background:#090D16; padding:8px; border-radius:8px; font-size:11.5px; margin-bottom:6px;">실제액: <b style="color:#F97316;">{fmt_tm_kor(t_fee)}</b></div>
                        <div style="background:#090D16; padding:7px; border-radius:8px; font-size:11.5px; color:#CBD5E1;">★{t_rating:.2f} | {t_stat_summary}</div>
                        <div style="font-size:24px; font-weight:900; color:#F97316; margin-top:8px;">★ {t_score:.2f}</div>
                    </div>
                </div>
                """
                render_copyable_infographic(h2h_board_html, filename=f"h2h_{p_curr_name}_vs_{t_name}", height=530)

# ================= TAB 7: 구단/리그별 결산 & 전술판 데이터룸 + 협상 손익 영수증 + 포지션/연령 투자 비중 바 =================
with tab7:
    st.subheader("🏆 이적시장 구단별 종합 성적표 · 협상 손익 영수증 · 리그 파워 랭킹 데이터룸")

    if history_df.empty or "이적시즌" not in history_df.columns:
        st.info("💡 아직 구글 시트에 누적된 이적 데이터가 없습니다.")
    else:
        rank_mode = st.radio(
            "분석 모드 선택",
            [
                "🏢 구단별 이적시장 성적표 & 영입 전술판 (Club Report & Tactical Pitch)",
                "🤝 구단 간 협상 손익 영수증 (Buy vs Sell Deal Matchup)",
                "🌍 리그별 / 10대 리그 통합 파워 랭킹 (Power Rankings & Podium)",
                "🛠️ 저장 데이터 조회 · 일괄 밸런스 패치 업데이트 및 삭제 관리"
            ],
            horizontal=True
        )
        st.markdown("---")

        if "구단별" in rank_mode:
            c_rc1, c_rc2 = st.columns(2)
            all_seasons = list(history_df["이적시즌"].dropna().unique())
            with c_rc1: sel_season_club = st.selectbox("조회할 이적 시즌", ["전체 시즌"] + all_seasons, index=0, key="report_season_sel")

            club_filtered_df = history_df if sel_season_club == "전체 시즌" else history_df[history_df["이적시즌"] == sel_season_club]
            to_teams = [str(t).strip() for t in club_filtered_df["이적팀명"].dropna().unique() if str(t).strip() not in ["", "nan"]] if "이적팀명" in club_filtered_df.columns else []
            from_teams = [str(t).strip() for t in club_filtered_df["원소속팀명"].dropna().unique() if str(t).strip() not in ["", "nan"]] if "원소속팀명" in club_filtered_df.columns else []
            all_club_names = sorted(list(set(to_teams + from_teams)))

            if all_club_names:
                with c_rc2: sel_team_name = st.selectbox("조회할 구단(팀) 선택", all_club_names, key="report_team_sel")

                team_in_df = club_filtered_df[club_filtered_df["이적팀명"].astype(str).str.strip() == sel_team_name].copy() if "이적팀명" in club_filtered_df.columns else pd.DataFrame()
                team_out_df = club_filtered_df[club_filtered_df["원소속팀명"].astype(str).str.strip() == sel_team_name].copy() if "원소속팀명" in club_filtered_df.columns else pd.DataFrame()

                total_in_spent = team_in_df["실제이적료(만€)"].astype(float).sum() if not team_in_df.empty and "실제이적료(만€)" in team_in_df.columns else 0.0
                total_out_income = team_out_df["실제이적료(만€)"].astype(float).sum() if not team_out_df.empty and "실제이적료(만€)" in team_out_df.columns else 0.0

                transfer_balance = total_out_income - total_in_spent
                bal_col = "#FBBF24" if transfer_balance >= 0 else "#FB7185"
                bal_type_txt = "판매 흑자" if transfer_balance >= 0 else "영입 적자"

                def get_adjusted_deal_score(row, is_buy_side):
                    recorded_score = float(row.get("이적평점", 7.50))
                    orig_trade_type = str(row.get("거래구분", "IN")).strip()
                    if (is_buy_side and orig_trade_type == "OUT") or (not is_buy_side and orig_trade_type == "IN"):
                        return round(max(1.0, min(10.0, 15.00 - recorded_score)), 2)
                    return recorded_score

                if not team_in_df.empty: team_in_df["이적평점"] = team_in_df.apply(lambda r: get_adjusted_deal_score(r, True), axis=1)
                if not team_out_df.empty: team_out_df["이적평점"] = team_out_df.apply(lambda r: get_adjusted_deal_score(r, False), axis=1)

                all_team_trades = pd.concat([team_in_df, team_out_df])
                if not all_team_trades.empty and "이적평점" in all_team_trades.columns:
                    fees = all_team_trades["실제이적료(만€)"].astype(float)
                    scores = all_team_trades["이적평점"].astype(float)
                    weights = fees.apply(lambda x: max(x, 500.0))
                    weighted_avg_score = (scores * weights).sum() / weights.sum() if fees.sum() > 0 else scores.mean()
                else: weighted_avg_score = 7.50

                if weighted_avg_score >= 8.5: club_grade, cg_col = "💎 S등급 (이적시장 대성공)", "#10B981"
                elif weighted_avg_score >= 7.5: club_grade, cg_col = "🌟 A등급 (매우 훌륭한 이적시장)", "#38BDF8"
                elif weighted_avg_score >= 6.8: club_grade, cg_col = "⚖️ B등급 (준수한 실리 운영)", "#FBBF24"
                elif weighted_avg_score >= 6.0: club_grade, cg_col = "⚠️ C등급 (다소 아쉬운 이적시장)", "#F97316"
                else: club_grade, cg_col = "🚨 D등급 (패닉 / 재정 낭비)", "#EF4444"

                in_avg_sc = float(team_in_df["이적평점"].mean()) if not team_in_df.empty else 7.50
                out_avg_sc = float(team_out_df["이적평점"].mean()) if not team_out_df.empty else 7.50
                in_fair_sum = float(team_in_df["산출적정가(만€)"].astype(float).sum()) if not team_in_df.empty and "산출적정가(만€)" in team_in_df.columns else total_in_spent
                cost_eff_idx = int(min(98, max(50, 78 + ((in_fair_sum - total_in_spent) / max(1500.0, in_fair_sum)) * 45))) if total_in_spent > 0 else 78
                in_avg_age = float(team_in_df["나이"].astype(float).mean()) if not team_in_df.empty and "나이" in team_in_df.columns else 25.0
                youth_idx = int(min(98, max(52, (32.0 - in_avg_age) * 5.2 + 45)))
                squad_depth_idx = int(min(98, max(58, 65 + len(team_in_df) * 6 + len(team_out_df) * 3)))

                if not team_in_df.empty and total_in_spent > 0:
                    top_in_r = team_in_df.loc[team_in_df["실제이적료(만€)"].astype(float).idxmax()]
                    top_in_txt = f"최고지출: {top_in_r.get('선수명','-')} (€{float(top_in_r.get('실제이적료(만€)',0))/100:.1f}m)"
                    fair_gap_v = total_in_spent - in_fair_sum
                    gap_lbl = f"적정가대비 -€{abs(fair_gap_v)/100:.1f}m 절감" if fair_gap_v <= 0 else f"적정가대비 +€{fair_gap_v/100:.1f}m 오버페이"
                    gap_col = "#34D399" if fair_gap_v <= 0 else "#FB7185"
                else:
                    top_in_txt, gap_lbl, gap_col = "유상 영입 없음", "적정가 차액 €0m", "#64748B"

                if not team_out_df.empty:
                    paid_out_cnt = int((team_out_df["실제이적료(만€)"].astype(float) > 0).sum())
                    free_out_cnt = len(team_out_df) - paid_out_cnt
                    out_split_txt = f"유상 매각 {paid_out_cnt}명 · FA/임대 {free_out_cnt}명"
                    if total_out_income > 0:
                        top_out_r = team_out_df.loc[team_out_df["실제이적료(만€)"].astype(float).idxmax()]
                        top_out_txt = f"최고매각: {top_out_r.get('선수명','-')} (€{float(top_out_r.get('실제이적료(만€)',0))/100:.1f}m)"
                    else:
                        top_out_txt = "이적료 수익 없음"
                else:
                    top_out_txt, out_split_txt = "방출 내역 없음", "총 0명 방출"

                self_fund_pct = (total_out_income / total_in_spent * 100.0) if total_in_spent > 0 else (100.0 if total_out_income > 0 else 0.0)
                fund_desc_txt = f"영입자금 자체 조달률 {self_fund_pct:.1f}%"

                if not team_in_df.empty and "나이" in team_in_df.columns:
                    in_ages_s = team_in_df["나이"].astype(float)
                    u23_cnt = int((in_ages_s <= 23).sum())
                    prime_cnt = int(((in_ages_s >= 24) & (in_ages_s <= 28)).sum())
                    vet_cnt = len(team_in_df) - u23_cnt - prime_cnt
                    age_comp_txt = f"U23 영건 {u23_cnt} · 전성기 {prime_cnt}" + (f" · 베테랑 {vet_cnt}" if vet_cnt > 0 else "")
                    if not team_out_df.empty and "나이" in team_out_df.columns:
                        out_avg_age = float(team_out_df["나이"].astype(float).mean())
                        age_diff_v = in_avg_age - out_avg_age
                        age_shift_txt = f"방출 평균({out_avg_age:.1f}세) 대비 {age_diff_v:+.1f}세 변화"
                    else:
                        age_shift_txt = f"총 {len(all_team_trades)}건 이적 거래 완료"
                else:
                    u23_cnt = prime_cnt = vet_cnt = 0
                    age_comp_txt, age_shift_txt = "영입 선수 없음", f"총 {len(all_team_trades)}건 거래 완료"

                # [신규 5번 기능] 포지션별 지출 비중 & 연령대 비중 스택 바 생성
                att_sp = mid_sp = def_sp = gk_sp = 0.0
                if not team_in_df.empty:
                    for _, r_sp in team_in_df.iterrows():
                        f_sp = max(float(r_sp.get("실제이적료(만€)", 0)), 100.0) if total_in_spent == 0 else float(r_sp.get("실제이적료(만€)", 0))
                        p_sp = str(r_sp.get("포지션", ""))
                        if any(k in p_sp for k in ["스트라이커", "센터포워드", "윙어", "공격형", "ST", "CF", "WG", "CAM"]): att_sp += f_sp
                        elif any(k in p_sp for k in ["중앙", "수비형", "미드필더", "CM", "CDM"]): mid_sp += f_sp
                        elif any(k in p_sp for k in ["골키퍼", "GK"]): gk_sp += f_sp
                        else: def_sp += f_sp
                tot_sp_den = max(1.0, att_sp + mid_sp + def_sp + gk_sp)
                p_att_pct = round(att_sp / tot_sp_den * 100.0, 1)
                p_mid_pct = round(mid_sp / tot_sp_den * 100.0, 1)
                p_def_pct = round(def_sp / tot_sp_den * 100.0, 1)
                p_gk_pct = round(max(0.0, 100.0 - p_att_pct - p_mid_pct - p_def_pct), 1)

                tot_in_cnt = max(1, len(team_in_df))
                a_u23_pct = round(u23_cnt / tot_in_cnt * 100.0, 1)
                a_prm_pct = round(prime_cnt / tot_in_cnt * 100.0, 1)
                a_vet_pct = round(max(0.0, 100.0 - a_u23_pct - a_prm_pct), 1)

                squad_diag_bar_html = f"""
                <div class="glass-panel" style="padding:14px 18px; margin-bottom:16px;">
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:18px;">
                        <div>
                            <div style="display:flex; justify-content:space-between; font-size:11.5px; font-weight:800; margin-bottom:6px;">
                                <span style="color:#E2E8F0;">🧩 포지션별 영입 예산 투자 비중</span>
                                <span style="font-size:11px; color:#94A3B8;"><b style="color:#F43F5E;">공격 {p_att_pct:.0f}%</b> · <b style="color:#38BDF8;">중원 {p_mid_pct:.0f}%</b> · <b style="color:#10B981;">수비 {p_def_pct:.0f}%</b> · <b style="color:#FBBF24;">GK {p_gk_pct:.0f}%</b></span>
                            </div>
                            <div style="display:flex; height:11px; border-radius:6px; overflow:hidden; background:#090D16; border:1px solid #1E293B;">
                                <div style="width:{p_att_pct}%; background:#F43F5E;"></div>
                                <div style="width:{p_mid_pct}%; background:#38BDF8;"></div>
                                <div style="width:{p_def_pct}%; background:#10B981;"></div>
                                <div style="width:{p_gk_pct}%; background:#FBBF24;"></div>
                            </div>
                        </div>
                        <div>
                            <div style="display:flex; justify-content:space-between; font-size:11.5px; font-weight:800; margin-bottom:6px;">
                                <span style="color:#E2E8F0;">🎂 영입생 연령대 포트폴리오 비중</span>
                                <span style="font-size:11px; color:#94A3B8;"><b style="color:#34D399;">U-23 영건 {a_u23_pct:.0f}%</b> · <b style="color:#C084FC;">전성기(24~28) {a_prm_pct:.0f}%</b> · <b style="color:#FB923C;">베테랑 {a_vet_pct:.0f}%</b></span>
                            </div>
                            <div style="display:flex; height:11px; border-radius:6px; overflow:hidden; background:#090D16; border:1px solid #1E293B;">
                                <div style="width:{a_u23_pct}%; background:#10B981;"></div>
                                <div style="width:{a_prm_pct}%; background:#A855F7;"></div>
                                <div style="width:{a_vet_pct}%; background:#F97316;"></div>
                            </div>
                        </div>
                    </div>
                </div>
                """

                club_rad_cats = ['영입 타겟 평점', '매각 협상 수완', '영입 가성비 효율', '즉시 전력 보강', '선수단 젊음/포텐', '스쿼드 밸런스']
                club_rad_vals = [
                    int(min(98, max(50, in_avg_sc * 10))),
                    int(min(98, max(50, out_avg_sc * 10))),
                    cost_eff_idx,
                    int(min(98, max(55, weighted_avg_score * 10))),
                    youth_idx,
                    squad_depth_idx
                ]
                svg_club_radar = build_svg_radar(club_rad_cats, club_rad_vals, color_a="#38BDF8", size=295)

                donut_club = build_svg_donut_ring(weighted_avg_score, 10.0, cg_col, "구단 가중평점", size=105)
                donut_cost_eff = build_svg_donut_ring(float(cost_eff_idx), 100.0, "#10B981", "협상 가성비 지수", size=105)
                pitch_html = build_tactical_pitch_html(team_in_df)

                club_rep_logo = resolve_club_logo(sel_team_name)
                club_rep_emblem_html = (
                    f"<div style='width:76px; height:76px; border-radius:18px; background:radial-gradient(circle, rgba(30,41,59,0.95) 0%, rgba(9,13,22,0.98) 100%); border:2px solid #38BDF8; box-shadow:0 0 18px rgba(56,189,248,0.45); display:flex; align-items:center; justify-content:center; padding:8px; margin-right:18px; flex-shrink:0;'>"
                    f"<img src='{club_rep_logo}' style='width:100%; height:100%; object-fit:contain; filter:drop-shadow(0 2px 4px rgba(0,0,0,0.65));'/></div>"
                    if club_rep_logo else
                    f"<div style='width:70px; height:70px; border-radius:18px; background:#0F172A; border:2px solid #38BDF8; display:flex; align-items:center; justify-content:center; font-size:28px; margin-right:16px; flex-shrink:0;'>🛡️</div>"
                )

                in_badges_html = ""
                if not team_in_df.empty:
                    for _, r in team_in_df.iterrows():
                        f_t_name = str(r.get("원소속팀명", "")).strip()
                        fl_saved, _ = extract_logos_from_notes(str(r.get("스카우팅메모", "")))
                        f_logo_b64 = resolve_club_logo(f_t_name, fl_saved)
                        f_img_tag = f"<img src='{f_logo_b64}' style='width:18px; height:18px; object-fit:contain; vertical-align:middle; margin-right:5px;'/>" if f_logo_b64 else "🏟️ "
                        p_fee_v = float(r.get("실제이적료(만€)", 0))
                        p_fair_v = float(r.get("산출적정가(만€)", 0))
                        p_sc_v = float(r.get("이적평점", 7.5))
                        w_sc_bar = int(min(100, max(20, p_sc_v * 10)))
                        in_badges_html += (
                            f"<div style='background:#090D16; border:1px solid #1E293B; border-left:3.5px solid #38BDF8; padding:8px 12px; border-radius:8px; margin-bottom:7px;'>"
                            f"<div style='display:flex; justify-content:space-between; align-items:center; font-size:12px; margin-bottom:4px;'>"
                            f"<span><b>{r.get('선수명','')}</b> <span style='color:#94A3B8; font-size:11px;'>({r.get('포지션','')} · From {f_img_tag}{f_t_name if f_t_name else '원소속'})</span></span>"
                            f"<span><span style='color:#94A3B8; font-size:11px;'>적정 {fmt_tm_kor(p_fair_v)}</span> · <b style='color:#38BDF8;'>{fmt_tm_kor(p_fee_v)}</b> · <b style='color:#FBBF24;'>★{p_sc_v:.2f}</b></span></div>"
                            f"<div style='background:#1E293B; height:5px; border-radius:3px; overflow:hidden;'><div style='width:{w_sc_bar}%; background:linear-gradient(90deg, #0284C7, #38BDF8); height:100%;'></div></div></div>"
                        )
                else:
                    in_badges_html = "<div style='color:#64748B; font-size:12px; padding:8px;'>등록된 영입(IN) 내역이 없습니다.</div>"

                out_badges_html = ""
                if not team_out_df.empty:
                    for _, r in team_out_df.iterrows():
                        t_t_name = str(r.get("이적팀명", "")).strip()
                        _, tl_saved = extract_logos_from_notes(str(r.get("스카우팅메모", "")))
                        t_logo_b64 = resolve_club_logo(t_t_name, tl_saved)
                        t_img_tag = f"<img src='{t_logo_b64}' style='width:18px; height:18px; object-fit:contain; vertical-align:middle; margin-right:5px;'/>" if t_logo_b64 else "🛡️ "
                        p_fee_v = float(r.get("실제이적료(만€)", 0))
                        p_fair_v = float(r.get("산출적정가(만€)", 0))
                        p_sc_v = float(r.get("이적평점", 7.5))
                        w_sc_bar = int(min(100, max(20, p_sc_v * 10)))
                        out_badges_html += (
                            f"<div style='background:#090D16; border:1px solid #1E293B; border-left:3.5px solid #F43F5E; padding:8px 12px; border-radius:8px; margin-bottom:7px;'>"
                            f"<div style='display:flex; justify-content:space-between; align-items:center; font-size:12px; margin-bottom:4px;'>"
                            f"<span><b>{r.get('선수명','')}</b> <span style='color:#94A3B8; font-size:11px;'>({r.get('포지션','')} · To {t_img_tag}{t_t_name if t_t_name else '이적팀'})</span></span>"
                            f"<span><span style='color:#94A3B8; font-size:11px;'>적정 {fmt_tm_kor(p_fair_v)}</span> · <b style='color:#10B981;'>{fmt_tm_kor(p_fee_v)}</b> · <b style='color:#FBBF24;'>★{p_sc_v:.2f}</b></span></div>"
                            f"<div style='background:#1E293B; height:5px; border-radius:3px; overflow:hidden;'><div style='width:{w_sc_bar}%; background:linear-gradient(90deg, #E11D48, #FB7185); height:100%;'></div></div></div>"
                        )
                else:
                    out_badges_html = "<div style='color:#64748B; font-size:12px; padding:8px;'>등록된 방출(OUT) 내역이 없습니다.</div>"

                html_club_board = f"""
                <div class="glass-panel" style="padding:16px 22px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; margin-bottom:16px; gap:12px;">
                    <div style="display:flex; align-items:center;">
                        {club_rep_emblem_html}
                        <div>
                            <div style="font-size:11px; color:#38BDF8; font-weight:800; letter-spacing:1px;">CLUB TRANSFER WINDOW & TACTICAL PITCH REPORT</div>
                            <div style="font-size:28px; font-weight:900; color:#FFFFFF; margin-top:2px;">{sel_team_name} <span style="font-size:15px; color:#94A3B8;">({sel_season_club})</span></div>
                            <div style="font-size:13.5px; font-weight:800; color:{cg_col}; margin-top:4px;">종합 판정: {club_grade}</div>
                        </div>
                    </div>
                    <div style="display:flex; gap:12px;">
                        <div>{donut_club}</div>
                        <div>{donut_cost_eff}</div>
                    </div>
                </div>

                <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; text-align:center; margin-bottom:16px;">
                    <div class="kpi-card" style="border-top:3px solid #38BDF8;">
                        <div style="font-size:11px; color:#94A3B8;">총 영입 지출액 (IN · {len(team_in_df)}명)</div>
                        <div style="font-size:19px; font-weight:900; color:#38BDF8; margin-top:4px;">{fmt_tm_kor(total_in_spent, multiline=True)}</div>
                        <div style="font-size:11px; color:#CBD5E1; font-weight:700; margin-top:4px;">{format_currency_desc(total_in_spent).split(' | ')[0]} · {top_in_txt}</div>
                        <div style="font-size:10.5px; color:{gap_col}; font-weight:800; margin-top:2px;">({gap_lbl})</div>
                    </div>
                    <div class="kpi-card" style="border-top:3px solid #10B981;">
                        <div style="font-size:11px; color:#94A3B8;">총 방출 수익 (OUT · {len(team_out_df)}명)</div>
                        <div style="font-size:19px; font-weight:900; color:#10B981; margin-top:4px;">{fmt_tm_kor(total_out_income, multiline=True)}</div>
                        <div style="font-size:11px; color:#CBD5E1; font-weight:700; margin-top:4px;">{format_currency_desc(total_out_income).split(' | ')[0]} · {top_out_txt}</div>
                        <div style="font-size:10.5px; color:#6EE7B7; font-weight:700; margin-top:2px;">({out_split_txt})</div>
                    </div>
                    <div class="kpi-card" style="border-top:3px solid {bal_col};">
                        <div style="font-size:11px; color:#94A3B8;">이적시장 수지 (Balance)</div>
                        <div style="font-size:19px; font-weight:900; color:{bal_col}; margin-top:4px;">{fmt_tm_kor(transfer_balance, signed=True, multiline=True)}</div>
                        <div style="font-size:11px; color:{bal_col}; font-weight:800; margin-top:4px;">{format_currency_desc(abs(transfer_balance)).split(' | ')[0]} {bal_type_txt}</div>
                        <div style="font-size:10.5px; color:#E2E8F0; font-weight:700; margin-top:2px;">({fund_desc_txt})</div>
                    </div>
                    <div class="kpi-card" style="border-top:3px solid #A855F7;">
                        <div style="font-size:11px; color:#94A3B8;">영입생 평균 연령 & 구성</div>
                        <div style="font-size:20px; font-weight:900; color:#C084FC; margin-top:6px;">만 {in_avg_age:.1f}세</div>
                        <div style="font-size:11px; color:#D8B4FE; font-weight:800; margin-top:6px;">{age_comp_txt}</div>
                        <div style="font-size:10.5px; color:#94A3B8; font-weight:700; margin-top:2px;">({age_shift_txt})</div>
                    </div>
                </div>

                {squad_diag_bar_html}

                <div style="display:grid; grid-template-columns: 0.92fr 1.08fr; gap:14px; margin-bottom:16px; align-items:stretch;">
                    <div class="glass-panel" style="padding:14px; text-align:center; display:flex; flex-direction:column; justify-content:center;">
                        <div style="font-size:13px; font-weight:900; color:#38BDF8; margin-bottom:4px;">💠 {sel_team_name} 이적시장 6각형 밸런스</div>
                        {svg_club_radar}
                    </div>
                    <div class="glass-panel" style="padding:14px;">
                        <div style="font-size:13px; font-weight:900; color:#34D399; margin-bottom:8px;">🏟️ 포지션별 영입생 전술판 배치도 (Tactical Pitch Map)</div>
                        {pitch_html}
                    </div>
                </div>

                <div style="display:grid; grid-template-columns: 1fr 1fr; gap:14px;">
                    <div class="glass-panel" style="padding:14px;">
                        <div style="font-size:13px; font-weight:900; color:#38BDF8; margin-bottom:8px;">🔵 주요 영입 (IN) 상세 명단 & 거래 평점</div>
                        {in_badges_html}
                    </div>
                    <div class="glass-panel" style="padding:14px;">
                        <div style="font-size:13px; font-weight:900; color:#F43F5E; margin-bottom:8px;">🔴 주요 방출 (OUT) 상세 명단 & 매각 평점</div>
                        {out_badges_html}
                    </div>
                </div>
                """
                render_copyable_infographic(html_club_board, filename=f"club_report_{sel_team_name}", height=1060)

        elif "협상 손익 영수증" in rank_mode:
            # [신규 2번 기능] 구단 간 협상 손익 영수증 (Buy vs Sell Deal Matchup)
            c_bs1, c_bs2 = st.columns([1, 2])
            all_s_bs = list(history_df["이적시즌"].dropna().unique())
            with c_bs1: sel_s_bs = st.selectbox("조회할 이적 시즌", ["전체 시즌"] + all_s_bs, index=0, key="bs_season_sel")
            bs_pool_df = history_df if sel_s_bs == "전체 시즌" else history_df[history_df["이적시즌"] == sel_s_bs]
            bs_players = list(bs_pool_df["선수명"].dropna().unique())
            with c_bs2: sel_p_bs = st.selectbox("협상 영수증을 확인할 선수 선택", bs_players, key="bs_player_sel") if bs_players else None

            if sel_p_bs:
                bs_r = bs_pool_df[bs_pool_df["선수명"] == sel_p_bs].iloc[-1].to_dict()
                p_nm_bs = str(bs_r.get("선수명", ""))
                p_age_bs = int(find_val(bs_r, ["나이"], 25))
                p_pos_bs = str(bs_r.get("포지션", "CM"))
                p_tm_bs = float(find_val(bs_r, ["시장가치", "tm"], 4000.0))
                p_fair_bs = float(find_val(bs_r, ["산출적정가", "적정가"], 4500.0))
                p_fee_bs = float(find_val(bs_r, ["실제이적료", "이적료"], 5000.0))
                p_rat_bs = float(find_val(bs_r, ["이전_FotMob평점", "직전_평점", "이전평점", "FotMob평점"], 7.15))
                p_ttype_bs = str(bs_r.get("이적형태", "일반 완전 이적"))
                from_t_bs = str(bs_r.get("원소속팀명", "판매 구단")).strip() or "판매 구단"
                to_t_bs = str(bs_r.get("이적팀명", "영입 구단")).strip() or "영입 구단"
                fl_sv, tl_sv = extract_logos_from_notes(str(bs_r.get("스카우팅메모", "")))
                sell_logo = resolve_club_logo(from_t_bs, fl_sv)
                buy_logo = resolve_club_logo(to_t_bs, tl_sv)

                rec_sc_bs = float(bs_r.get("이적평점", 7.50))
                orig_dir_bs = str(bs_r.get("거래구분", "IN")).strip()
                buy_sc = round(max(1.0, min(10.0, 15.00 - rec_sc_bs)), 2) if orig_dir_bs == "OUT" else rec_sc_bs
                sell_sc = round(max(1.0, min(10.0, 15.00 - rec_sc_bs)), 2) if orig_dir_bs == "IN" else rec_sc_bs

                diff_bs = p_fee_bs - p_fair_bs
                ov_pct_bs = (diff_bs / p_fair_bs * 100.0) if p_fair_bs > 0 else 0.0

                if buy_sc > sell_sc + 0.35:
                    bs_winner = f"🏆 협상 승자: {to_t_bs} (영입 구단 +{buy_sc - sell_sc:.2f}점 우위 · 알짜 영입 성공!)"
                    bs_w_col = "#38BDF8"
                elif sell_sc > buy_sc + 0.35:
                    bs_winner = f"🏆 협상 승자: {from_t_bs} (판매 구단 +{sell_sc - buy_sc:.2f}점 우위 · 거상 매각 성공!)"
                    bs_w_col = "#FBBF24"
                else:
                    bs_winner = f"🤝 협상 결과: {from_t_bs} & {to_t_bs} 상호 윈-윈 (Win-Win Fair Deal)"
                    bs_w_col = "#10B981"

                sell_emblem = f"<div style='width:64px; height:64px; margin:0 auto 8px; border-radius:16px; background:#090D16; border:2px solid #FBBF24; display:flex; align-items:center; justify-content:center; padding:6px;'><img src='{sell_logo}' style='width:100%; height:100%; object-fit:contain;'/></div>" if sell_logo else "<div style='font-size:32px; margin-bottom:6px;'>🏟️</div>"
                buy_emblem = f"<div style='width:64px; height:64px; margin:0 auto 8px; border-radius:16px; background:#090D16; border:2px solid #38BDF8; display:flex; align-items:center; justify-content:center; padding:6px;'><img src='{buy_logo}' style='width:100%; height:100%; object-fit:contain;'/></div>" if buy_logo else "<div style='font-size:32px; margin-bottom:6px;'>🛡️</div>"

                donut_sell = build_svg_donut_ring(sell_sc, 10.0, "#FBBF24", "판매구단 매각평점", size=105)
                donut_buy = build_svg_donut_ring(buy_sc, 10.0, "#38BDF8", "영입구단 영입평점", size=105)

                sell_profit_txt = f"적정가 대비 +{fmt_tm_kor(diff_bs)} 초과 수익 (+{ov_pct_bs:.1f}%)" if diff_bs >= 0 else f"적정가 대비 {fmt_tm_kor(diff_bs, signed=True)} 할인 매각 ({ov_pct_bs:.1f}%)"
                buy_cost_txt = f"적정가 대비 {fmt_tm_kor(abs(diff_bs))} 절감 영입 ({ov_pct_bs:.1f}%)" if diff_bs <= 0 else f"적정가 대비 +{fmt_tm_kor(diff_bs)} 프리미엄 지불 (+{ov_pct_bs:.1f}%)"

                bs_board_html = f"""
                <div style="text-align:center; background:linear-gradient(90deg, rgba(15,23,42,0.9), rgba(30,41,59,0.95), rgba(15,23,42,0.9)); border:1.5px solid {bs_w_col}; border-radius:14px; padding:12px 18px; font-size:18px; font-weight:900; color:{bs_w_col}; margin-bottom:16px;">
                    {bs_winner}
                </div>
                <div style="display:grid; grid-template-columns: 1fr 1.1fr 1fr; gap:14px; align-items:stretch;">
                    <div class="glass-panel" style="border-top:3.5px solid #FBBF24; padding:18px; text-align:center; display:flex; flex-direction:column; justify-content:space-between;">
                        <div>
                            <div style="font-size:11px; color:#FBBF24; font-weight:900; letter-spacing:1px;">📤 SELLING CLUB (방출/매각)</div>
                            <div style="margin-top:8px;">{sell_emblem}</div>
                            <div style="font-size:22px; font-weight:900; color:#FFFFFF;">{from_t_bs}</div>
                            <div style="font-size:11.5px; color:#94A3B8; margin-bottom:10px;">{bs_r.get('원소속리그','')}</div>
                            {donut_sell}
                        </div>
                        <div style="margin-top:10px;">
                            <div style="background:#090D16; padding:9px; border-radius:8px; font-size:12px; margin-bottom:6px; border-left:3px solid #FBBF24;">매각 수입: <b style="color:#FBBF24;">+{fmt_tm_kor(p_fee_bs)}</b></div>
                            <div style="background:#090D16; padding:9px; border-radius:8px; font-size:11.5px; color:#E2E8F0;">{sell_profit_txt}</div>
                        </div>
                    </div>

                    <div class="glass-panel" style="padding:18px; display:flex; flex-direction:column; justify-content:space-between; text-align:center;">
                        <div>
                            <div style="font-size:11px; font-weight:900; color:#10B981; letter-spacing:1px;">🧾 OFFICIAL DEAL RECEIPT</div>
                            <div style="font-size:25px; font-weight:900; color:#FFFFFF; margin-top:4px;">{p_nm_bs}</div>
                            <div style="font-size:12px; color:#94A3B8; margin-top:2px;">만 {p_age_bs}세 · {p_pos_bs} · 직전 ★{p_rat_bs:.2f}</div>
                            <div style="font-size:11.5px; color:#7DD3FC; font-weight:700; margin-top:4px;">[{p_ttype_bs}]</div>
                        </div>
                        <div style="background:#090D16; border:1px solid #1E293B; border-radius:12px; padding:14px; text-align:left; font-size:12.5px; line-height:1.8; margin:12px 0;">
                            <div style="display:flex; justify-content:space-between; border-bottom:1px dashed #1E293B; padding-bottom:4px;">
                                <span style="color:#94A3B8;">TM 기준 시장가치</span><b style="color:#F8FAFC;">{fmt_tm_kor(p_tm_bs)}</b>
                            </div>
                            <div style="display:flex; justify-content:space-between; border-bottom:1px dashed #1E293B; padding:4px 0;">
                                <span style="color:#6EE7B7;">12대 가중치 산출 적정가</span><b style="color:#10B981;">{fmt_tm_kor(p_fair_bs)}</b>
                            </div>
                            <div style="display:flex; justify-content:space-between; border-bottom:1px dashed #1E293B; padding:4px 0;">
                                <span style="color:#7DD3FC;">실제 타결 이적료</span><b style="color:#38BDF8;">{fmt_tm_kor(p_fee_bs)}</b>
                            </div>
                            <div style="display:flex; justify-content:space-between; padding-top:4px;">
                                <span style="color:#FCD34D;">적정가 대비 프리미엄</span><b style="color:{'#FB7185' if diff_bs > 0 else '#34D399'};">{fmt_tm_kor(diff_bs, signed=True)} ({ov_pct_bs:+.1f}%)</b>
                            </div>
                        </div>
                        <div style="font-size:11.5px; color:#94A3B8;">원화 환산: <b style="color:#E2E8F0;">{format_currency_desc(p_fee_bs)}</b></div>
                    </div>

                    <div class="glass-panel" style="border-top:3.5px solid #38BDF8; padding:18px; text-align:center; display:flex; flex-direction:column; justify-content:space-between;">
                        <div>
                            <div style="font-size:11px; color:#38BDF8; font-weight:900; letter-spacing:1px;">📥 BUYING CLUB (영입/보강)</div>
                            <div style="margin-top:8px;">{buy_emblem}</div>
                            <div style="font-size:22px; font-weight:900; color:#FFFFFF;">{to_t_bs}</div>
                            <div style="font-size:11.5px; color:#94A3B8; margin-bottom:10px;">{bs_r.get('이적팀리그','')}</div>
                            {donut_buy}
                        </div>
                        <div style="margin-top:10px;">
                            <div style="background:#090D16; padding:9px; border-radius:8px; font-size:12px; margin-bottom:6px; border-left:3px solid #38BDF8;">영입 지출: <b style="color:#38BDF8;">-{fmt_tm_kor(p_fee_bs)}</b></div>
                            <div style="background:#090D16; padding:9px; border-radius:8px; font-size:11.5px; color:#E2E8F0;">{buy_cost_txt}</div>
                        </div>
                    </div>
                </div>
                """
                render_copyable_infographic(bs_board_html, filename=f"deal_receipt_{p_nm_bs}", height=560)

        elif "리그별" in rank_mode:
            c_rk1, c_rk2 = st.columns(2)
            all_seasons_rk = list(history_df["이적시즌"].dropna().unique())
            with c_rk1: sel_season_rk = st.selectbox("조회할 이적 시즌", ["전체 시즌"] + all_seasons_rk, index=0, key="rk_season_sel")

            league_filtered_df = history_df if sel_season_rk == "전체 시즌" else history_df[history_df["이적시즌"] == sel_season_rk]
            auto_detected_leagues = [str(l).strip() for l in league_filtered_df["이적팀리그"].dropna().unique() if str(l).strip() not in ["", "nan"]] if "이적팀리그" in league_filtered_df.columns else []

            if auto_detected_leagues:
                league_options = ["🌐 [전체 10개 리그 통합 순위표 (All Leagues)]"] + sorted(auto_detected_leagues)
                with c_rk2: sel_league_name = st.selectbox("조회할 리그 범위 선택", league_options, key="rk_league_sel")

                is_all_leagues = "전체 10개 리그" in sel_league_name
                l_target_df = league_filtered_df if is_all_leagues else league_filtered_df[league_filtered_df["이적팀리그"] == sel_league_name]
                if "이적팀명" in l_target_df.columns:
                    l_target_df = l_target_df[l_target_df["이적팀명"].notnull() & (l_target_df["이적팀명"].astype(str).str.strip() != "")]

                if not l_target_df.empty:
                    unique_teams = sorted(list(l_target_df["이적팀명"].astype(str).str.strip().unique()))
                    team_stat_rows = []

                    def get_adj_score(r, is_buy):
                        rec = float(r.get("이적평점", 7.50))
                        orig = str(r.get("거래구분", "IN")).strip()
                        return round(max(1.0, min(10.0, 15.00 - rec)), 2) if (is_buy and orig == "OUT") or (not is_buy and orig == "IN") else rec

                    for t_name in unique_teams:
                        in_trades = l_target_df[l_target_df["이적팀명"].astype(str).str.strip() == t_name].copy()
                        out_trades = league_filtered_df[league_filtered_df["원소속팀명"].astype(str).str.strip() == t_name].copy() if "원소속팀명" in league_filtered_df.columns else pd.DataFrame()
                        in_spent = in_trades["실제이적료(만€)"].astype(float).sum() if not in_trades.empty and "실제이적료(만€)" in in_trades.columns else 0.0
                        out_income = out_trades["실제이적료(만€)"].astype(float).sum() if not out_trades.empty and "실제이적료(만€)" in out_trades.columns else 0.0
                        if not in_trades.empty: in_trades["이적평점"] = in_trades.apply(lambda r: get_adj_score(r, True), axis=1)
                        if not out_trades.empty: out_trades["이적평점"] = out_trades.apply(lambda r: get_adj_score(r, False), axis=1)

                        all_trades = pd.concat([in_trades, out_trades])
                        if not all_trades.empty and "이적평점" in all_trades.columns:
                            fees = all_trades["실제이적료(만€)"].astype(float)
                            scores = all_trades["이적평점"].astype(float)
                            weights = fees.apply(lambda x: max(x, 500.0))
                            w_score = (scores * weights).sum() / weights.sum() if fees.sum() > 0 else scores.mean()
                        else: w_score = 7.50

                        t_league_label = str(in_trades["이적팀리그"].iloc[0]).strip() if not in_trades.empty and "이적팀리그" in in_trades.columns else ""
                        bal_raw = int(out_income - in_spent)
                        fund_r = round((out_income / in_spent * 100.0), 1) if in_spent > 0 else (100.0 if out_income > 0 else 0.0)
                        team_stat_rows.append({"이적팀명": t_name, "소속리그": t_league_label, "가중이적평점": round(w_score, 2), "영입(IN)": len(in_trades), "방출(OUT)": len(out_trades), "총영입액": fmt_tm_kor(in_spent), "총방출액": fmt_tm_kor(out_income), "이적수지(Balance)": fmt_tm_kor(bal_raw, signed=True), "자금조달률(%)": f"{fund_r}%", "_in_raw": int(in_spent), "_out_raw": int(out_income), "_bal_raw": bal_raw})

                    ranked_df = pd.DataFrame(team_stat_rows).sort_values(by="가중이적평점", ascending=False).reset_index(drop=True)
                    ranked_df.index = ranked_df.index + 1
                    title_prefix = "유럽 전체 10개 리그 통합" if is_all_leagues else sel_league_name
                    best_deal_row = l_target_df.sort_values(by="이적평점", ascending=False).iloc[0]
                    worst_deal_row = l_target_df.sort_values(by="이적평점", ascending=True).iloc[0]

                    podium_cards_html = ""
                    podium_cnt = min(3, len(ranked_df))
                    medals = [("🥇 1ST PLACE", "#FBBF24"), ("🥈 2ND PLACE", "#94A3B8"), ("🥉 3RD PLACE", "#F97316")]
                    for p_idx in range(podium_cnt):
                        p_row = ranked_df.iloc[p_idx]
                        m_lbl, m_col = medals[p_idx]
                        p_t_nm = p_row["이적팀명"]
                        p_logo_b64 = resolve_club_logo(p_t_nm)
                        p_logo_box = (
                            f"<div style='width:58px; height:58px; margin:6px auto; border-radius:14px; background:#090D16; border:1.5px solid {m_col}; display:flex; align-items:center; justify-content:center; padding:6px;'>"
                            f"<img src='{p_logo_b64}' style='width:100%; height:100%; object-fit:contain; filter:drop-shadow(0 2px 4px rgba(0,0,0,0.65));'/></div>"
                            if p_logo_b64 else
                            f"<div style='width:54px; height:54px; margin:6px auto; border-radius:14px; background:#090D16; border:1.5px solid {m_col}; display:flex; align-items:center; justify-content:center; font-size:22px;'>🏆</div>"
                        )
                        p_donut = build_svg_donut_ring(float(p_row["가중이적평점"]), 10.0, m_col, "가중 평점", size=88)
                        p_bal_v = p_row["_bal_raw"]
                        p_bal_col = "#FBBF24" if p_bal_v >= 0 else "#FB7185"
                        podium_cards_html += f"""
                        <div class="glass-panel" style="padding:14px; text-align:center; border-top:3.5px solid {m_col};">
                            <div style="font-size:11px; font-weight:900; color:{m_col}; letter-spacing:0.5px;">{m_lbl}</div>
                            {p_logo_box}
                            <div style="font-size:18px; font-weight:900; color:#FFFFFF;">{p_t_nm}</div>
                            <div style="font-size:11px; color:#94A3B8; margin-bottom:6px;">{p_row['소속리그']} · IN {p_row['영입(IN)']} / OUT {p_row['방출(OUT)']}</div>
                            {p_donut}
                            <div style="background:#090D16; padding:6px 8px; border-radius:8px; font-size:11.5px; margin-top:8px; color:#CBD5E1;">
                                이적수지 <b style="color:{p_bal_col};">{fmt_tm_kor(p_bal_v, signed=True)}</b>
                            </div>
                        </div>
                        """

                    max_club_spend = max(1500.0, float(ranked_df["_in_raw"].max()) if not ranked_df.empty else 5000.0)
                    rk_rows_html = ""
                    for rk_i, (_, rk_r) in enumerate(ranked_df.head(10).iterrows(), start=1):
                        w_bar = int(min(100, max(20, rk_r["가중이적평점"] * 10)))
                        w_sp_bar = int(min(100, max(8, float(rk_r["_in_raw"]) / max_club_spend * 100)))
                        t_nm = rk_r["이적팀명"]
                        l_nm = rk_r["소속리그"]
                        in_c = rk_r["영입(IN)"]
                        out_c = rk_r["방출(OUT)"]
                        in_sp = rk_r["_in_raw"]
                        out_inc = rk_r["_out_raw"]
                        bal_v = rk_r["_bal_raw"]
                        rk_bal_col = "#FBBF24" if bal_v >= 0 else "#FB7185"
                        w_sc = rk_r["가중이적평점"]
                        rk_logo = resolve_club_logo(t_nm)
                        rk_logo_img = f"<img src='{rk_logo}' style='width:22px; height:22px; object-fit:contain; vertical-align:middle; margin-right:7px; filter:drop-shadow(0 1px 2px rgba(0,0,0,0.6));'/>" if rk_logo else "🛡️ "
                        rk_rows_html += (
                            f"<div style='background:#090D16; border:1px solid #1E293B; padding:10px 14px; border-radius:10px; margin-bottom:7px;'>"
                            f"<div style='display:flex; justify-content:space-between; align-items:center; font-size:12.5px; margin-bottom:5px; flex-wrap:wrap; gap:6px;'>"
                            f"<span><b style='color:#38BDF8;'>{rk_i:02d}위.</b> {rk_logo_img}<b style='color:#FFFFFF; font-size:14px;'>{t_nm}</b> <span style='font-size:11px; color:#94A3B8;'>({l_nm} · IN {in_c} / OUT {out_c})</span></span>"
                            f"<span><span style='font-size:11px; color:#94A3B8;'>영입 {fmt_tm_kor(in_sp)} / 방출 {fmt_tm_kor(out_inc)}</span> &nbsp;|&nbsp; 이적수지 <b style='color:{rk_bal_col};'>{fmt_tm_kor(bal_v, signed=True)}</b> &nbsp;|&nbsp; <b style='color:#10B981; font-size:14px;'>★ {w_sc:.2f}</b></span></div>"
                            f"<div style='display:grid; grid-template-columns:1.2fr 0.8fr; gap:8px;'>"
                            f"<div style='background:#1E293B; height:6px; border-radius:3px; overflow:hidden;'><div style='width:{w_bar}%; background:linear-gradient(90deg, #0284C7, #10B981); height:100%;'></div></div>"
                            f"<div style='background:#1E293B; height:6px; border-radius:3px; overflow:hidden;'><div style='width:{w_sp_bar}%; background:linear-gradient(90deg, #6366F1, #A855F7); height:100%;'></div></div>"
                            f"</div></div>"
                        )

                    best_club_logo = resolve_club_logo(str(best_deal_row.get("이적팀명", "")))
                    worst_club_logo = resolve_club_logo(str(worst_deal_row.get("이적팀명", "")))
                    b_logo_tag = f"<img src='{best_club_logo}' style='width:20px; height:20px; object-fit:contain; vertical-align:middle; margin-right:5px;'/>" if best_club_logo else ""
                    w_logo_tag = f"<img src='{worst_club_logo}' style='width:20px; height:20px; object-fit:contain; vertical-align:middle; margin-right:5px;'/>" if worst_club_logo else ""

                    rk_board_html = f"""
                    <div class="glass-panel" style="padding:16px 20px; display:flex; justify-content:space-between; align-items:center; margin-bottom:16px;">
                        <div>
                            <div style="font-size:11px; font-weight:900; color:#38BDF8; letter-spacing:1px;">TRANSFER WINDOW POWER RANKINGS & CHAMPIONSHIP PODIUM</div>
                            <div style="font-size:24px; font-weight:900; color:#FFFFFF; margin-top:2px;">🏆 {title_prefix} 이적시장 파워 랭킹 ({sel_season_rk})</div>
                        </div>
                        <div style="background:rgba(16,185,129,0.15); border:1px solid #10B981; color:#34D399; font-size:12px; font-weight:800; padding:6px 14px; border-radius:20px;">총 {len(ranked_df)}개 구단 분석 완료</div>
                    </div>

                    <div style="display:grid; grid-template-columns:repeat({podium_cnt}, 1fr); gap:12px; margin-bottom:16px;">
                        {podium_cards_html}
                    </div>

                    <div class="glass-panel" style="padding:14px 16px; margin-bottom:14px;">
                        <div style="display:flex; justify-content:space-between; font-size:12px; font-weight:800; color:#94A3B8; margin-bottom:8px;">
                            <span>📊 구단별 이적시장 파워 랭킹 TOP 10 (이적수지: 🟡+흑자 / 🌹-지출)</span>
                            <span>좌측 바: 구단 가중 평점(청록) &nbsp;|&nbsp; 우측 바: 총 영입 지출 규모(보라)</span>
                        </div>
                        {rk_rows_html}
                    </div>

                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px;">
                        <div style="background:rgba(6,78,59,0.55); border:1px solid #10B981; border-radius:12px; padding:11px 15px; font-size:12px;">
                            💎 <b>최고의 영입:</b> {b_logo_tag}<b>{best_deal_row.get('선수명','-')}</b> ({best_deal_row.get('이적팀명','-')} · {fmt_tm_kor(best_deal_row.get('실제이적료(만€)',0))}) · <b style="color:#34D399;">★ {float(best_deal_row.get('이적평점',0)):.2f}</b>
                        </div>
                        <div style="background:rgba(69,10,10,0.55); border:1px solid #EF4444; border-radius:12px; padding:11px 15px; font-size:12px;">
                            ⚠️ <b>아쉬운 영입:</b> {w_logo_tag}<b>{worst_deal_row.get('선수명','-')}</b> ({worst_deal_row.get('이적팀명','-')} · {fmt_tm_kor(worst_deal_row.get('실제이적료(만€)',0))}) · <b style="color:#FCA5A5;">★ {float(worst_deal_row.get('이적평점',0)):.2f}</b>
                        </div>
                    </div>
                    """
                    render_copyable_infographic(rk_board_html, filename=f"power_ranking_{title_prefix}", height=960)

                    st.dataframe(ranked_df.drop(columns=["_in_raw", "_out_raw", "_bal_raw"], errors="ignore"), use_container_width=True)

                    if len(ranked_df) >= 2:
                        st.markdown("---")
                        st.markdown("##### 📈 **구단별 이적시장 효율성 매트릭스 (이적수지 Balance vs 가중 평점 4분면)**")
                        scatter_fig = go.Figure()
                        scatter_fig.add_trace(go.Scatter(
                            x=ranked_df["_bal_raw"] / 100.0,
                            y=ranked_df["가중이적평점"],
                            mode="markers+text",
                            text=ranked_df["이적팀명"],
                            textposition="top center",
                            textfont=dict(color="#F8FAFC", size=12),
                            marker=dict(
                                size=np.clip(ranked_df["_in_raw"] / 1500 + 12, 12, 34),
                                color=ranked_df["가중이적평점"],
                                colorscale="RdYlGn",
                                showscale=True,
                                line=dict(color="#FFFFFF", width=1.5),
                                colorbar=dict(title="가중평점")
                            ),
                            hovertemplate="<b>%{text}</b><br>이적수지: %{x:+,.1f}m €<br>가중평점: ★%{y:.2f}<extra></extra>"
                        ))
                        scatter_fig.add_hline(y=7.50, line_dash="dash", line_color="#94A3B8", annotation_text="평점 기준선 (★7.50)", annotation_font_color="#38BDF8")
                        scatter_fig.add_vline(x=0, line_dash="dash", line_color="#94A3B8", annotation_text="손익분기 (Balance €0m)", annotation_font_color="#FBBF24")
                        scatter_fig.update_layout(
                            title=dict(text=f"<b>🌍 {title_prefix} 구단별 이적수지(€m) vs 이적 평점 매트릭스 ({sel_season_rk})</b>", font=dict(size=17, color="#F8FAFC"), x=0.02),
                            paper_bgcolor="#0B0F19", plot_bgcolor="#0B0F19", font=dict(color="#F8FAFC"),
                            xaxis=dict(title="이적시장 수지 (Transfer Balance, 백만 유로 €m) [음수(-) = 영입 지출 / 양수(+) = 판매 흑자]", gridcolor="#1E293B"),
                            yaxis=dict(title="가중 이적 평점 (★ 1~10)", gridcolor="#1E293B"),
                            height=460,
                            margin=dict(l=40, r=40, t=70, b=40)
                        )
                        st.plotly_chart(scatter_fig, use_container_width=True)

        else:
            st.markdown("##### 🔄 [원클릭 일괄 패치] 기존 구글 시트 저장 선수 전체 새 밸런스 기준으로 시트 덮어쓰기")
            st.caption("현재 앱 화면(탭 3·6·7)에는 이미 새 밸런스 패치 공식이 실시간 자동 적용되어 있습니다. 구글 시트 원본 파일에 적힌 적정가·차액·평점 숫자까지 모두 새 기준으로 영구 업데이트하려면 아래 버튼을 누르세요.")
            if st.button("🚀 구글 시트 전체 선수 새 밸런스 패치 기준으로 일괄 재계산 & 영구 덮어쓰기", type="primary", use_container_width=True, key="batch_recalc_sheet_btn"):
                prog_bar = st.progress(0, text="구글 시트 전체 선수 데이터를 새 밸런스 기준으로 업데이트 중입니다...")
                tot_rows = len(history_df)
                ok_cnt = 0
                for idx_b, (_, r_b) in enumerate(history_df.iterrows()):
                    rd_b = r_b.to_dict()
                    recalc_b = recalculate_row_with_new_balance(rd_b)
                    p_nm_b = str(rd_b.get("선수명", "")).strip()
                    s_nm_b = str(rd_b.get("이적시즌", "")).strip()
                    if recalc_b and p_nm_b:
                        b_payload = {
                            "action": "update_existing",
                            "date": str(rd_b.get("일시", datetime.now().strftime("%Y-%m-%d %H:%M"))),
                            "season": s_nm_b, "name": p_nm_b,
                            "nat": str(rd_b.get("국적", "미상")),
                            "age": int(find_val(rd_b, ["나이"], 25)),
                            "pos": str(rd_b.get("포지션", "CM")),
                            "from_league": str(rd_b.get("원소속리그", "EPL")),
                            "buying_tier": str(rd_b.get("영입구단규모", "Tier 2")),
                            "transfer_type": str(rd_b.get("이적형태", "일반 완전 이적")),
                            "tm_val": float(find_val(rd_b, ["시장가치", "tm"], 0.0)),
                            "fee": float(find_val(rd_b, ["실제이적료", "이적료", "fee"], 0.0)),
                            "fair_val": float(recalc_b["fair_val"]),
                            "diff": float(recalc_b["diff"]),
                            "status": str(recalc_b["status"]),
                            "deal_score": float(recalc_b["deal_score"]),
                            "prev_matches": int(find_val(rd_b, ["이전_출전경기", "직전_경기수", "출전경기"], 28)),
                            "prev_mins": int(find_val(rd_b, ["이전_출전시간", "직전_출전시간", "출전시간"], 2200)),
                            "prev_goals": int(find_val(rd_b, ["이전_골", "직전_골", "골"], 0)),
                            "prev_xg": float(find_val(rd_b, ["이전_xg", "직전_xg", "xg"], 0.0)),
                            "prev_assists": int(find_val(rd_b, ["이전_도움", "직전_도움", "도움"], 0)),
                            "prev_xa": float(find_val(rd_b, ["이전_xa", "직전_xa", "xa"], 0.0)),
                            "prev_shots": int(find_val(rd_b, ["이전_총슈팅", "직전_슈팅", "슈팅"], 0)),
                            "prev_sot": int(find_val(rd_b, ["이전_유효슈팅", "직전_유효슈팅", "유효슈팅"], 0)),
                            "prev_chances": int(find_val(rd_b, ["이전_찬스메이킹", "직전_기회창출", "기회창출"], 0)),
                            "prev_dribbles": int(find_val(rd_b, ["이전_성공드리블", "직전_드리블", "드리블"], 0)),
                            "prev_touches_box": int(find_val(rd_b, ["이전_박스터치", "직전_박스터치", "박스터치"], 0)),
                            "prev_tackles": int(find_val(rd_b, ["이전_태클성공", "직전_태클", "태클"], 0)),
                            "prev_rating": float(find_val(rd_b, ["이전_FotMob평점", "직전_평점", "이전평점", "FotMob평점"], 7.0)),
                            "prev_starts": int(find_val(rd_b, ["선발출전", "직전_선발", "선발"], 25)),
                            "prev_big_chances": int(find_val(rd_b, ["빅찬스메이킹", "big_chances"], 0)),
                            "prev_pk": int(find_val(rd_b, ["pk득점", "pk"], 0)),
                            "prev_pass_pct": float(find_val(rd_b, ["패스성공률", "pass_pct"], 85.0)),
                            "prev_duels_pct": float(find_val(rd_b, ["지상경합승률", "duels_pct"], 60.0)),
                            "prev_aerial_pct": float(find_val(rd_b, ["공중볼승률", "aerial_pct"], 60.0)),
                            "to_league": str(rd_b.get("이적팀리그", "EPL")),
                            "proj_mins": int(find_val(rd_b, ["예측출전시간", "proj_mins"], 3000)),
                            "proj_goals": float(find_val(rd_b, ["예측득점", "proj_goals"], 0.0)),
                            "proj_xg": float(find_val(rd_b, ["예측xg", "proj_xg"], 0.0)),
                            "proj_assists": float(find_val(rd_b, ["예측도움", "proj_assists"], 0.0)),
                            "proj_xa": float(find_val(rd_b, ["예측xa", "proj_xa"], 0.0)),
                            "proj_shots": float(find_val(rd_b, ["예측총슈팅", "예측슈팅", "proj_shots"], 0.0)),
                            "proj_sot": float(find_val(rd_b, ["예측유효슈팅", "proj_sot"], 0.0)),
                            "proj_chances": float(find_val(rd_b, ["예측기회창출", "proj_chances"], 0.0)),
                            "proj_dribbles": float(find_val(rd_b, ["예측성공드리블", "예측드리블", "proj_dribbles"], 0.0)),
                            "proj_box": float(find_val(rd_b, ["예측박스터치", "proj_box"], 0.0)),
                            "proj_tackles": float(find_val(rd_b, ["예측태클성공", "예측태클", "proj_tackles"], 0.0)),
                            "proj_rating": float(find_val(rd_b, ["예측평점", "proj_rating"], 7.0)),
                            "notes": str(rd_b.get("스카우팅메모", "")),
                            "from_team": str(rd_b.get("원소속팀명", "")),
                            "to_team": str(rd_b.get("이적팀명", "")),
                            "to_league_name": str(rd_b.get("이적팀리그", "")),
                            "trade_type": str(rd_b.get("거래구분", "IN")),
                            "weekly_wage": float(find_val(rd_b, ["선수주급", "주급", "wage"], 0.0)),
                            "gk_saves": int(find_val(rd_b, ["gk선방", "선방"], 0)),
                            "gk_conceded": int(find_val(rd_b, ["gk실점", "실점"], 0)),
                            "gk_prevented": float(find_val(rd_b, ["gk득점차단", "득점차단"], 0.0)),
                            "gk_cs": int(find_val(rd_b, ["gk클린시트", "클린시트"], 0)),
                            "gk_errors": int(find_val(rd_b, ["gk실수", "실수"], 0)),
                            "gk_claims": int(find_val(rd_b, ["gk공중볼", "공중볼"], 0))
                        }
                        try:
                            r_up = requests.post(GOOGLE_SHEET_WEBAPP_URL, data=json.dumps(b_payload), headers={"Content-Type": "text/plain;charset=utf-8"}, timeout=20, allow_redirects=True)
                            if r_up.status_code in [200, 302]:
                                ok_cnt += 1
                        except Exception:
                            pass
                    prog_bar.progress((idx_b + 1) / max(1, tot_rows), text=f"업데이트 진행 중... ({idx_b + 1}/{tot_rows}명 완료)")
                st.success(f"✅ 총 {ok_cnt}명의 선수 데이터가 새로운 밸런스 패치 기준으로 구글 시트에 완벽히 업데이트되었습니다!")
                st.cache_data.clear()
                st.rerun()

            st.markdown("---")
            del_c1, del_c2 = st.columns(2)
            del_seasons = list(history_df["이적시즌"].dropna().unique())
            with del_c1: sel_del_season = st.selectbox("삭제 대상 이적 시즌 선택", del_seasons, key="del_season_sel")
            del_season_df = history_df[history_df["이적시즌"] == sel_del_season]
            del_players = list(del_season_df["선수명"].dropna().unique()) if "선수명" in del_season_df.columns else []
            with del_c2: sel_del_player = st.selectbox("삭제할 선수 선택", del_players, key="del_player_sel") if del_players else None

            if sel_del_player:
                if st.button(f"🗑️ '{sel_del_player}' 데이터 구글 시트에서 영구 삭제하기", type="primary", use_container_width=True, key="del_exec_btn"):
                    res = requests.post(GOOGLE_SHEET_WEBAPP_URL, data=json.dumps({"action": "delete_row", "season": sel_del_season, "name": sel_del_player}), headers={"Content-Type": "text/plain;charset=utf-8"}, timeout=30, allow_redirects=True)
                    if res.json().get("status") == "success":
                        st.success("✅ 삭제되었습니다!")
                        st.cache_data.clear()
                        st.rerun()

            st.markdown("---")
            csv_backup = history_df.to_csv(index=False).encode("utf-8-sig")
            st.download_button("📥 전체 DB 엑셀(CSV) 백업 다운로드", data=csv_backup, file_name=f"transfer_scouting_db_{datetime.now().strftime('%Y%m%d_%H%M')}.csv", mime="text/csv", use_container_width=True)
            st.dataframe(history_df, use_container_width=True)

_part3_end = True
# ==============================================================================
# [PART 4] 부록: 탭 1~7 데이터 산출 기준 & 알고리즘 공식 가이드북 이미지 생성기 (신규 기능 반영판)
# - 앞선 _part3_end = True 바로 아래에 이어서 붙여넣으시면 작동합니다!
# ==============================================================================
with st.sidebar:
    st.markdown("---")
    show_manual_guide = st.toggle("📖 [공식 매뉴얼] 탭 1~7 산출 기준 설명서 (이미지 저장용)", value=False, key="sb_manual_toggle")

if show_manual_guide:
    st.markdown("---")
    st.subheader("📖 프로페셔널 축구 스카우팅 & 밸류에이션 모델 공식 산출 가이드라인 (탭 1 ~ 탭 7)")
    st.caption("각 탭을 선택하신 뒤 상단의 [📸 초고화질 인포그래픽 이미지 한 번에 복사하기] 또는 [💾 고해상도 PNG 저장] 버튼을 눌러 설명서 이미지로 보관하세요!")

    guide_choice = st.radio(
        "이미지로 저장할 설명서 페이지 선택 (총 7장)",
        [
            "📌 Page 1. [TAB 1] 적정 이적료 12대 가중치 · 3년 리세일 3갈래 시나리오 · 임대/이적 평점 기준",
            "📌 Page 2. [TAB 1] 90종 FM 스카우팅 리포트 & 미니 포지션 맵 기준",
            "📌 Page 3. [TAB 2] FotMob 첫 시즌 성적 예측(Projection) 알고리즘",
            "📌 Page 4. [TAB 3] 과거 유사 이적 사례(Comps) 일치도 산출 기준",
            "📌 Page 5. [TAB 4] 시즌 종료 최종 성적 & 모델 적중률 사후 검증 기준",
            "📌 Page 6. [TAB 5 & 6] 라운드별 중간 점검 & 포지션 맞춤형 A vs B 비교 기준",
            "📌 Page 7. [TAB 7] 구단 가중 평점 · 협상 가성비 · 협상 손익 영수증 · 파워 랭킹 기준"
        ],
        horizontal=False, key="guide_page_radio"
    )

    if "Page 1" in guide_choice:
        g_html = """
        <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; border-left:5px solid #38BDF8;">
            <div style="font-size:11px; font-weight:900; color:#38BDF8; letter-spacing:1px;">OFFICIAL METHODOLOGY GUIDELINE · PAGE 01 / 07</div>
            <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:3px;">💰 [TAB 1] 적정 이적료 12대 가중치 · 3년 리세일 시나리오 · 평점 기준</div>
            <div style="font-size:13px; color:#94A3B8; margin-top:4px;">트랜스퍼마르크트(TM) 기준 시장가치에 12대 현실 변수를 곱연산하여 적정 가치와 3년 후 3갈래 리세일 시나리오를 도출합니다.</div>
        </div>
        <div class="glass-panel" style="padding:16px 20px; margin-bottom:14px;">
            <div style="font-size:14px; font-weight:900; color:#10B981; margin-bottom:8px;">📐 1. 모델 산출 적정가 (Fair Value) & 3년 후 리세일 3갈래 시나리오 공식</div>
            <div style="background:#090D16; border:1px solid #1E293B; padding:12px 16px; border-radius:10px; font-size:13.5px; color:#F8FAFC; font-weight:800; text-align:center;">
                모델 산출 적정가 = TM 시장가치 × (W₁ × W₂ × W₃ × W₄ × W₅ × W₆ × W₇ × W₈ × W₉ × W₁₀ × W₁₁ × W₁₂) × 계절 프리미엄(여름 1.00 / 겨울 1.10)
            </div>
            <div style="font-size:12px; color:#94A3B8; margin-top:8px;">• <b>3년 후 3갈래 리세일 시나리오:</b> 기본 기대치(연령 보존율 × 성장보너스 0.92~1.30x)를 기준으로 <b>🔥대폭발(1.12~1.38x 추가 상승)</b> / <b>⚖️기대치 부합(1.00x)</b> / <b>⚠️부진·부상(0.58x 하락)</b> 시 원금 회수율을 동시 산출합니다.</div>
        </div>
        <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:10px; margin-bottom:14px; font-size:11.5px;">
            <div class="glass-panel" style="padding:12px;"><b style="color:#38BDF8;">01. 원소속 리그 이원화 (W₁)</b><br><span style="color:#CBD5E1;">• 스탯 예측용(2번탭)은 엄격 기준 유지<br>• 이적료 산출 시 타리그 감산폭 50% 완화<br>• 라리가/분데스/세리에: 약 0.96x<br>• 포르투갈/네덜란드/챔피언십: 약 0.89x</span></div>
            <div class="glass-panel" style="padding:12px;"><b style="color:#10B981;">02. 포지션별 나이 커브 (W₂)</b><br><span style="color:#CBD5E1;">• 19세 이하: 1.20~1.25x (초특급 유망주)<br>• 20~23세: 1.10~1.18x (영건 리세일)<br>• 24~27세: 1.05x / 28~29세: 1.00~1.03x<br>• 30~31세: 0.94~0.98x (완만한 감가)</span></div>
            <div class="glass-panel" style="padding:12px;"><b style="color:#C084FC;">03. 영입 구단 티어 (W₃)</b><br><span style="color:#CBD5E1;">• Tier 1 메가클럽: 1.12x (빅클럽 세금)<br>• Tier 2 빅클럽: 1.08x<br>• Tier 3 중상위/EPL: 1.04x<br>• Tier 4/5 중소구단: 1.00x ~ 0.95x</span></div>
            <div class="glass-panel" style="padding:12px;"><b style="color:#FBBF24;">04. 잔여 계약 기간 (W₄)</b><br><span style="color:#CBD5E1;">• 6개월 이하(FA 임박): 0.80x (-20%)<br>• 1년 남음: 0.94x (-6%)<br>• 2년 남음(표준): 1.00x<br>• 3년(1.06x) / 4년 이상(1.12x)</span></div>
            <div class="glass-panel" style="padding:12px;"><b style="color:#F472B6;">05~07. 포지션·멀티·쿼터</b><br><span style="color:#CBD5E1;">• 포지션: ST(1.03)·WG(1.02)·CM/CB(1.00)·FB(0.99)·GK(0.97)<br>• 멀티: 듀얼(1.01)·만능(1.02)<br>• 쿼터: 홈그로운(1.04)·비EU(0.98)</span></div>
            <div class="glass-panel" style="padding:12px;"><b style="color:#2DD4BF;">08~12. 활약·계약·빅매치·부상(1년)·절박성</b><br><span style="color:#CBD5E1;">• FotMob 활약: 0.97x ~ 1.06x<br>• UCL 검증: 최대 1.03x<br>• 직전1년 부상: 철강왕(1.02)~장기부상(0.92)<br>• 구단 절박성: 패닉바이 시 1.08x</span></div>
        </div>
        <div class="glass-panel" style="padding:16px 20px;">
            <div style="font-size:14px; font-weight:900; color:#FBBF24; margin-bottom:8px;">⭐ 2. 거래 평점 (Deal Score · 10점 만점) 산출 및 등급 기준</div>
            <div style="font-size:12px; color:#E2E8F0; line-height:1.6; margin-bottom:10px;">
- <b>출발 기준점:</b> <b>★ 7.50점</b> (적정가 1:1 거래 시 기본점) &nbsp;|&nbsp; <b>괴리율 보정:</b> 영입(IN) 시 오버페이 20%당 <b>-1.0점</b> 감점 (방출 OUT 시 고가 매각 20%당 <b>+1.0점</b> 가산)<br>
- <b>스펙 가감점:</b> 직전 FotMob 평점 보너스((평점-7.0)×1.5, 최대 +1.0점) + 에이징 포텐셜 보정 + 빅매치/메디컬(1년)/쿼터 리스크 보정 합산
            </div>
            <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:8px; text-align:center; font-size:11.5px;">
                <div style="background:#090D16; border-top:3px solid #10B981; padding:8px; border-radius:8px;"><b style="color:#10B981;">💎 S등급</b><br>★ 9.00 ~ 10.0</div>
                <div style="background:#090D16; border-top:3px solid #38BDF8; padding:8px; border-radius:8px;"><b style="color:#38BDF8;">🌟 A등급</b><br>★ 8.00 ~ 8.99</div>
                <div style="background:#090D16; border-top:3px solid #FBBF24; padding:8px; border-radius:8px;"><b style="color:#FBBF24;">⚖️ B등급</b><br>★ 7.00 ~ 7.99</div>
                <div style="background:#090D16; border-top:3px solid #F97316; padding:8px; border-radius:8px;"><b style="color:#F97316;">⚠️ C등급</b><br>★ 6.00 ~ 6.99</div>
                <div style="background:#090D16; border-top:3px solid #EF4444; padding:8px; border-radius:8px;"><b style="color:#EF4444;">🚨 D등급</b><br>★ 6.00 미만</div>
            </div>
        </div>
        """
        render_copyable_infographic(g_html, filename="guide_page1_tab1_valuation", height=780)

    elif "Page 2" in guide_choice:
        g_html = """
        <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; border-left:5px solid #10B981;">
            <div style="font-size:11px; font-weight:900; color:#10B981; letter-spacing:1px;">OFFICIAL METHODOLOGY GUIDELINE · PAGE 02 / 07</div>
            <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:3px;">🎮 [TAB 1] 90종 FM 스카우팅 리포트 & 하이브리드 포지션 맵 기준</div>
            <div style="font-size:13px; color:#94A3B8; margin-top:4px;">입력된 20여 개 FotMob 스탯의 상호 비율을 교차 분석하여 전술 아키타입, 선호 플레이(PPM), 장단점을 자동 판별합니다.</div>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:14px;">
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:14px; font-weight:900; color:#38BDF8; margin-bottom:10px;">🧬 1. 포지션별 전술 롤 아키타입 자동 판별 기준</div>
                <div style="font-size:12px; color:#E2E8F0; line-height:1.65;">
- <b style="color:#7DD3FC;">스트라이커 (ST/CF):</b><br>
  - <b>컴플리트 포워드:</b> 90분당 득점 0.45+ & 기회창출 1.2+ & 공중볼 58%+<br>
  - <b>포처 (Poacher):</b> 90분당 박스터치 5.0+ & 기회창출 1.0 미만 & 10골+<br>
  - <b>연계형(DLF) / 타겟맨:</b> 기회창출 1.4+ 또는 공중볼 승률 62%+<br>
- <b style="color:#7DD3FC;">윙어 / 공미 (WG/CAM):</b><br>
  - <b>인사이드 포워드:</b> 90분당 슈팅 2.3+ & 박스터치 4.2+<br>
  - <b>플레이메이커(AP):</b> 90분당 xA 0.25+ 또는 기회창출 2.0+<br>
  - <b>클래식 윙어:</b> 90분당 드리블 1.8+ & 슈팅 2.0 미만<br>
- <b style="color:#7DD3FC;">미드필더 (CM/CDM):</b><br>
  - <b>딥라잉 플레이메이커(DLP):</b> 패스성공률 89.5%+ & 기회창출 1.2+<br>
  - <b>박스 투 박스(B2B):</b> 90분당 태클 1.8+ & 박스터치 2.0+<br>
  - <b>앵커맨(볼위너):</b> 90분당 태클 2.0+ & 지상경합 60%+<br>
- <b style="color:#7DD3FC;">센터백 / 풀백 / 골키퍼:</b><br>
  - <b>볼 플레잉 CB:</b> 패스 89.5%+ & 지상경합 60%+ / <b>스토퍼:</b> 공중볼 66%+<br>
  - <b>인버티드 풀백:</b> 패스 88%+ & 태클 1.4+ / <b>스위퍼 키퍼:</b> 패스 82%+
                </div>
            </div>
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:14px; font-weight:900; color:#34D399; margin-bottom:10px;">🟢🔴 2. 강점(Pros) & 약점(Cons) 자동 추출 기준</div>
                <div style="font-size:12px; color:#E2E8F0; line-height:1.65;">
- <b style="color:#34D399;">핵심 강점 (PROS) 주요 트리거:</b><br>
  - <b>골 결정력 특화:</b> 실제 득점 ≥ 기대득점(xG) × 1.15 (6골 이상)<br>
  - <b>슈팅 영점 조준:</b> 유효슈팅 / 총슈팅 비율 48% 이상<br>
  - <b>오픈플레이 순도:</b> PK 득점 0골이면서 필드골 8골 이상<br>
  - <b>완성형 경합 지배력:</b> 지상경합 63%+ & 공중볼 경합 63%+ 동시 달성<br>
  - <b>주전 신뢰도 / 철강왕:</b> 선발률 85%+ & 2,300분+ 소화 / 직전 1년 무부상<br>
- <b style="color:#FB7185;">약점 및 리스크 (CONS) 주요 트리거:</b><br>
  - <b>결정력 부진:</b> xG 5.0 이상이나 실제 득점이 xG의 78% 미만<br>
  - <b>슈팅 난사 경향:</b> 총슈팅 35회 이상이나 유효슈팅률 32% 미만<br>
  - <b>높은 PK 의존도:</b> 전체 득점 중 PK 득점 비중이 35% 이상<br>
  - <b>수비 편차 노출:</b> 지상경합 60%+이나 공중볼 52% 미만 (또는 반대)<br>
  - <b>오버페이 / 메디컬:</b> 적정가 대비 +10% 이상 지출 / 직전 1년 내 장기부상
                </div>
            </div>
        </div>
        <div class="glass-panel" style="padding:14px 18px;">
            <div style="font-size:13.5px; font-weight:900; color:#FBBF24; margin-bottom:6px;">🗺️ 3. 하이브리드 미니 포지션 숙련도 피치 (🟢 천연 / 🟡 능숙) 작동 원리</div>
            <div style="font-size:12px; color:#CBD5E1; line-height:1.5;">
- <b>수동 지정 우선:</b> [듀얼 롤 / 만능 유틸리티] 선택 시 활성화된 서브 포지션 선택칩을 클릭하면 해당 위치에 100% 정확하게 노란불(🟡) 점등<br>
- <b>스탯 기반 자동 추론:</b> 서브 포지션을 비워두면 선수의 패스 성공률·드리블·박스터치·태클 수치를 분석해 가장 연관성 높은 인접 포지션에 자동 점등
            </div>
        </div>
        """
        render_copyable_infographic(g_html, filename="guide_page2_fm_scouting", height=740)

    elif "Page 3" in guide_choice:
        g_html = """
        <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; border-left:5px solid #A855F7;">
            <div style="font-size:11px; font-weight:900; color:#C084FC; letter-spacing:1px;">OFFICIAL METHODOLOGY GUIDELINE · PAGE 03 / 07</div>
            <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:3px;">📱 [TAB 2] FotMob 이적 첫 시즌 성적 프로젝션(예측) 알고리즘</div>
            <div style="font-size:13px; color:#94A3B8; margin-top:4px;">직전 시즌 90분당 스탯(Per 90)을 양 리그 간 난이도 격차, 스텝업 적응 계수, 예상 출전 시간으로 환산합니다.</div>
        </div>
        <div class="glass-panel" style="padding:16px 20px; margin-bottom:14px;">
            <div style="font-size:14px; font-weight:900; color:#38BDF8; margin-bottom:10px;">📐 1. 리그 이동 변환 계수 (Final League Factor) 산출 3단계</div>
            <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:10px; text-align:center; font-size:12px;">
                <div style="background:#090D16; padding:12px; border-radius:10px; border:1px solid #1E293B;">
                    <div style="color:#94A3B8; font-size:11px;">STEP 1. 기본 리그 비율 (Raw Factor)</div>
                    <div style="color:#FFFFFF; font-weight:900; font-size:14px; margin-top:6px;">원소속 리그 가중치 ÷ 이적 리그 가중치</div>
                    <div style="color:#64748B; font-size:11px; margin-top:4px;">예: 에레디비시(0.77) ➔ EPL(1.00) = 0.77</div>
                </div>
                <div style="background:#090D16; padding:12px; border-radius:10px; border:1px solid #1E293B;">
                    <div style="color:#94A3B8; font-size:11px;">STEP 2. 상위 리그 적응 계수 (Adapt Penalty)</div>
                    <div style="color:#34D399; font-weight:900; font-size:14px; margin-top:6px;">1.0 - (리그 가중치 격차 × 0.45)</div>
                    <div style="color:#64748B; font-size:11px; margin-top:4px;">상위 리그 스텝업 시 적용 (하한선 0.80)</div>
                </div>
                <div style="background:#090D16; padding:12px; border-radius:10px; border:1px solid #1E293B;">
                    <div style="color:#94A3B8; font-size:11px;">STEP 3. 최종 변환 계수 (Final Factor)</div>
                    <div style="color:#38BDF8; font-weight:900; font-size:14px; margin-top:6px;">Raw Factor × Adapt Penalty</div>
                    <div style="color:#64748B; font-size:11px; margin-top:4px;">모든 90분당 공격/창출 지표에 곱연산</div>
                </div>
            </div>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px;">
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:14px; font-weight:900; color:#10B981; margin-bottom:8px;">⚽ 2. 부문별 스탯 프로젝션 상세 공식</div>
                <div style="font-size:12px; color:#E2E8F0; line-height:1.7;">
- <b>예상 90분당 경기 수 (Target 90s):</b> 예상 출전시간(분) ÷ 90<br>
- <b>예측 기대득점(xG) & 기대도움(xA):</b><br>
                      &nbsp;&nbsp;(직전 기록 ÷ 직전 90s) × Final Factor × Target 90s<br>
- <b>예측 실제 득점 (결정력 보존 공식):</b><br>
                      &nbsp;&nbsp;예측 xG × (직전 실제 득점 ÷ 직전 xG)<br>
- <b>예측 태클 / 수비적 행동 (역방향 볼륨 & 스마트 스케일링):</b><br>
                      &nbsp;&nbsp;120회 초과 입력 시 수비적 행동 통합치로 자동 인식(최대 1,500회 지원)하며 상위 리그 이적 시 <b>(1 ÷ Raw Factor)</b>를 곱해 산출<br>
- <b>예상 FotMob 평점:</b> 직전 평점 - (1.0 - Final Factor) × 0.9
                </div>
            </div>
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:14px; font-weight:900; color:#FBBF24; margin-bottom:8px;">⏱️ 3. 팀 내 위상(역할군)별 표준 출전 시간 기준</div>
                <div style="font-size:12px; color:#E2E8F0; line-height:1.7;">
- <b>🔥 1티어 핵심 주전 (Main Starter):</b><br>
                      &nbsp;&nbsp;여름 풀시즌 <b>3,000분</b> (약 33.3경기) / 겨울 후반기 <b>1,440분</b> (16경기)<br>
- <b>⭐ 2티어 일반 주전 (Regular Starter):</b><br>
                      &nbsp;&nbsp;여름 풀시즌 <b>2,500분</b> (약 27.8경기) / 겨울 후반기 <b>1,200분</b><br>
- <b>⚖️ 3티어 로테이션 / 백업 (Squad Rotation):</b><br>
                      &nbsp;&nbsp;여름 풀시즌 <b>1,800분</b> (약 20.0경기) / 겨울 후반기 <b>900분</b><br>
- <b>🌱 4티어 유망주 / 컵대회 자원 (Prospect):</b><br>
                      &nbsp;&nbsp;여름 풀시즌 <b>800분</b> (약 8.9경기) / 겨울 후반기 <b>400분</b>
                </div>
            </div>
        </div>
        """
        render_copyable_infographic(g_html, filename="guide_page3_tab2_projection", height=640)

    elif "Page 4" in guide_choice:
        g_html = """
        <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; border-left:5px solid #F59E0B;">
            <div style="font-size:11px; font-weight:900; color:#FBBF24; letter-spacing:1px;">OFFICIAL METHODOLOGY GUIDELINE · PAGE 04 / 07</div>
            <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:3px;">🔍 [TAB 3] 과거 유사 이적 사례(Comps) 일치도 산출 기준</div>
            <div style="font-size:13px; color:#94A3B8; margin-top:4px;">DB에 축적된 과거 이적 사례들과 현재 타겟의 4대 핵심 지표를 다차원 거리(Multi-Dimensional Distance) 공식으로 비교합니다.</div>
        </div>
        <div class="glass-panel" style="padding:18px 20px; margin-bottom:14px;">
            <div style="font-size:14px; font-weight:900; color:#38BDF8; margin-bottom:10px;">📐 1. 4대 핵심 비교 차원 및 가중치 비중 (총합 100%)</div>
            <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:10px; text-align:center; font-size:12px;">
                <div class="kpi-card" style="border-top:3px solid #38BDF8;">
                    <div style="font-size:11px; color:#94A3B8;">① 실제 이적료 규모 유사성</div>
                    <div style="font-size:22px; font-weight:900; color:#38BDF8; margin-top:4px;">비중 30%</div>
                    <div style="font-size:11px; color:#64748B; margin-top:4px;">|과거이적료 - 기준이적료| 정규화</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #10B981;">
                    <div style="font-size:11px; color:#94A3B8;">② 거래 평점(Deal Score) 유사성</div>
                    <div style="font-size:22px; font-weight:900; color:#10B981; margin-top:4px;">비중 25%</div>
                    <div style="font-size:11px; color:#64748B; margin-top:4px;">|과거평점 - 기준평점| ÷ 5.0</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #F59E0B;">
                    <div style="font-size:11px; color:#94A3B8;">③ 오버페이/절감 괴리율 유사성</div>
                    <div style="font-size:22px; font-weight:900; color:#FBBF24; margin-top:4px;">비중 25%</div>
                    <div style="font-size:11px; color:#64748B; margin-top:4px;">|과거괴리율 - 기준괴리율| ÷ 50%</div>
                </div>
                <div class="kpi-card" style="border-top:3px solid #A855F7;">
                    <div style="font-size:11px; color:#94A3B8;">④ 원소속 출발 리그 수준 유사성</div>
                    <div style="font-size:22px; font-weight:900; color:#C084FC; margin-top:4px;">비중 20%</div>
                    <div style="font-size:11px; color:#64748B; margin-top:4px;">|과거리그가중치 - 현재리그가중치|</div>
                </div>
            </div>
        </div>
        <div class="glass-panel" style="padding:16px 20px;">
            <div style="font-size:14px; font-weight:900; color:#34D399; margin-bottom:8px;">🎯 2. 최종 일치도(Similarity %) 계산 및 해석 기준</div>
            <div style="background:#090D16; border:1px solid #1E293B; padding:12px; border-radius:10px; font-size:13px; color:#F8FAFC; font-weight:800; text-align:center; margin-bottom:10px;">
                최종 유사도(%) = max( 0%,  [ 1.0 - (이적료거리×0.30 + 평점거리×0.25 + 괴리율거리×0.25 + 리그거리×0.20) ] × 100 )
            </div>
            <div style="font-size:12px; color:#CBD5E1; line-height:1.6;">
- <b>일치도 90% 이상 (도플갱어 매치):</b> 이적료 체급, 구단 협상 상황(오버페이 비율), 출발 리그 난이도가 사실상 동일한 역대급 유사 사례<br>
- <b>일치도 80% ~ 89% (유력 벤치마크):</b> 동일한 시장 가치 구간에서 비교 준거점으로 삼기 가장 적합한 과거 이적 사례<br>
- <b>포지션 & 리그 필터링:</b> 특정 포지션(예: 센터백끼리만)이나 특정 출발 리그(예: 분데스리가 출발 선수끼리만)로 좁혀서 정밀 비교 가능
            </div>
        </div>
        """
        render_copyable_infographic(g_html, filename="guide_page4_tab3_comps", height=600)

    elif "Page 5" in guide_choice:
        g_html = """
        <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; border-left:5px solid #10B981;">
            <div style="font-size:11px; font-weight:900; color:#10B981; letter-spacing:1px;">OFFICIAL METHODOLOGY GUIDELINE · PAGE 05 / 07</div>
            <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:3px;">🎯 [TAB 4] 시즌 종료 최종 성적 & 모델 예측 적중률 검증 기준</div>
            <div style="font-size:13px; color:#94A3B8; margin-top:4px;">시즌 종료 후 실제 FotMob 최종 성적을 대입하여 내 예측 모델의 정확도(%)와 선수의 최종 첫 시즌 성공 여부를 판정합니다.</div>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:14px;">
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:14px; font-weight:900; color:#38BDF8; margin-bottom:8px;">🎯 1. 모델 예측 적중률 (%) 산출 공식</div>
                <div style="font-size:12px; color:#E2E8F0; line-height:1.7;">
- <b>FotMob 평점 예측 적중률 (%):</b><br>
                      <span style="color:#34D399; font-weight:800;">[ 1.0 - ( |실제 평점 - 예측 평점| ÷ 1.5 ) ] × 100</span><br>
- 오차 0.00점 = <b>100% 적중</b><br>
- 오차 ±0.15점 = <b>90.0% 적중</b> (매우 정밀)<br>
- 오차 ±0.30점 = <b>80.0% 적중</b> (준수)<br>
- <b>출전 시간 예측 적중률 (%):</b><br>
                      <span style="color:#7DD3FC; font-weight:800;">[ 1.0 - ( |실제 출전분 - 예측 출전분| ÷ max(1500, 예측분) ) ] × 100</span>
                </div>
            </div>
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:14px; font-weight:900; color:#10B981; margin-bottom:8px;">⭐ 2. 시즌 최종 활약 평점 (10점 만점) 공식</div>
                <div style="font-size:12px; color:#E2E8F0; line-height:1.7;">
- <b>기본 출발 점수:</b> 기대치에 정확히 부합했을 때 <b>★ 7.50점</b><br>
- <b>평점 격차 반영:</b> (실제 평점 - 예측 평점) × <b>3.0배</b> 가감<br>
- <b>공격포인트(GK는 클린시트) 초과 달성 반영:</b><br>
                      &nbsp;&nbsp;(실제 공포 - 예측 공포) × <b>0.15점</b> 가감<br>
- <b>출전 시간 소화율 반영:</b><br>
                      &nbsp;&nbsp;(실제 출전분 ÷ 예측 출전분 - 1.0) × <b>1.5점</b> 가감
                </div>
            </div>
        </div>
        <div class="glass-panel" style="padding:16px 20px;">
            <div style="font-size:14px; font-weight:900; color:#FBBF24; margin-bottom:10px;">🏆 3. 시즌 종료 사후 검증 5단계 최종 판정 기준</div>
            <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:8px; text-align:center; font-size:11.5px;">
                <div style="background:#090D16; border-top:3px solid #10B981; padding:10px 8px; border-radius:8px;"><b style="color:#10B981;">🏆 완벽 적중 & 대성공</b><br><span style="color:#CBD5E1;">적중률 90%+ 및<br>활약평점 ★7.80+</span></div>
                <div style="background:#090D16; border-top:3px solid #34D399; padding:10px 8px; border-radius:8px;"><b style="color:#34D399;">🔥 예측 초과 초대박</b><br><span style="color:#CBD5E1;">예측치를 뛰어넘어<br>활약평점 ★8.50+</span></div>
                <div style="background:#090D16; border-top:3px solid #38BDF8; padding:10px 8px; border-radius:8px;"><b style="color:#38BDF8;">✅ 예측 범위 내 순항</b><br><span style="color:#CBD5E1;">평점 적중률 82%+<br>기대치 정상 부합</span></div>
                <div style="background:#090D16; border-top:3px solid #FBBF24; padding:10px 8px; border-radius:8px;"><b style="color:#FBBF24;">⚠️ 기대 대비 아쉬움</b><br><span style="color:#CBD5E1;">활약평점 ★6.30~7.29<br>예측치 소폭 하회</span></div>
                <div style="background:#090D16; border-top:3px solid #EF4444; padding:10px 8px; border-radius:8px;"><b style="color:#EF4444;">🚨 예측 하회 / 실패</b><br><span style="color:#CBD5E1;">활약평점 ★6.30 미만<br>장기부상·부진(Flop)</span></div>
            </div>
        </div>
        """
        render_copyable_infographic(g_html, filename="guide_page5_tab4_validation", height=620)

    elif "Page 6" in guide_choice:
        g_html = """
        <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; border-left:5px solid #EC4899;">
            <div style="font-size:11px; font-weight:900; color:#F472B6; letter-spacing:1px;">OFFICIAL METHODOLOGY GUIDELINE · PAGE 06 / 07</div>
            <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:3px;">⏱️👥 [TAB 5 & TAB 6] 라운드별 중간 점검 & 포지션별 A vs B 비교 기준</div>
            <div style="font-size:13px; color:#94A3B8; margin-top:4px;">시즌 도중 라운드 비례 페이스 환산 공식(탭 5)과 포지션별 맞춤형 핵심 기여도 지수 산출 공식(탭 6)입니다.</div>
        </div>
        <div class="glass-panel" style="padding:16px 20px; margin-bottom:14px;">
            <div style="font-size:14px; font-weight:900; color:#38BDF8; margin-bottom:8px;">⏱️ 1. [TAB 5] 시즌 중 라운드별 중간 점검 (In-Season Pace) 공식</div>
            <div style="font-size:12px; color:#E2E8F0; line-height:1.65;">
- <b>시즌 진행률 (Progress Ratio):</b> 현재 진행 라운드(R) ÷ 리그 총 라운드 (예: 19R ÷ 38R = <b>50.0%</b>)<br>
- <b>현재 라운드 시점 기대 목표치 (좌측 회색 바):</b> 1시즌 전체 예측 스탯 × 시즌 진행률<br>
- <b>시즌 완주 시 최종 예상 페이스 (On-Pace Projection):</b> 현재까지 누적 실제 기록 ÷ 시즌 진행률<br>
- <b>중간 점검 평점 기준:</b> <b>★8.50+</b>(🔥기대치 초과 폭격) / <b>★7.30~8.49</b>(✅소프트 랜딩 순항) / <b>★6.20~7.29</b>(⚠️적응 지연) / <b>★6.20 미만</b>(🚨먹튀 경보)
            </div>
        </div>
        <div class="glass-panel" style="padding:16px 20px;">
            <div style="font-size:14px; font-weight:900; color:#10B981; margin-bottom:10px;">⚔️ 2. [TAB 6] 영입 후보 A vs B 포지션 맞춤형 6각형 핵심 기여도 산출 공식</div>
            <div style="font-size:12px; color:#94A3B8; margin-bottom:10px;">공격수에게 유리한 골·도움 일변도 평가를 방지하기 위해, 선수의 주 포지션에 따라 레이더 차트 제4축이 자동 전환됩니다.</div>
            <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:10px; font-size:12px;">
                <div style="background:#090D16; border-top:3px solid #38BDF8; padding:12px; border-radius:10px;">
                    <b style="color:#38BDF8; font-size:13px;">⚡ 공격수 (ST / WG / CAM)</b><br>
                    <span style="color:#6EE7B7; font-weight:800;">축 명칭: [90분당 공격생산력]</span><br><br>
                    <span style="color:#CBD5E1;">• <b>산출 공식:</b><br>90분당 (xG + xA) × 95 + 42<br>• 90분당 0.60 기록 시 <b>98점</b> 만점 부여</span>
                </div>
                <div style="background:#090D16; border-top:3px solid #10B981; padding:12px; border-radius:10px;">
                    <b style="color:#10B981; font-size:13px;">🛡️ 미드필더 & 수비수 (CM / CB / FB)</b><br>
                    <span style="color:#6EE7B7; font-weight:800;">축 명칭: [수비·경합 지배력]</span><br><br>
                    <span style="color:#CBD5E1;">• <b>산출 공식:</b><br>(평균 경합승률 - 45)×1.15 + (90분당 태클×11.5) + (패스성공률 - 75)×0.5 + 46</span>
                </div>
                <div style="background:#090D16; border-top:3px solid #A855F7; padding:12px; border-radius:10px;">
                    <b style="color:#C084FC; font-size:13px;">🧤 골키퍼 (Goalkeeper)</b><br>
                    <span style="color:#6EE7B7; font-weight:800;">축 명칭: [선방·골문 지배력]</span><br><br>
                    <span style="color:#CBD5E1;">• <b>산출 공식:</b><br>70 + (득점차단 × 4.5) + (클린시트 × 0.4)<br>• 기대실점 대비 방어력 중심 평가</span>
                </div>
            </div>
        </div>
        """
        render_copyable_infographic(g_html, filename="guide_page6_tab5_tab6", height=640)

    elif "Page 7" in guide_choice:
        g_html = """
        <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; border-left:5px solid #38BDF8;">
            <div style="font-size:11px; font-weight:900; color:#38BDF8; letter-spacing:1px;">OFFICIAL METHODOLOGY GUIDELINE · PAGE 07 / 07</div>
            <div style="font-size:26px; font-weight:900; color:#FFFFFF; margin-top:3px;">🏆 [TAB 7] 구단 가중 평점 · 협상 가성비 · 협상 영수증 · 파워 랭킹 기준</div>
            <div style="font-size:13px; color:#94A3B8; margin-top:4px;">구단 단위의 이적시장 수지(+흑자/-지출), 포지션/연령 투자 비중 진단, 양 구단 협상 손익 영수증 산출 기준입니다.</div>
        </div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:14px;">
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:14px; font-weight:900; color:#38BDF8; margin-bottom:8px;">⚖️ 1. 구단 가중 평점 & 구단 간 협상 손익 영수증</div>
                <div style="font-size:12px; color:#E2E8F0; line-height:1.7;">
- <b>이적료 비례 가중 평균 (Weighted Average):</b><br>
                      &nbsp;&nbsp;소액 거래가 대형 거래와 같은 비중을 갖지 않도록 <b>실제 이적료(FA/임대는 최소 5m 보장)에 비례한 가중 평균</b> 산출<br>
- <b>구단 간 협상 손익 영수증 (Buy vs Sell Matchup):</b><br>
                      &nbsp;&nbsp;영입 구단의 평점이 <b>★X점</b>일 때 판매 구단의 매각 평점은 <b>★(15.00 - X)점</b>으로 자동 대칭 산출되어 양 구단 중 어느 쪽이 협상 우위를 점했는지 정밀 판정
                </div>
            </div>
            <div class="glass-panel" style="padding:16px;">
                <div style="font-size:14px; font-weight:900; color:#10B981; margin-bottom:8px;">💰 2. 협상 가성비 지수(%) & 이적시장 수지(Balance)</div>
                <div style="font-size:12px; color:#E2E8F0; line-height:1.7;">
- <b>협상 가성비 지수 산출 공식:</b><br>
                      <span style="color:#34D399; font-weight:800;">78% + [ (적정가 총합 - 실제 영입 지출 총합) ÷ 적정가 총합 × 45 ]</span><br>
- <b>이적시장 수지 (Transfer Balance = 방출수익 - 영입지출):</b><br>
                      &nbsp;&nbsp;판매 흑자 시 <b style="color:#FBBF24;">+골드 옐로우</b>, 지출 적자 시 <b style="color:#FB7185;">-네온 로즈</b> 표기 및 <b>영입자금 자체 조달률(방출수익÷영입지출%)</b> 자동 병기<br>
- <b>포지션 & 연령 투자 비중 바:</b> 공격/중원/수비/GK 지출 비율 및 U23/전성기/베테랑 비중 시각화
                </div>
            </div>
        </div>
        <div class="glass-panel" style="padding:16px 20px;">
            <div style="font-size:14px; font-weight:900; color:#FBBF24; margin-bottom:10px;">🏆 3. 구단 이적시장 성적표 최종 등급 커트라인</div>
            <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:8px; text-align:center; font-size:11.5px;">
                <div style="background:#090D16; border-top:3px solid #10B981; padding:10px 8px; border-radius:8px;"><b style="color:#10B981;">💎 S등급 (대성공)</b><br><span style="color:#CBD5E1;">가중평점 ★8.50+<br>최상위 거상 운영</span></div>
                <div style="background:#090D16; border-top:3px solid #38BDF8; padding:10px 8px; border-radius:8px;"><b style="color:#38BDF8;">🌟 A등급 (우수)</b><br><span style="color:#CBD5E1;">가중평점 ★7.50~8.49<br>성공적인 전력 보강</span></div>
                <div style="background:#090D16; border-top:3px solid #FBBF24; padding:10px 8px; border-radius:8px;"><b style="color:#FBBF24;">⚖️ B등급 (준수)</b><br><span style="color:#CBD5E1;">가중평점 ★6.80~7.49<br>무난한 실리 운영</span></div>
                <div style="background:#090D16; border-top:3px solid #F97316; padding:10px 8px; border-radius:8px;"><b style="color:#F97316;">⚠️ C등급 (아쉬움)</b><br><span style="color:#CBD5E1;">가중평점 ★6.00~6.79<br>오버페이 비중 높음</span></div>
                <div style="background:#090D16; border-top:3px solid #EF4444; padding:10px 8px; border-radius:8px;"><b style="color:#EF4444;">🚨 D등급 (실패)</b><br><span style="color:#CBD5E1;">가중평점 ★6.00 미만<br>패닉바이·재정 낭비</span></div>
            </div>
        </div>
        """
        render_copyable_infographic(g_html, filename="guide_page7_tab7_club_ranking", height=640)
# ==============================================================================
# [PART 5] TAB 8: 순수 스탯 기반 자체 적정가 모델 (TM 0% 독립 · 15대 가중치 · 도착리그 시세 · 자동 학습)
# ==============================================================================
with tab8:
    st.subheader("🧠 순수 스탯 기반 자체 적정가 분석 (TM 0% 독립 · 15대 가중치 · 도착 리그 시세 반영)")
    st.caption("유럽 4대 빅리그 표준(1.00x) 기준으로 '순수 스탯 원가(멀티시즌·주발 포함)'를 산출한 뒤, 도착 리그 자금력·구단 규모·파는 구단 사정(라이벌/급매)을 반영한 '현실 시세 적정가'를 계산합니다.")

    # 0. 유럽 본토 4대 빅리그 표준 기준가 (1.00x 기준 · 만 유로) 및 보조 함수
    STATIC_POS_BASE_T8 = {
        "ST/CF": 2750.0,
        "WG/CAM": 2550.0,
        "CM/CDM": 2400.0,
        "CB": 2200.0,
        "RB/LB/WB": 2050.0,
        "GK": 1550.0
    }

    def _map_pos_bucket_t8(pos_str):
        ps = str(pos_str)
        if any(k in ps for k in ["ST", "CF", "스트라이커", "센터포워드"]): return "ST/CF"
        if any(k in ps for k in ["WG", "CAM", "윙어", "공격형"]): return "WG/CAM"
        if any(k in ps for k in ["CM", "CDM", "중앙", "수비형", "미드필더"]): return "CM/CDM"
        if any(k in ps for k in ["RB", "LB", "WB", "풀백", "윙백"]): return "RB/LB/WB"
        if any(k in ps for k in ["GK", "골키퍼"]): return "GK"
        return "CB"

    def _get_dest_league_mult_t8(league_str):
        ls = str(league_str).strip()
        if not ls:
            return 1.00, "유럽 표준 시세"
        if any(k in ls for k in ["프리미어리그", "EPL"]):
            return 1.18, "EPL 자금력 프리미엄"
        if any(k in ls for k in ["사우디", "SPL"]):
            return 1.20, "사우디 오일머니 특수"
        if any(k in ls for k in ["챔피언십", "포르투갈", "프리메이라", "에레디비시", "네덜란드", "벨기에", "주필러"]):
            return 0.82, "유럽 중견 리그 시세"
        if any(k in ls for k in ["브라질", "오스트리아", "2.", "라리가 2", "세군다", "세리에 B", "리그 2", "2부"]):
            return 0.68, "중소/2부 리그 시세"
        if any(k in ls for k in ["라리가", "분데스리가", "세리에 A", "리그 1"]):
            return 1.00, "유럽 4대 빅리그 표준"
        return 0.68, "기타 중소 리그 시세"

    def _age_indep_curve_t8(age_v):
        if age_v <= 20: return 1.28
        if age_v <= 22: return 1.22
        if age_v <= 24: return 1.14
        if age_v <= 27: return 1.04
        if age_v <= 28: return 0.98
        if age_v <= 30: return 0.84
        if age_v <= 32: return 0.64
        if age_v <= 34: return 0.44
        return 0.30

    def _safe_float_t8(v, default=0.0):
        try:
            if pd.isnull(v): return default
            s = str(v).replace(",", "").strip()
            return float(s) if s not in ["", "nan", "None"] else default
        except Exception:
            return default

    # 기준가 학습 모드 선택 UI (선수 변경 시에도 선택 상태 유지)
    t8_m1, t8_m2 = st.columns([1.6, 1.4])
    with t8_m1:
        base_learn_mode_t8 = st.radio(
            "📈 포지션 표준 기준가(Base) 산출 모드",
            ["📊 전체 누적 자동 학습 (기본)", "📅 시즌별 전용 학습", "⚙️ 고정 기본가 (수동 기준)"],
            index=0,
            horizontal=True,
            key="t8_base_mode_radio"
        )

    # 시즌 목록 추출 (시즌별 전용 학습용)
    season_year_pool_t8 = []
    if not history_df.empty and "이적시즌" in history_df.columns:
        for sv in history_df["이적시즌"].dropna().astype(str).unique():
            yr_tag = sv.strip().split(" ")[0]
            if yr_tag and yr_tag not in season_year_pool_t8:
                season_year_pool_t8.append(yr_tag)
    curr_yr_tag_t8 = str(season_val).strip().split(" ")[0]
    if curr_yr_tag_t8 and curr_yr_tag_t8 not in season_year_pool_t8:
        season_year_pool_t8.insert(0, curr_yr_tag_t8)

    with t8_m2:
        if base_learn_mode_t8 == "📅 시즌별 전용 학습":
            def_yr_idx_t8 = season_year_pool_t8.index(curr_yr_tag_t8) if curr_yr_tag_t8 in season_year_pool_t8 else 0
            sel_learn_yr_t8 = st.selectbox(
                "학습할 기준 시즌 연도 선택 (여름+겨울 통합 집계)",
                season_year_pool_t8 if season_year_pool_t8 else ["26/27"],
                index=def_yr_idx_t8,
                key="t8_learn_season_sel"
            )
            learn_scope_lbl_t8 = f"{sel_learn_yr_t8} 시즌 전용"
        elif base_learn_mode_t8 == "📊 전체 누적 자동 학습 (기본)":
            sel_learn_yr_t8 = None
            learn_scope_lbl_t8 = "전체 시즌 누적 학습"
            st.write("")
            st.caption("💡 시트 실거래에서 EPL/사우디·라이벌/급매 프리미엄을 걷어낸 순수 유럽 표준가로 자동 학습합니다.")
        else:
            sel_learn_yr_t8 = None
            learn_scope_lbl_t8 = "고정 기본가"
            st.write("")
            st.caption("💡 시트 데이터 변동과 무관하게 동일한 유럽 표준 고정 기준가로 비교합니다.")

    # 시트 실거래 데이터 역산 & 포지션별 표준 기준가 계산 (도착리그·파는구단·주발·멀티시즌 거품 제거)
    implied_buckets_t8 = {k: [] for k in STATIC_POS_BASE_T8.keys()}
    total_valid_deals_t8 = 0

    if base_learn_mode_t8 != "⚙️ 고정 기본가 (수동 기준)" and not history_df.empty and "선수명" in history_df.columns:
        for _, r_h in history_df.iterrows():
            try:
                if sel_learn_yr_t8 is not None:
                    r_season_str = str(r_h.get("이적시즌", "")).strip()
                    if sel_learn_yr_t8 not in r_season_str:
                        continue

                ttype_h = str(r_h.get("이적형태", "일반 완전 이적"))
                if ("FA" in ttype_h) or ("비공개" in ttype_h) or (("임대" in ttype_h) and ("의무" not in ttype_h)):
                    continue

                rd_h = r_h.to_dict()
                fee_h = _safe_float_t8(find_val(rd_h, ["실제이적료", "이적료", "fee"], 0.0), 0.0)
                if fee_h <= 0:
                    continue

                pos_raw_h = str(r_h.get("포지션", "CM"))
                p_bkt = _map_pos_bucket_t8(pos_raw_h)
                age_h = int(_safe_float_t8(find_val(rd_h, ["나이", "age"], 25), 25))
                from_l_h = str(r_h.get("원소속리그", "프리미어리그")).strip()
                to_l_h = str(r_h.get("이적팀리그", "")).strip()
                tier_h = str(r_h.get("영입구단규모", "Tier 4")).strip()
                notes_h = str(r_h.get("스카우팅메모", ""))

                raw_lw_h = next((v for k, v in LEAGUE_WEIGHTS.items() if from_l_h and from_l_h in k), 0.85)
                league_mult_h = raw_lw_h ** 1.90

                dest_mult_h, _ = _get_dest_league_mult_t8(to_l_h)
                cw_raw_h = next((v for k, v in CLUB_TIERS.items() if tier_h and tier_h in k), 1.00)
                club_soft_h = 1.0 + (cw_raw_h - 1.0) * 0.50

                sel_tag_h = extract_tag_from_notes(notes_h, "SELLER")
                foot_tag_h = extract_tag_from_notes(notes_h, "FOOT")
                multi_tag_h = extract_tag_from_notes(notes_h, "MULTI")
                seller_w_h = next((v for k, v in SELLER_CONTEXT_WEIGHTS.items() if sel_tag_h and sel_tag_h in k), 1.00)
                foot_w_h = get_foot_weight(foot_tag_h, pos_raw_h) if foot_tag_h else 1.00
                multi_w_h = next((v for k, v in MULTI_SEASON_WEIGHTS.items() if multi_tag_h and multi_tag_h in k), 1.00)

                rat_h = _safe_float_t8(find_val(rd_h, ["이전_FotMob평점", "직전_평점", "이전평점", "FotMob평점", "평점"], 7.00), 7.00)
                if rat_h <= 0:
                    rat_h = 7.00
                rat_h = max(5.5, min(9.0, rat_h))
                rat_idx_h = max(0.55, min(2.10, 1.0 + (rat_h - 6.95) * 1.05 + max(0.0, rat_h - 7.35) * 0.75))

                mins_h = int(_safe_float_t8(find_val(rd_h, ["이전_출전시간", "직전_출전시간", "출전시간", "mins"], 2000), 2000))
                mins_mult_h = 1.04 if mins_h >= 2400 else (1.00 if mins_h >= 1600 else (0.86 if mins_h >= 900 else 0.68))
                age_mult_h = _age_indep_curve_t8(age_h)

                denom_h = max(0.22, league_mult_h * rat_idx_h * mins_mult_h * age_mult_h * dest_mult_h * club_soft_h * seller_w_h * foot_w_h * multi_w_h)
                implied_base_h = max(500.0, min(7500.0, fee_h / denom_h))
                implied_buckets_t8[p_bkt].append(implied_base_h)
                total_valid_deals_t8 += 1
            except Exception:
                continue

    LEARNED_POS_BASE_T8 = {}
    LEARNED_POS_META_T8 = {}
    PRIOR_STRENGTH_T8 = 10.0

    for p_k, static_v in STATIC_POS_BASE_T8.items():
        vals_k = implied_buckets_t8.get(p_k, [])
        n_k = len(vals_k)
        if base_learn_mode_t8 != "⚙️ 고정 기본가 (수동 기준)" and n_k > 0:
            med_k = float(np.median(vals_k))
            w_sheet_k = n_k / (n_k + PRIOR_STRENGTH_T8)
            blended_k = round(static_v * (1.0 - w_sheet_k) + med_k * w_sheet_k, 1)
        else:
            med_k = None
            w_sheet_k = 0.0
            blended_k = static_v
        LEARNED_POS_BASE_T8[p_k] = blended_k
        LEARNED_POS_META_T8[p_k] = {
            "static": static_v,
            "n": n_k,
            "median": med_k,
            "w_sheet": w_sheet_k,
            "final": blended_k
        }

    # 1. 포지션별 유럽 표준 기준가 (자동 학습 적용)
    pos_key_t8 = next((k for k in STATIC_POS_BASE_T8 if k in main_position), "CM/CDM")
    base_meta_cur_t8 = LEARNED_POS_META_T8[pos_key_t8]
    base_std_val_t8 = base_meta_cur_t8["final"]
    base_diff_vs_static_t8 = base_std_val_t8 - base_meta_cur_t8["static"]

    # 2. 출발 리그 난이도 보정
    league_tier_mult_t8 = round(raw_stat_league_w ** 1.90, 3)

    # 3. 통합 퍼포먼스 지수 (FotMob 평점 55% + 포지션 핵심 스탯 45%)
    cur_rating_t8 = float(st.session_state["f_rating"])
    rating_idx_t8 = round(max(0.55, min(2.10, 1.0 + (cur_rating_t8 - 6.95) * 1.05 + max(0.0, cur_rating_t8 - 7.35) * 0.75)), 3)

    p90_t8 = max(1.0, st.session_state["f_mins"] / 90.0)
    if is_gk:
        gk_prev_t8 = float(st.session_state.get("f_gk_prevented", 0.0))
        gk_cs_t8 = int(st.session_state.get("f_gk_cs", 0))
        stat_idx_t8 = round(max(0.70, min(1.80, 0.96 + gk_prev_t8 * 0.05 + (gk_cs_t8 - 9) * 0.015)), 3)
        stat_prod_desc_t8 = f"득점차단 {gk_prev_t8:+.2f} · 클린시트 {gk_cs_t8}회"
    elif any(k in main_position for k in ["ST/CF", "WG/CAM"]):
        p90_g_a_t8 = (st.session_state["f_goals"] + st.session_state["f_assists"]) / p90_t8
        p90_xg_xa_t8 = (st.session_state["f_xg"] + st.session_state["f_xa"]) / p90_t8
        comb_att_t8 = (p90_g_a_t8 * 0.45) + (p90_xg_xa_t8 * 0.55)
        stat_idx_t8 = round(max(0.65, min(2.00, 0.78 + comb_att_t8 * 0.85)), 3)
        stat_prod_desc_t8 = f"90분당 공격P {p90_g_a_t8:.2f} · xG+xA {p90_xg_xa_t8:.2f}"
    else:
        pass_t8 = float(st.session_state.get("f_pass_pct", 85.0))
        duel_t8 = (float(st.session_state.get("f_duels_pct", 55.0)) + float(st.session_state.get("f_aerial_pct", 55.0))) / 2.0
        tkl_p90_t8 = normalize_tackle_input(st.session_state.get("f_tackles", 20)) / p90_t8
        ap_p90_t8 = (st.session_state["f_goals"] + st.session_state["f_assists"]) / p90_t8
        stat_idx_t8 = round(max(0.70, min(1.85, 0.92 + (pass_t8 - 83.0) * 0.012 + (duel_t8 - 55.0) * 0.010 + (tkl_p90_t8 - 1.2) * 0.08 + ap_p90_t8 * 0.65)), 3)
        stat_prod_desc_t8 = f"패스 {pass_t8:.1f}% · 경합 {duel_t8:.1f}% · 90분당 태클 {tkl_p90_t8:.2f}"

    perf_combined_mult_t8 = round((rating_idx_t8 * 0.55) + (stat_idx_t8 * 0.45), 3)

    # 4. 출전 시간(표본 신뢰도) 보정
    mins_t8 = int(st.session_state["f_mins"])
    if mins_t8 >= 2400: mins_trust_mult_t8 = 1.04
    elif mins_t8 >= 1600: mins_trust_mult_t8 = 1.00
    elif mins_t8 >= 900: mins_trust_mult_t8 = 0.86
    else: mins_trust_mult_t8 = 0.68

    # 5. 독립 나이 곡선
    age_indep_mult_t8 = _age_indep_curve_t8(player_age)

    # 6. 선수 컨텍스트 보정 (계약·빅매치·부상·HG·멀티포지션 + 주발 희소성 + 멀티시즌 검증도 · 상한 1.22x)
    raw_ctx_t8 = contract_w * stage_w * inj_w * reg_w * vers_w * foot_w * multi_w
    context_mult_t8 = round(max(0.68, min(1.22, raw_ctx_t8)), 3)

    # [1단계 결과] 순수 스탯 원가 (유럽 4대 빅리그 표준가 · 사가는/파는 구단 협상 거품 제외)
    intrinsic_pure_full = round(base_std_val_t8 * league_tier_mult_t8 * perf_combined_mult_t8 * mins_trust_mult_t8 * age_indep_mult_t8 * context_mult_t8, 1)

    # 7. 거래 시장 환경 보정 (도착 리그 시세 × 영입 구단 규모 × 파는 구단 사정/라이벌 택스)
    dest_league_mult_t8, dest_league_desc_t8 = _get_dest_league_mult_t8(in_to_league_choice)
    club_tier_soft_t8 = round(1.0 + (club_w - 1.0) * 0.50, 3)
    market_env_mult_t8 = round(dest_league_mult_t8 * club_tier_soft_t8 * seller_w, 3)

    # [2단계 결과] 거래 환경 반영 현실 적정가
    intrinsic_market_full = round(intrinsic_pure_full * market_env_mult_t8, 1)

    intrinsic_pure_t8 = round(intrinsic_pure_full * 0.16, 1) if is_loan_type else intrinsic_pure_full
    intrinsic_market_t8 = round(intrinsic_market_full * 0.16, 1) if is_loan_type else intrinsic_market_full

    pure_lbl_t8 = "🧠 순수 스탯 1년 원가" if is_loan_type else "🧠 순수 스탯 원가 (유럽 표준)"
    mkt_lbl_t8 = "🏟️ 도착 리그 1년 임대가" if is_loan_type else f"🏟️ {in_to_league_choice.split(' (')[0]} 시세 적정가"

    # TM 시장가치는 '순수 스탯 원가'와 비교 / 실제 이적료는 '도착 리그 반영 현실 적정가'와 비교
    tm_gap_val = tm_market_value - intrinsic_pure_full
    tm_gap_pct = (tm_gap_val / intrinsic_pure_full * 100.0) if intrinsic_pure_full > 0 else 0.0

    fee_gap_val = calc_actual_fee - intrinsic_market_t8
    fee_gap_pct = (fee_gap_val / intrinsic_market_t8 * 100.0) if intrinsic_market_t8 > 0 else 0.0

    if tm_market_value <= 0:
        tm_verdict_t8, tm_v_col_t8 = "⚪ TM 가치 미입력", "#94A3B8"
    elif tm_gap_pct >= 25.0:
        tm_verdict_t8, tm_v_col_t8 = f"⚠️ 순수 원가 대비 TM 거품 (+{tm_gap_pct:.1f}%)", "#FB7185"
    elif tm_gap_pct <= -20.0:
        tm_verdict_t8, tm_v_col_t8 = f"💎 순수 원가 대비 TM 저평가 ({tm_gap_pct:.1f}%)", "#10B981"
    else:
        tm_verdict_t8, tm_v_col_t8 = f"✅ 순수 원가·TM 일치 ({tm_gap_pct:+.1f}%)", "#38BDF8"

    if is_fa:
        indep_score_t8 = 9.00
        fee_verdict_t8, fee_v_col_t8 = "💎 FA 무이적료 영입", "#10B981"
    elif is_undisclosed:
        indep_score_t8 = 7.50
        fee_verdict_t8, fee_v_col_t8 = "⚖️ 비공개 (추정 비교)", "#94A3B8"
    elif calc_actual_fee <= 0:
        indep_score_t8 = 7.50
        fee_verdict_t8, fee_v_col_t8 = "⚖️ 이적료 0 / 임대", "#94A3B8"
    else:
        mult_dir_t8 = 1.0 if is_out_trade else -1.0
        indep_score_t8 = round(max(1.00, min(10.00, 7.50 + max(-3.5, min(2.5, mult_dir_t8 * (fee_gap_pct / 22.0))))), 2)
        if abs(fee_gap_pct) <= 10.0:
            fee_verdict_t8, fee_v_col_t8 = f"⚖️ 리그 시세 부합 ({fee_gap_pct:+.1f}%)", "#38BDF8"
        elif fee_gap_pct > 10.0:
            fee_verdict_t8, fee_v_col_t8 = f"⚠️ 시세 대비 {'고가 매각' if is_out_trade else '오버페이'} (+{fee_gap_pct:.1f}%)", "#10B981" if is_out_trade else "#FB7185"
        else:
            fee_verdict_t8, fee_v_col_t8 = f"💎 시세 대비 {'헐값 매각' if is_out_trade else '초가성비 영입'} ({fee_gap_pct:.1f}%)", "#FB7185" if is_out_trade else "#10B981"

    donut_t8_score = build_svg_donut_ring(indep_score_t8, 10.0, fee_v_col_t8, "자체 모델 평점", size=108)
    max_bar_t8 = max([intrinsic_pure_t8, intrinsic_market_t8, tm_market_value, fair_value, calc_actual_fee, 1000.0]) * 1.15
    w_pure_t8 = min(100, int(intrinsic_pure_t8 / max_bar_t8 * 100))
    w_mkt_t8 = min(100, int(intrinsic_market_t8 / max_bar_t8 * 100))
    w_tm_t8 = min(100, int(tm_market_value / max_bar_t8 * 100))
    w_fair_t8 = min(100, int(fair_value / max_bar_t8 * 100))
    w_act_t8 = min(100, int(calc_actual_fee / max_bar_t8 * 100))

    learn_badge_txt_t8 = (
        f"시트 {base_meta_cur_t8['n']}건 학습 ({int(round(base_meta_cur_t8['w_sheet']*100))}% 반영)"
        if base_meta_cur_t8["n"] > 0 else
        "유럽 표준 고정가"
    )
    seller_badge_part_t8 = f" · 매각 {seller_w:.2f}x" if abs(seller_w - 1.00) > 0.001 else ""
    dest_badge_txt_t8 = f"{dest_league_desc_t8} {dest_league_mult_t8:.2f}x · 구단 {club_tier_soft_t8:.2f}x{seller_badge_part_t8}"

    tab8_board_html = f"""
    <div class="glass-panel" style="padding:18px 22px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:14px;">
        <div style="display:flex; align-items:center;">
            {hero_club_emblem_html}
            <div>
                <div style="font-size:11px; font-weight:900; color:#A855F7; letter-spacing:1px;">TM-INDEPENDENT 15-FACTOR INTRINSIC & MARKET VALUATION · {learn_scope_lbl_t8}</div>
                <div style="font-size:27px; font-weight:900; color:#FFFFFF; margin-top:2px;">🧠 {display_name} · 순수 스탯 & 리그 시세 자체 적정가</div>
                <div style="font-size:13px; color:#94A3B8; margin-top:4px;">{route_with_logos_html} &nbsp;|&nbsp; 출발: <b style="color:#E2E8F0;">{selling_league.split(' (')[0]}</b> · 만 {player_age}세 · {pos_short} · {foot_short} · ★{cur_rating_t8:.2f}</div>
            </div>
        </div>
        <div>{donut_t8_score}</div>
    </div>

    <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:12px; margin-bottom:16px;">
        <div class="kpi-card" style="border-top:3px solid #A855F7;">
            <div style="font-size:11px; color:#D8B4FE; font-weight:700;">{pure_lbl_t8}</div>
            <div style="font-size:20px; font-weight:900; color:#C084FC; margin-top:4px;">{fmt_tm_kor(intrinsic_pure_t8, multiline=True)}</div>
            <div style="font-size:10.5px; color:#A78BFA; margin-top:2px;">{learn_badge_txt_t8}</div>
        </div>
        <div class="kpi-card" style="border-top:3px solid #F59E0B;">
            <div style="font-size:11px; color:#FCD34D; font-weight:700;">{mkt_lbl_t8}</div>
            <div style="font-size:20px; font-weight:900; color:#FBBF24; margin-top:4px;">{fmt_tm_kor(intrinsic_market_t8, multiline=True)}</div>
            <div style="font-size:10.5px; color:#FDE68A; margin-top:2px;">{dest_badge_txt_t8}</div>
        </div>
        <div class="kpi-card" style="border-top:3px solid #64748B;">
            <div style="font-size:11px; color:#94A3B8; font-weight:700;">🌐 TM 시장가치 (원가 비교)</div>
            <div style="font-size:20px; font-weight:900; color:#F8FAFC; margin-top:4px;">{fmt_tm_kor(tm_market_value, multiline=True)}</div>
            <div style="font-size:10.5px; color:{tm_v_col_t8}; font-weight:800; margin-top:2px;">{tm_verdict_t8}</div>
        </div>
        <div class="kpi-card" style="border-top:3px solid #38BDF8;">
            <div style="font-size:11px; color:#7DD3FC; font-weight:700;">🏷️ 실제 거래 금액 (시세 비교)</div>
            <div style="font-size:20px; font-weight:900; color:#38BDF8; margin-top:4px;">{fmt_tm_kor(calc_actual_fee, multiline=True)}</div>
            <div style="font-size:10.5px; color:{fee_v_col_t8}; font-weight:800; margin-top:2px;">{fee_verdict_t8}</div>
        </div>
    </div>

    <div class="glass-panel" style="padding:18px 20px; margin-bottom:16px;">
        <div style="font-size:13.5px; font-weight:900; color:#C084FC; margin-bottom:12px;">📊 5대 밸류에이션 교차 비교 (순수 원가 · 도착 리그 시세가 · TM · 15대 모델 · 실제 이적료)</div>
        <div style="margin-bottom:9px;">
            <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;"><span style="color:#D8B4FE; font-weight:800;">{pure_lbl_t8} (TM 0% · 협상 거품 제외)</span><b style="color:#C084FC;">{fmt_tm_kor(intrinsic_pure_t8)}</b></div>
            <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_pure_t8}%; background:linear-gradient(90deg, #7E22CE, #C084FC); height:100%;"></div></div>
        </div>
        <div style="margin-bottom:9px;">
            <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;"><span style="color:#FCD34D; font-weight:800;">{mkt_lbl_t8} ({dest_badge_txt_t8})</span><b style="color:#FBBF24;">{fmt_tm_kor(intrinsic_market_t8)}</b></div>
            <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_mkt_t8}%; background:linear-gradient(90deg, #D97706, #FBBF24); height:100%;"></div></div>
        </div>
        <div style="margin-bottom:9px;">
            <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;"><span style="color:#94A3B8; font-weight:700;">🌐 TM 시장가치</span><b style="color:#F8FAFC;">{fmt_tm_kor(tm_market_value)} ({tm_verdict_t8})</b></div>
            <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_tm_t8}%; background:linear-gradient(90deg, #475569, #94A3B8); height:100%;"></div></div>
        </div>
        <div style="margin-bottom:9px;">
            <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;"><span style="color:#6EE7B7; font-weight:700;">💰 기존 15대 가중치 적정가 (TM 기반)</span><b style="color:#10B981;">{fmt_tm_kor(fair_value)}</b></div>
            <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_fair_t8}%; background:linear-gradient(90deg, #059669, #34D399); height:100%;"></div></div>
        </div>
        <div>
            <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;"><span style="color:#7DD3FC; font-weight:700;">🏷️ 실제 이적료</span><b style="color:#38BDF8;">{fmt_tm_kor(calc_actual_fee)} ({fee_verdict_t8})</b></div>
            <div style="background:#090D16; height:10px; border-radius:5px; overflow:hidden; border:1px solid #1E293B;"><div style="width:{w_act_t8}%; background:linear-gradient(90deg, #0284C7, #38BDF8); height:100%;"></div></div>
        </div>
    </div>
    """
    render_copyable_infographic(tab8_board_html, filename=f"intrinsic_val_{display_name}", height=685)

    c_exp1, c_exp2 = st.columns([1.18, 1.0])
    with c_exp1:
        with st.expander("🔍 [산출 공식 상세] 순수 원가 ➔ 거래 시세가 단계별 계산 내역", expanded=True):
            base_detail_str_t8 = (
                f"{pos_short} ({learn_scope_lbl_t8} · 시트 {base_meta_cur_t8['n']}건 반영, 기본 대비 {base_diff_vs_static_t8:+.0f}만€)"
                if base_meta_cur_t8["n"] > 0 else
                f"{pos_short} (유럽 4대 빅리그 표준 고정가)"
            )
            df_indep_breakdown = pd.DataFrame({
                "산출 단계": [
                    "1. 포지션별 유럽 표준 기준가 (자동 학습)",
                    "2. 출발 리그 난이도 보정",
                    "3. 통합 실력 지수 (평점 55% + 스탯 45%)",
                    "4. 출전 시간(주전 검증도) 보정",
                    "5. 독립 나이/포텐셜 곡선",
                    "6. 계약·빅매치·부상·주발·멀티시즌 (상한 1.22x)",
                    "🟣 [1단계] 순수 스탯 원가 (유럽 표준)",
                    "7. 도착 리그 시세 × 영입 구단 × 파는 구단 사정",
                    "🟡 [2단계] 거래 환경 반영 현실 적정가"
                ],
                "적용 데이터": [
                    base_detail_str_t8,
                    f"{selling_league.split(' (')[0]} (스탯 가중치 {raw_stat_league_w:.2f})",
                    f"평점 ★{cur_rating_t8:.2f} ({rating_idx_t8:.2f}x) · {stat_prod_desc_t8} ({stat_idx_t8:.2f}x)",
                    f"직전 시즌 {mins_t8:,}분 출전",
                    f"만 {player_age}세",
                    f"계약 {contract_w:.2f} · 주발 {foot_w:.2f} · 멀티시즌 {multi_w:.2f} · 부상/빅매치/HG",
                    "TM 0% · 협상/리그 거품 제외",
                    f"{in_to_league_choice.split(' (')[0]} ({dest_league_mult_t8:.2f}x) × {buying_club_tier.split(':')[0]} ({club_tier_soft_t8:.2f}x) × {seller_short} ({seller_w:.2f}x)",
                    "실제 이적료와 비교하는 최종 기준가"
                ],
                "적용 배율 / 금액": [
                    fmt_tm_kor(base_std_val_t8),
                    f"{league_tier_mult_t8:.3f}x",
                    f"{perf_combined_mult_t8:.3f}x",
                    f"{mins_trust_mult_t8:.2f}x",
                    f"{age_indep_mult_t8:.2f}x",
                    f"{context_mult_t8:.3f}x",
                    f"🟣 {fmt_tm_kor(intrinsic_pure_t8)}",
                    f"{market_env_mult_t8:.3f}x",
                    f"✨ {fmt_tm_kor(intrinsic_market_t8)}"
                ]
            })
            st.table(df_indep_breakdown)

    with c_exp2:
        with st.expander(f"📚 [실시간 시세 학습판] 포지션별 유럽 표준 기준가 ({learn_scope_lbl_t8} · 총 {total_valid_deals_t8}건)", expanded=True):
            pos_rows_t8 = []
            for p_k in STATIC_POS_BASE_T8.keys():
                m_k = LEARNED_POS_META_T8[p_k]
                pos_rows_t8.append({
                    "포지션": f"👉 {p_k}" if p_k == pos_key_t8 else p_k,
                    "유럽 표준가": fmt_tm_kor(m_k["static"]),
                    "학습 표본": f"{m_k['n']}건",
                    "시트 역산가": fmt_tm_kor(m_k["median"]) if m_k["median"] is not None else "-",
                    "시트 비중": f"{int(round(m_k['w_sheet'] * 100))}%",
                    "최종 표준가": fmt_tm_kor(m_k["final"])
                })
            st.table(pd.DataFrame(pos_rows_t8))

        with st.expander("🌍 도착 리그별 시장 프리미엄 지수표 (참고용)", expanded=False):
            st.table(pd.DataFrame({
                "도착 리그 그룹 (사가는 리그)": [
                    "잉글랜드 프리미어리그 (EPL)",
                    "사우디 프로리그 (SPL)",
                    "라리가 · 분데스리가 · 세리에 A · 리그 1",
                    "챔피언십 · 포르투갈 · 네덜란드 · 벨기에",
                    "기타 중소 리그 · 2부 리그"
                ],
                "시장 지수": ["1.18x", "1.20x", "1.00x (표준)", "0.82x", "0.68x"],
                "비고": [
                    "중계권 자금력 · EPL 택스 반영",
                    "오일머니 특수 프리미엄 반영",
                    "유럽 본토 안정 시장 기준선",
                    "셀링 위주 중견 리그 지출 한계",
                    "중소/2부 리그 이적료 상한"
                ]
            }))

_part5_end = True

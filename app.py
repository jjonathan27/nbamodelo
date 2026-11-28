import importlib
import json
import math
import re
import time
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import requests
import streamlit as st
from nba_api.stats.static import teams as nba_teams

# ==============================================================================
# CONFIGURACIÓN DE PÁGINA Y ESTILOS VISUALES
# ==============================================================================
st.set_page_config(
    page_title="NBA Picks • Research y Valor Real",
    page_icon="🏀",
    layout="wide",
    initial_sidebar_state="expanded",
)

CONFIG_PATH = Path(__file__).resolve().parent / ".nba_config.json"

st.markdown(
    """
<style>
.block-container { padding-top: 1.2rem; padding-bottom: 2.5rem; max-width: 1440px; }

.hero-banner {
    background: linear-gradient(135deg, #111827 0%, #1e293b 55%, #0f172a 100%);
    border: 1px solid #334155;
    border-radius: 18px;
    padding: 20px 24px;
    margin-bottom: 18px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
}
.hero-title { font-size: 1.72rem; font-weight: 900; color: #f8fafc; margin: 0; letter-spacing: -0.4px; }
.hero-sub { font-size: 0.88rem; color: #94a3b8; margin: 4px 0 0 0; }
.hero-pills { display: flex; gap: 8px; flex-wrap: wrap; }
.hero-pill {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    color: #e2e8f0;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
}
.hero-pill-live { background: rgba(16,185,129,0.15); border-color: rgba(16,185,129,0.45); color: #34d399; }

.pick-card {
    background: linear-gradient(160deg, #151b28 0%, #0d111a 100%);
    border: 1px solid #242e42;
    border-radius: 16px;
    padding: 16px 18px;
    margin-bottom: 14px;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.30);
}
.pick-over { border-top: 3px solid #10b981; }
.pick-under { border-top: 3px solid #ef4444; }
.card-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 10px; flex-wrap: wrap; }
.rank-num {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #334155;
    padding: 2px 9px;
    border-radius: 8px;
    font-size: 0.78rem;
    font-weight: 800;
}
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.73rem;
    font-weight: 800;
    letter-spacing: 0.25px;
    margin-right: 4px;
    margin-bottom: 2px;
}
.b-over { background: rgba(16, 185, 129, 0.18); color: #34d399; border: 1px solid rgba(16,185,129,0.4); }
.b-under { background: rgba(239, 68, 68, 0.18); color: #f87171; border: 1px solid rgba(239,68,68,0.4); }
.b-elite { background: rgba(251, 191, 36, 0.18); color: #fde047; border: 1px solid rgba(251,191,36,0.45); }
.b-solid { background: rgba(56, 189, 248, 0.16); color: #38bdf8; border: 1px solid rgba(56,189,248,0.4); }
.b-fair { background: rgba(148, 163, 184, 0.16); color: #cbd5e1; border: 1px solid rgba(148,163,184,0.35); }
.b-low { background: rgba(16, 185, 129, 0.14); color: #34d399; }
.b-mid { background: rgba(245, 158, 11, 0.16); color: #fbbf24; }
.b-high { background: rgba(239, 68, 68, 0.16); color: #f87171; }
.b-real { background: rgba(59, 130, 246, 0.18); color: #60a5fa; }
.b-est { background: rgba(148, 163, 184, 0.15); color: #cbd5e1; }
.b-boost { background: rgba(168, 85, 247, 0.18); color: #c084fc; border: 1px solid rgba(168,85,247,0.38); }
.b-ev-pos { background: rgba(16, 185, 129, 0.22); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.5); }
.b-ev-neg { background: rgba(239, 68, 68, 0.14); color: #fca5a5; border: 1px solid rgba(239,68,68,0.35); }
.b-tag { background: rgba(255,255,255,0.05); color: #cbd5e1; border: 1px solid rgba(255,255,255,0.08); }

.player-row { display: flex; justify-content: space-between; align-items: flex-end; gap: 10px; margin-bottom: 10px; }
.player-name { font-size: 1.18rem; font-weight: 900; color: #f8fafc; line-height: 1.15; }
.player-meta { font-size: 0.81rem; color: #94a3b8; margin-top: 3px; }
.line-box {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 12px;
    padding: 8px 14px;
    text-align: right;
    min-width: 158px;
}
.line-main { font-size: 1.14rem; font-weight: 900; color: #ffffff; }
.line-sub { font-size: 0.76rem; color: #94a3b8; margin-top: 2px; }

.conf-wrap { margin: 8px 0 10px 0; }
.conf-head { display: flex; justify-content: space-between; font-size: 0.77rem; color: #cbd5e1; font-weight: 700; margin-bottom: 4px; }
.conf-track { width: 100%; height: 7px; background: #1e293b; border-radius: 999px; overflow: hidden; }
.conf-fill-over { height: 100%; background: linear-gradient(90deg, #059669, #34d399); border-radius: 999px; }
.conf-fill-under { height: 100%; background: linear-gradient(90deg, #dc2626, #f87171); border-radius: 999px; }

.stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 10px;
    padding: 8px;
}
.st-cell { text-align: center; }
.st-lbl { display: block; font-size: 0.69rem; color: #94a3b8; }
.st-val { font-size: 0.87rem; font-weight: 800; color: #f1f5f9; }

.tags-row { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 10px; align-items: center; }
.alert-line { font-size: 0.77rem; color: #94a3b8; margin-top: 8px; padding-top: 7px; border-top: 1px solid rgba(255,255,255,0.06); }

.info-box {
    background: #131824;
    border: 1px solid #242e42;
    border-radius: 14px;
    padding: 15px 17px;
    height: 100%;
}
.info-title { font-size: 0.91rem; font-weight: 800; color: #f1f5f9; margin-bottom: 8px; }
.info-text { font-size: 0.84rem; color: #cbd5e1; line-height: 1.55; margin: 0; }
.game-pill-card {
    background: #131824;
    border: 1px solid #242e42;
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 10px;
}
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# PERSISTENCIA LOCAL DE API KEY
# ==============================================================================
def load_saved_api_key() -> str:
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            key = str(data.get("ODDS_API_KEY", "")).strip()
            if key:
                return key
        except Exception:
            pass
    try:
        key = str(st.secrets.get("ODDS_API_KEY", "")).strip()
        if key:
            return key
    except Exception:
        pass
    return ""


def save_api_key_local(api_key: str) -> None:
    CONFIG_PATH.write_text(
        json.dumps({"ODDS_API_KEY": api_key.strip()}, indent=2),
        encoding="utf-8",
    )


def clear_api_key_local() -> None:
    if CONFIG_PATH.exists():
        CONFIG_PATH.unlink(missing_ok=True)


# ==============================================================================
# UTILIDADES, MERCADOS, PROBABILIDAD Y SESIÓN HTTP
# ==============================================================================
try:
    curl_requests = importlib.import_module("curl_cffi.requests")
    USE_CURL_CFFI = True
except ImportError:
    curl_requests = None
    USE_CURL_CFFI = False

MARKETS_CONFIG = {
    "Puntos": {"col": "PTS", "odds_key": "player_points", "min_base": 6.0},
    "Rebotes": {"col": "REB", "odds_key": "player_rebounds", "min_base": 2.5},
    "Asistencias": {"col": "AST", "odds_key": "player_assists", "min_base": 2.0},
    "Triples": {"col": "FG3M", "odds_key": "player_threes", "min_base": 1.1},
    "PRA": {"col": "PRA", "odds_key": "player_points_rebounds_assists", "min_base": 11.0},
    "PR": {"col": "PR", "odds_key": "player_points_rebounds", "min_base": 9.0},
    "PA": {"col": "PA", "odds_key": "player_points_assists", "min_base": 8.0},
    "RA": {"col": "RA", "odds_key": "player_rebounds_assists", "min_base": 4.5},
}

ALL_NBA_TEAMS = nba_teams.get_teams()
TEAM_FULL_TO_ABBR = {t["full_name"].lower(): t["abbreviation"] for t in ALL_NBA_TEAMS}
TEAM_FULL_TO_ABBR["la clippers"] = "LAC"
TEAM_FULL_TO_ABBR["los angeles clippers"] = "LAC"
TEAM_NICK_TO_ABBR = {t["nickname"].lower(): t["abbreviation"] for t in ALL_NBA_TEAMS}
ABBR_TO_ID = {t["abbreviation"]: int(t["id"]) for t in ALL_NBA_TEAMS}


def normalize_name(name: str) -> str:
    if not isinstance(name, str):
        return ""
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    text = text.lower().strip()
    text = re.sub(r"[.'`-]", "", text)
    text = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", text)
    return re.sub(r"\s+", " ", text).strip()


def normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def to_decimal_odds(odds_val, odds_format: str) -> float | None:
    if odds_val is None or pd.isna(odds_val):
        return None
    val = float(odds_val)
    if odds_format == "decimal":
        return val if val > 1.0 else None
    if val >= 100:
        return 1.0 + (val / 100.0)
    if val <= -100:
        return 1.0 + (100.0 / abs(val))
    return None


def _build_nba_session():
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Origin": "https://www.nba.com",
        "Referer": "https://www.nba.com/",
        "x-nba-stats-origin": "stats",
        "x-nba-stats-token": "true",
    }
    if USE_CURL_CFFI and curl_requests is not None:
        sess = curl_requests.Session(impersonate="chrome")
        sess.headers.update(headers)
        return sess

    headers["User-Agent"] = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    )
    sess = requests.Session()
    sess.headers.update(headers)
    return sess


def fetch_nba_stats_table(endpoint: str, params: dict, retries: int = 2) -> pd.DataFrame:
    url = f"https://stats.nba.com/stats/{endpoint}"
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            sess = _build_nba_session()
            resp = sess.get(url, params=params, timeout=(5, 12))
            if resp.status_code != 200:
                raise RuntimeError(f"[{endpoint}] HTTP {resp.status_code}")
            data = resp.json()
            if "resultSets" in data and data["resultSets"]:
                rs = data["resultSets"][0]
            elif "resultSet" in data and data["resultSet"]:
                rs = data["resultSet"]
            else:
                raise RuntimeError(f"[{endpoint}] Respuesta inesperada")
            return pd.DataFrame(rs["rowSet"], columns=rs["headers"])
        except Exception as err:
            last_err = err
            if attempt < retries - 1:
                time.sleep(2.0 * (attempt + 1))

    if last_err is not None:
        raise last_err
    raise RuntimeError(f"[{endpoint}] Error al consultar stats.nba.com")


def get_season_strings(ref_date: date) -> tuple[str, str]:
    start_year = ref_date.year if ref_date.month >= 10 else ref_date.year - 1
    current = f"{start_year}-{str(start_year + 1)[-2:]}"
    previous = f"{start_year - 1}-{str(start_year)[-2:]}"
    return current, previous


def pace_tag(rank: int) -> str:
    if rank <= 10:
        return "Rápido"
    if rank >= 21:
        return "Lento"
    return "Medio"


def perm_tag(rank: int) -> str:
    if rank <= 10:
        return "Permisivo"
    if rank >= 21:
        return "Cerrado"
    return "Promedio"


# ==============================================================================
# EXTRACCIÓN: AGENDA + SPREAD/TOTAL + LESIONADOS + STATS NBA + ODDS API
# ==============================================================================
@st.cache_data(ttl=900, show_spinner=False)
def fetch_daily_games(game_date_str: str) -> pd.DataFrame:
    ymd = game_date_str.replace("-", "")
    url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={ymd}"
    resp = requests.get(url, timeout=20)
    resp.raise_for_status()
    data = resp.json()

    espn_to_nba = {
        "GS": "GSW",
        "NO": "NOP",
        "NY": "NYK",
        "SA": "SAS",
        "UTAH": "UTA",
        "WSH": "WAS",
    }

    rows = []
    for ev in data.get("events", []):
        comp = ev["competitions"][0]
        home = next(c for c in comp["competitors"] if c["homeAway"] == "home")
        away = next(c for c in comp["competitors"] if c["homeAway"] == "away")
        h_abbr = espn_to_nba.get(home["team"]["abbreviation"], home["team"]["abbreviation"])
        a_abbr = espn_to_nba.get(away["team"]["abbreviation"], away["team"]["abbreviation"])
        h_id = ABBR_TO_ID.get(h_abbr)
        a_id = ABBR_TO_ID.get(a_abbr)
        if not h_id or not a_id:
            continue

        spread_val = np.nan
        total_val = np.nan
        odds_detail = ""
        odds_list = comp.get("odds", [])
        if odds_list:
            o0 = odds_list[0]
            odds_detail = str(o0.get("details", "") or "")
            try:
                if o0.get("spread") is not None:
                    spread_val = abs(float(o0["spread"]))
            except Exception:
                pass
            try:
                if o0.get("overUnder") is not None:
                    total_val = float(o0["overUnder"])
            except Exception:
                pass

        rows.append(
            {
                "GAME_ID": ev["id"],
                "MATCHUP_LABEL": f"{a_abbr} @ {h_abbr}",
                "STATUS": ev.get("status", {}).get("type", {}).get("shortDetail", ""),
                "HOME_TEAM_ID": int(h_id),
                "HOME_ABBR": h_abbr,
                "AWAY_TEAM_ID": int(a_id),
                "AWAY_ABBR": a_abbr,
                "VEGAS_SPREAD": spread_val,
                "VEGAS_TOTAL": total_val,
                "ODDS_DETAIL": odds_detail,
            }
        )
    return pd.DataFrame(rows)


@st.cache_data(ttl=900, show_spinner=False)
def fetch_live_injuries() -> tuple[dict, pd.DataFrame]:
    url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries"
    try:
        resp = requests.get(url, timeout=20)
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return {}, pd.DataFrame()

    inj_map = {}
    rows = []
    for team_block in data.get("injuries", []):
        t_name = str(team_block.get("displayName", "")).lower().strip()
        t_abbr = TEAM_FULL_TO_ABBR.get(t_name, "")
        if not t_abbr:
            for nick, abbr in TEAM_NICK_TO_ABBR.items():
                if nick in t_name:
                    t_abbr = abbr
                    break

        for item in team_block.get("injuries", []):
            athlete = item.get("athlete", {})
            raw_name = athlete.get("displayName") or athlete.get("fullName") or ""
            norm_p = normalize_name(raw_name)
            if not norm_p:
                continue
            status_raw = str(item.get("status", "")).strip()
            st_low = status_raw.lower()
            if "out" in st_low or "susp" in st_low:
                cat = "OUT"
            elif "doubt" in st_low:
                cat = "DOUBTFUL"
            elif "quest" in st_low or "day-to-day" in st_low or "gtd" in st_low:
                cat = "GTD"
            elif "prob" in st_low:
                cat = "PROBABLE"
            else:
                cat = status_raw.upper() or "GTD"

            comment = str(item.get("shortComment") or item.get("longComment") or "").strip()
            inj_map[norm_p] = {
                "raw_name": raw_name,
                "status": status_raw or cat,
                "category": cat,
                "comment": comment[:140],
                "team_abbr": t_abbr,
            }
            rows.append(
                {
                    "Equipo": t_abbr or team_block.get("displayName", ""),
                    "Jugador": raw_name,
                    "Estado": cat,
                    "Detalle": comment[:110],
                }
            )

    return inj_map, pd.DataFrame(rows)


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_team_profiles(season: str, cutoff_date_str: str) -> pd.DataFrame:
    raw = fetch_nba_stats_table(
        "leaguegamelog",
        {
            "Counter": 0,
            "DateFrom": "",
            "DateTo": "",
            "Direction": "DESC",
            "LeagueID": "00",
            "PlayerOrTeam": "T",
            "Season": season,
            "SeasonType": "Regular Season",
            "Sorter": "DATE",
        },
    )
    if raw.empty:
        raise RuntimeError(f"Sin datos de equipos para la temporada {season}.")

    for col in [
        "MIN", "FGM", "FGA", "FG3M", "FG3A", "FTA", "OREB", "DREB", "REB", "AST", "TOV", "PTS"
    ]:
        raw[col] = pd.to_numeric(raw[col], errors="coerce").fillna(0.0)

    raw["TEAM_ID"] = pd.to_numeric(raw["TEAM_ID"], errors="coerce").astype(int)
    raw["GAME_DATE_DT"] = pd.to_datetime(raw["GAME_DATE"]).dt.date

    cutoff_dt = datetime.strptime(cutoff_date_str, "%Y-%m-%d").date()
    raw = raw[raw["GAME_DATE_DT"] < cutoff_dt].copy()
    if raw.empty:
        raise RuntimeError(f"No hay partidos previos al {cutoff_date_str} en la temporada {season}.")

    merged = raw.merge(
        raw[
            [
                "GAME_ID", "TEAM_ID", "FGA", "FG3M", "FG3A", "FTA",
                "OREB", "DREB", "REB", "AST", "TOV", "PTS",
            ]
        ],
        on="GAME_ID",
        suffixes=("", "_OPP"),
    )
    merged = merged[merged["TEAM_ID"] != merged["TEAM_ID_OPP"]].copy()

    game_min = np.where(merged["MIN"] > 100, merged["MIN"] / 5.0, merged["MIN"])
    game_min = np.where(game_min <= 0, 48.0, game_min)

    poss_own = merged["FGA"] + 0.44 * merged["FTA"] - merged["OREB"] + merged["TOV"]
    poss_opp = merged["FGA_OPP"] + 0.44 * merged["FTA_OPP"] - merged["OREB_OPP"] + merged["TOV_OPP"]
    merged["POSS"] = 0.5 * (poss_own + poss_opp)
    merged["GAME_PACE"] = merged["POSS"] * (48.0 / game_min)
    merged = merged.sort_values("GAME_DATE_DT", ascending=False)

    rows = []
    for tid, grp in merged.groupby("TEAM_ID"):
        total_poss = grp["POSS"].sum()
        off_rtg = (grp["PTS"].sum() / total_poss * 100.0) if total_poss > 0 else 112.0
        def_rtg = (grp["PTS_OPP"].sum() / total_poss * 100.0) if total_poss > 0 else 112.0
        rows.append(
            {
                "TEAM_ID": int(tid),
                "TEAM_NAME": grp["TEAM_NAME"].iloc[0],
                "PACE": grp["GAME_PACE"].mean(),
                "PACE_L10": grp.head(10)["GAME_PACE"].mean(),
                "DEF_RATING": def_rtg,
                "NET_RATING": off_rtg - def_rtg,
                "OPP_PTS": grp["PTS_OPP"].mean(),
                "OPP_FG3M": grp["FG3M_OPP"].mean(),
                "OPP_FG3A": grp["FG3A_OPP"].mean(),
                "OPP_AST": grp["AST_OPP"].mean(),
                "OPP_REB": grp["REB_OPP"].mean(),
                "OPP_OREB": grp["OREB_OPP"].mean(),
                "OPP_DREB": grp["DREB_OPP"].mean(),
                "TEAM_FTA_GEN": grp["FTA"].mean(),
            }
        )

    df = pd.DataFrame(rows)
    df["PACE_RANK"] = df["PACE"].rank(ascending=False, method="min").fillna(15).astype(int)
    df["OPP_PTS_RANK"] = df["OPP_PTS"].rank(ascending=False, method="min").fillna(15).astype(int)
    df["OPP_FG3M_RANK"] = df["OPP_FG3M"].rank(ascending=False, method="min").fillna(15).astype(int)
    df["OPP_AST_RANK"] = df["OPP_AST"].rank(ascending=False, method="min").fillna(15).astype(int)
    df["OPP_REB_RANK"] = df["OPP_REB"].rank(ascending=False, method="min").fillna(15).astype(int)
    df["OPP_OREB_RANK"] = df["OPP_OREB"].rank(ascending=False, method="min").fillna(15).astype(int)
    df["OPP_DREB_RANK"] = df["OPP_DREB"].rank(ascending=False, method="min").fillna(15).astype(int)
    df["FTA_GEN_RANK"] = df["TEAM_FTA_GEN"].rank(ascending=False, method="min").fillna(15).astype(int)
    return df


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_player_logs(season: str, include_prev: bool, prev_season: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    def _load(s: str) -> pd.DataFrame:
        df = fetch_nba_stats_table(
            "leaguegamelog",
            {
                "Counter": 0,
                "DateFrom": "",
                "DateTo": "",
                "Direction": "DESC",
                "LeagueID": "00",
                "PlayerOrTeam": "P",
                "Season": s,
                "SeasonType": "Regular Season",
                "Sorter": "DATE",
            },
        )
        for col in [
            "MIN", "FGM", "FGA", "FG3M", "FG3A", "FTM", "FTA",
            "OREB", "DREB", "REB", "AST", "PF", "PTS",
        ]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
        df["PRA"] = df["PTS"] + df["REB"] + df["AST"]
        df["PR"] = df["PTS"] + df["REB"]
        df["PA"] = df["PTS"] + df["AST"]
        df["RA"] = df["REB"] + df["AST"]
        df["PLAYER_ID"] = pd.to_numeric(df["PLAYER_ID"], errors="coerce").astype(int)
        df["TEAM_ID"] = pd.to_numeric(df["TEAM_ID"], errors="coerce").astype(int)
        df["GAME_DATE_DT"] = pd.to_datetime(df["GAME_DATE"]).dt.date
        df["OPP_ABBR"] = df["MATCHUP"].str.split().str[-1]
        df["IS_HOME"] = df["MATCHUP"].str.contains("vs.", regex=False)
        df["SEASON_LABEL"] = s
        return df

    time.sleep(0.8)
    cur = _load(season)
    if include_prev:
        time.sleep(0.8)
        prev = _load(prev_season)
        combined = pd.concat([cur, prev], ignore_index=True)
    else:
        combined = cur.copy()
    return cur, combined


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_market_lines_odds_api(
    api_key: str,
    matchup_labels: tuple[str, ...],
    odds_format: str = "decimal",
) -> tuple[dict, str]:
    base_url = "https://api.the-odds-api.com/v4/sports/basketball_nba"
    ev_resp = requests.get(f"{base_url}/events", params={"apiKey": api_key}, timeout=20)
    ev_resp.raise_for_status()
    events = ev_resp.json()
    remaining = ev_resp.headers.get("x-requests-remaining", "?")

    target_set = set(matchup_labels)
    matched_events = []
    for ev in events:
        h_abbr = TEAM_FULL_TO_ABBR.get(ev.get("home_team", "").lower(), "")
        a_abbr = TEAM_FULL_TO_ABBR.get(ev.get("away_team", "").lower(), "")
        if f"{a_abbr} @ {h_abbr}" in target_set:
            matched_events.append(ev["id"])

    if not matched_events:
        return {}, str(remaining)

    key_to_label = {v["odds_key"]: k for k, v in MARKETS_CONFIG.items()}
    markets_param = ",".join(key_to_label.keys())
    preferred_books = ["pinnacle", "fanduel", "draftkings", "betmgm", "betrivers", "caesars"]

    lines_map = {}
    for ev_id in matched_events:
        r = requests.get(
            f"{base_url}/events/{ev_id}/odds",
            params={
                "apiKey": api_key,
                "regions": "us",
                "markets": markets_param,
                "oddsFormat": odds_format,
            },
            timeout=25,
        )
        if r.status_code != 200:
            continue
        remaining = r.headers.get("x-requests-remaining", remaining)
        payload = r.json()
        bookmakers = payload.get("bookmakers", [])
        bookmakers.sort(
            key=lambda b: preferred_books.index(b["key"])
            if b["key"] in preferred_books
            else 99
        )

        for bm in bookmakers:
            bm_title = bm.get("title", bm.get("key", "Mercado"))
            for mkt in bm.get("markets", []):
                m_label = key_to_label.get(mkt.get("key"))
                if not m_label:
                    continue
                grouped = {}
                for out in mkt.get("outcomes", []):
                    p_name = normalize_name(out.get("description", ""))
                    side = out.get("name", "")
                    point = out.get("point")
                    price = out.get("price")
                    if not p_name or point is None:
                        continue
                    entry = grouped.setdefault(
                        (p_name, float(point)),
                        {"line": float(point), "over_odds": None, "under_odds": None, "book": bm_title},
                    )
                    if side == "Over":
                        entry["over_odds"] = price
                    elif side == "Under":
                        entry["under_odds"] = price

                for (p_name, _pt), info in grouped.items():
                    if (p_name, m_label) not in lines_map and (
                        info["over_odds"] is not None or info["under_odds"] is not None
                    ):
                        lines_map[(p_name, m_label)] = info

    return lines_map, str(remaining)


# ==============================================================================
# MOTOR DE RESEARCH + VALOR REAL (+EV) + NIVELES DE CALIDAD + PENALIZACIÓN H2H
# ==============================================================================
def build_picks_dataframe(
    games_df: pd.DataFrame,
    team_df: pd.DataFrame,
    cur_logs: pd.DataFrame,
    all_logs: pd.DataFrame,
    selected_date: date,
    active_days: int,
    market_lines: dict,
    only_real_lines: bool,
    inj_map: dict,
    use_live_injuries: bool,
    exclude_out: bool,
    odds_format: str,
) -> pd.DataFrame:
    if games_df.empty or cur_logs.empty:
        return pd.DataFrame()

    team_schedule = {}
    for _, g in games_df.iterrows():
        team_schedule[g["HOME_TEAM_ID"]] = {
            "MATCHUP": g["MATCHUP_LABEL"],
            "LOC": "Local",
            "IS_HOME": True,
            "OPP_ID": g["AWAY_TEAM_ID"],
            "OPP_ABBR": g["AWAY_ABBR"],
            "VEGAS_SPREAD": g["VEGAS_SPREAD"],
            "VEGAS_TOTAL": g["VEGAS_TOTAL"],
        }
        team_schedule[g["AWAY_TEAM_ID"]] = {
            "MATCHUP": g["MATCHUP_LABEL"],
            "LOC": "Visita",
            "IS_HOME": False,
            "OPP_ID": g["HOME_TEAM_ID"],
            "OPP_ABBR": g["HOME_ABBR"],
            "VEGAS_SPREAD": g["VEGAS_SPREAD"],
            "VEGAS_TOTAL": g["VEGAS_TOTAL"],
        }

    yesterday = selected_date - timedelta(days=1)
    three_days_ago = selected_date - timedelta(days=3)
    teams_b2b = set(cur_logs.loc[cur_logs["GAME_DATE_DT"] == yesterday, "TEAM_ID"].unique())

    recent_team_dates = (
        cur_logs[cur_logs["GAME_DATE_DT"] >= three_days_ago][["TEAM_ID", "GAME_DATE_DT"]]
        .drop_duplicates()
        .groupby("TEAM_ID")["GAME_DATE_DT"]
        .count()
    )
    teams_3in4 = set(recent_team_dates[recent_team_dates >= 2].index.tolist())

    team_lookup = team_df.set_index("TEAM_ID").to_dict("index")
    lg_pace = float(team_df["PACE"].mean())
    lg_pts = float(team_df["OPP_PTS"].mean())
    lg_fg3m = float(team_df["OPP_FG3M"].mean())
    lg_ast = float(team_df["OPP_AST"].mean())
    lg_reb = float(team_df["OPP_REB"].mean())

    cur_sorted = cur_logs.sort_values("GAME_DATE_DT", ascending=False)
    latest_players = (
        cur_sorted.groupby("PLAYER_ID")
        .first()[["PLAYER_NAME", "TEAM_ID", "TEAM_ABBREVIATION", "GAME_DATE_DT"]]
        .reset_index()
    )
    cur_grouped = {pid: grp for pid, grp in cur_sorted.groupby("PLAYER_ID")}
    all_grouped = {
        pid: grp
        for pid, grp in all_logs.sort_values("GAME_DATE_DT", ascending=False).groupby("PLAYER_ID")
    }

    team_key_outs: dict[int, list[str]] = {}
    if use_live_injuries and inj_map:
        for _, p in latest_players[latest_players["TEAM_ID"].isin(team_schedule.keys())].iterrows():
            pid = int(p["PLAYER_ID"])
            tid = int(p["TEAM_ID"])
            norm_p = normalize_name(p["PLAYER_NAME"])
            inj_info = inj_map.get(norm_p)
            if inj_info and inj_info["category"] == "OUT":
                grp = cur_grouped.get(pid)
                if grp is not None and not grp.empty:
                    if float(grp["MIN"].mean()) >= 22.0 or float(grp["FGA"].mean()) >= 11.0:
                        team_key_outs.setdefault(tid, []).append(p["PLAYER_NAME"])

    cutoff = selected_date - timedelta(days=active_days)
    eligible = latest_players[
        (latest_players["TEAM_ID"].isin(team_schedule.keys()))
        & (latest_players["GAME_DATE_DT"] >= cutoff)
    ]

    rows = []
    for _, p in eligible.iterrows():
        pid = int(p["PLAYER_ID"])
        tid = int(p["TEAM_ID"])
        sched = team_schedule[tid]
        opp_id = int(sched["OPP_ID"])
        opp_abbr = sched["OPP_ABBR"]
        p_name = p["PLAYER_NAME"]
        norm_p = normalize_name(p_name)

        inj_info = inj_map.get(norm_p) if use_live_injuries else None
        inj_cat = inj_info["category"] if inj_info else "SANO"
        inj_comment = inj_info["comment"] if inj_info else ""
        if exclude_out and inj_cat == "OUT":
            continue

        p_cur = cur_grouped.get(pid)
        if p_cur is None or len(p_cur) < 3:
            continue

        gp = len(p_cur)
        l5 = p_cur.head(5)
        l10 = p_cur.head(10)

        min_s = float(p_cur["MIN"].mean())
        min_l5 = float(l5["MIN"].mean())
        if min_s < 14.0 and min_l5 < 14.0:
            continue

        fga_s, fga_l5 = float(p_cur["FGA"].mean()), float(l5["FGA"].mean())
        fg3a_s, fg3a_l5 = float(p_cur["FG3A"].mean()), float(l5["FG3A"].mean())
        fta_l5 = float(l5["FTA"].mean())
        pf_s = float(p_cur["PF"].mean())
        min_std = float(l10["MIN"].std()) if len(l10) >= 3 else 0.0

        key_outs_own = [n for n in team_key_outs.get(tid, []) if n != p_name]
        key_outs_opp = team_key_outs.get(opp_id, [])
        usage_boost_mult = 1.0 + min(0.07, 0.035 * len(key_outs_own)) if key_outs_own else 1.0

        own_t = team_lookup.get(tid, {})
        opp_t = team_lookup.get(opp_id, {})

        opp_pace = float(opp_t.get("PACE", lg_pace))
        opp_pace_l10 = float(opp_t.get("PACE_L10", opp_pace))
        opp_pace_rank = int(opp_t.get("PACE_RANK", 15))
        opp_pts = float(opp_t.get("OPP_PTS", lg_pts))
        opp_pts_rank = int(opp_t.get("OPP_PTS_RANK", 15))
        opp_fg3m = float(opp_t.get("OPP_FG3M", lg_fg3m))
        opp_fg3m_rank = int(opp_t.get("OPP_FG3M_RANK", 15))
        opp_ast = float(opp_t.get("OPP_AST", lg_ast))
        opp_ast_rank = int(opp_t.get("OPP_AST_RANK", 15))
        opp_reb = float(opp_t.get("OPP_REB", lg_reb))
        opp_oreb = float(opp_t.get("OPP_OREB", 10.5))
        opp_dreb = float(opp_t.get("OPP_DREB", 33.5))
        opp_reb_rank = int(opp_t.get("OPP_REB_RANK", 15))
        opp_oreb_rank = int(opp_t.get("OPP_OREB_RANK", 15))
        opp_dreb_rank = int(opp_t.get("OPP_DREB_RANK", 15))
        opp_fta_rank = int(opp_t.get("FTA_GEN_RANK", 15))

        vegas_spread = sched["VEGAS_SPREAD"]
        vegas_total = sched["VEGAS_TOTAL"]
        net_diff = abs(float(own_t.get("NET_RATING", 0.0)) - float(opp_t.get("NET_RATING", 0.0)))
        blowout_risk = (
            (not np.isnan(vegas_spread) and vegas_spread >= 10.5)
            or (np.isnan(vegas_spread) and net_diff >= 8.5)
        )

        own_b2b = tid in teams_b2b
        opp_b2b = opp_id in teams_b2b
        own_3in4 = (tid in teams_3in4) and not own_b2b

        p_all = all_grouped.get(pid, p_cur)
        p_h2h = p_all[p_all["OPP_ABBR"] == opp_abbr].head(5)
        h2h_gp = len(p_h2h)

        p_split = p_cur[p_cur["IS_HOME"] == sched["IS_HOME"]]
        split_gp = len(p_split)

        for market_label, mcfg in MARKETS_CONFIG.items():
            stat_col = mcfg["col"]
            avg_s = float(p_cur[stat_col].mean())
            avg_l10 = float(l10[stat_col].mean())
            med_l10 = float(l10[stat_col].median())
            avg_l5 = float(l5[stat_col].mean())
            h2h_avg = float(p_h2h[stat_col].mean()) if h2h_gp > 0 else np.nan
            split_avg = float(p_split[stat_col].mean()) if split_gp >= 4 else np.nan
            stat_std = float(p_cur[stat_col].std()) if gp >= 3 else 0.0

            if stat_col == "FG3M" and fg3a_s < 2.2 and fg3a_l5 < 2.2:
                continue

            real_info = market_lines.get((norm_p, market_label))
            if only_real_lines and not real_info:
                continue

            if real_info:
                line = float(real_info["line"])
                over_odds = real_info["over_odds"]
                under_odds = real_info["under_odds"]
                source_tag = real_info["book"]
                is_real = True
            else:
                baseline = 0.45 * avg_s + 0.30 * avg_l10 + 0.25 * med_l10
                if baseline < mcfg["min_base"]:
                    continue
                if stat_col == "FG3M":
                    line = max(0.5, float(round(baseline - 0.15) + 0.5))
                else:
                    line = max(0.5, float(np.floor(baseline) + 0.5))
                over_odds = None
                under_odds = None
                source_tag = "Línea estimada"
                is_real = False

            proj_base = 0.40 * avg_l5 + 0.30 * avg_l10 + 0.30 * avg_s
            if not np.isnan(split_avg):
                proj_base = 0.85 * proj_base + 0.15 * split_avg
            if h2h_gp >= 2 and not np.isnan(h2h_avg):
                proj_base = 0.85 * proj_base + 0.15 * h2h_avg

            pace_blend = 0.5 * opp_pace + 0.5 * opp_pace_l10
            pace_mult = 1.0 + 0.45 * ((pace_blend - lg_pace) / max(lg_pace, 1.0))

            total_mult = 1.0
            if not np.isnan(vegas_total):
                total_mult = 1.0 + 0.25 * ((vegas_total - 226.0) / 226.0)

            if stat_col == "PTS":
                match_mult = 1.0 + 0.40 * ((opp_pts - lg_pts) / max(lg_pts, 1.0))
                fav_over_ctx = ((31 - opp_pace_rank) + (31 - opp_pts_rank)) / 60.0 * 100.0
                def_tag = f"Pts rival: {perm_tag(opp_pts_rank)} (#{opp_pts_rank})"
            elif stat_col == "REB":
                match_mult = 1.0 + 0.55 * ((opp_reb - lg_reb) / max(lg_reb, 1.0))
                fav_over_ctx = ((31 - opp_reb_rank) * 0.65 + (31 - opp_pace_rank) * 0.35) / 30.0 * 100.0
                def_tag = f"Reb rival: {perm_tag(opp_reb_rank)} (#{opp_reb_rank})"
            elif stat_col == "AST":
                match_mult = 1.0 + 0.50 * ((opp_ast - lg_ast) / max(lg_ast, 1.0))
                fav_over_ctx = ((31 - opp_ast_rank) * 0.65 + (31 - opp_pace_rank) * 0.35) / 30.0 * 100.0
                def_tag = f"Ast rival: {perm_tag(opp_ast_rank)} (#{opp_ast_rank})"
            elif stat_col == "FG3M":
                match_mult = 1.0 + 0.55 * ((opp_fg3m - lg_fg3m) / max(lg_fg3m, 1.0))
                fav_over_ctx = ((31 - opp_fg3m_rank) * 0.70 + (31 - opp_pace_rank) * 0.30) / 30.0 * 100.0
                def_tag = f"Triples rival: {perm_tag(opp_fg3m_rank)} (#{opp_fg3m_rank})"
            elif stat_col == "PR":
                match_mult = 1.0 + 0.45 * (((opp_pts + opp_reb) - (lg_pts + lg_reb)) / max(lg_pts + lg_reb, 1.0))
                fav_over_ctx = ((31 - opp_pts_rank) + (31 - opp_reb_rank) + (31 - opp_pace_rank)) / 90.0 * 100.0
                def_tag = f"Pts #{opp_pts_rank} • Reb #{opp_reb_rank}"
            elif stat_col == "PA":
                match_mult = 1.0 + 0.45 * (((opp_pts + opp_ast) - (lg_pts + lg_ast)) / max(lg_pts + lg_ast, 1.0))
                fav_over_ctx = ((31 - opp_pts_rank) + (31 - opp_ast_rank) + (31 - opp_pace_rank)) / 90.0 * 100.0
                def_tag = f"Pts #{opp_pts_rank} • Ast #{opp_ast_rank}"
            elif stat_col == "RA":
                match_mult = 1.0 + 0.50 * (((opp_reb + opp_ast) - (lg_reb + lg_ast)) / max(lg_reb + lg_ast, 1.0))
                fav_over_ctx = ((31 - opp_reb_rank) + (31 - opp_ast_rank) + (31 - opp_pace_rank)) / 90.0 * 100.0
                def_tag = f"Reb #{opp_reb_rank} • Ast #{opp_ast_rank}"
            else:
                match_mult = 1.0 + 0.45 * (
                    ((opp_pts + opp_reb + opp_ast) - (lg_pts + lg_reb + lg_ast))
                    / max(lg_pts + lg_reb + lg_ast, 1.0)
                )
                fav_over_ctx = (
                    ((31 - opp_pts_rank) + (31 - opp_reb_rank) + (31 - opp_ast_rank) + (31 - opp_pace_rank))
                    / 120.0
                    * 100.0
                )
                def_tag = f"Pts #{opp_pts_rank} • Reb #{opp_reb_rank} • Ast #{opp_ast_rank}"

            n_outs = len(key_outs_own)
            if n_outs > 0:
                if stat_col in ("PTS", "AST", "PRA", "PR", "PA", "RA"):
                    market_usage_mult = 1.0 + min(0.16, 0.06 * n_outs)
                else:
                    market_usage_mult = 1.0 + min(0.12, 0.045 * n_outs)
            else:
                market_usage_mult = 1.0

            fatigue_mult = 0.96 if own_b2b else (0.98 if own_3in4 else 1.0)
            proj = round(
                proj_base * pace_mult * match_mult * total_mult * fatigue_mult * market_usage_mult,
                1,
            )

            line_inflated_by_outs = (
                is_real
                and (n_outs >= 1)
                and (avg_l10 > 0)
                and (line >= avg_l10 * 1.15)
            )
            sigma = max(stat_std, max(1.35, 0.32 * max(line, 1.0)))

            for side in ["OVER", "UNDER"]:
                if side == "OVER":
                    h_l5 = int((l5[stat_col] > line).sum())
                    h_l10 = int((l10[stat_col] > line).sum())
                    h_s = int((p_cur[stat_col] > line).sum())
                    h_h2h = int((p_h2h[stat_col] > line).sum()) if h2h_gp > 0 else 0
                    edge_val = proj - line
                    ctx_score = fav_over_ctx
                    odds_val = over_odds
                else:
                    h_l5 = int((l5[stat_col] < line).sum())
                    h_l10 = int((l10[stat_col] < line).sum())
                    h_s = int((p_cur[stat_col] < line).sum())
                    h_h2h = int((p_h2h[stat_col] < line).sum()) if h2h_gp > 0 else 0
                    edge_val = line - proj
                    ctx_score = 100.0 - fav_over_ctx
                    odds_val = under_odds

                pct_l5 = (h_l5 / len(l5)) * 100.0
                pct_l10 = (h_l10 / len(l10)) * 100.0
                pct_s = (h_s / gp) * 100.0
                pct_h2h = (h_h2h / h2h_gp) * 100.0 if h2h_gp > 0 else 50.0

                margin_pct = (edge_val / max(line, 1.0)) * 100.0
                margin_score = float(np.clip(50.0 + margin_pct * 2.8, 0.0, 100.0))

                risks = []
                penalty = 0.0

                if inj_cat == "DOUBTFUL":
                    risks.append("En duda muy alta (Doubtful)")
                    penalty += 22.0
                elif inj_cat == "GTD":
                    risks.append("En duda hoy (Questionable / GTD)")
                    penalty += 12.0
                elif inj_cat == "OUT":
                    risks.append("Reportado FUERA (OUT)")
                    penalty += 40.0

                if h2h_gp >= 3 and pct_h2h <= 25.0:
                    risks.append(f"Mal historial vs {opp_abbr} ({h_h2h}/{h2h_gp})")
                    penalty += 11.0 if h_h2h == 0 else 8.0

                if side == "OVER":
                    if own_b2b:
                        risks.append("Back-to-back (cansancio)")
                        penalty += 8.0
                    elif own_3in4:
                        risks.append("3° juego en 4 noches")
                        penalty += 5.0
                    if blowout_risk:
                        sp_txt = f"Spread {vegas_spread:g}" if not np.isnan(vegas_spread) else f"Dif. nivel {net_diff:.1f}"
                        risks.append(f"Riesgo de paliza ({sp_txt})")
                        penalty += 10.0
                    if min_std >= 5.5 or (min_l5 - min_s) <= -4.0:
                        risks.append("Minutos irregulares")
                        penalty += 8.0
                    if pf_s >= 3.2 and opp_fta_rank <= 10:
                        risks.append("Riesgo de faltas")
                        penalty += 6.0
                    if stat_col in ("PTS", "PRA", "PR", "PA") and (fga_l5 - fga_s) <= -2.5:
                        risks.append("Volumen de tiros a la baja")
                        penalty += 6.0
                    if stat_col == "FG3M" and (fg3a_l5 - fg3a_s) <= -1.5:
                        risks.append("Intentando menos triples")
                        penalty += 7.0
                else:
                    if n_outs >= 2:
                        risks.append(
                            f"TRAMPA UNDER: {n_outs} bajas clave ({', '.join(key_outs_own[:3])})"
                        )
                        penalty += 24.0
                    elif n_outs == 1:
                        risks.append(
                            f"Baja clave en su equipo ({key_outs_own[0]}): tendrá más balón"
                        )
                        penalty += 12.0

                    if line_inflated_by_outs:
                        risks.append("Línea inflada por bajas (trampa de UNDER)")
                        penalty += 10.0

                    if opp_b2b:
                        risks.append("Rival cansado (defensa más floja)")
                        penalty += 6.0
                    if opp_pace_rank <= 8:
                        risks.append("Rival muy rápido (más posesiones)")
                        penalty += 8.0
                    if stat_col in ("PTS", "PRA", "PR", "PA") and (fga_l5 - fga_s) >= 2.2:
                        risks.append("Está tirando mucho más últimamente")
                        penalty += 8.0
                    if stat_col == "FG3M" and (fg3a_l5 - fg3a_s) >= 1.5:
                        risks.append("Intentando más triples últimamente")
                        penalty += 8.0
                    if min_l5 - min_s >= 3.5:
                        risks.append("Aumento reciente de minutos")
                        penalty += 7.0
                    if stat_col in ("REB", "PR", "RA", "PRA") and opp_reb_rank <= 6:
                        risks.append("Rival permite demasiados rebotes")
                        penalty += 7.0
                    if stat_col in ("AST", "PA", "RA", "PRA") and opp_ast_rank <= 6:
                        risks.append("Rival permite demasiadas asistencias")
                        penalty += 7.0

                if gp < 6:
                    risks.append(f"Muestra corta ({gp} juegos)")
                    penalty += 8.0

                risk_level = (
                    "ALTO" if penalty >= 15 else ("MEDIO" if penalty >= 7 else "BAJO")
                )

                raw_conf = (
                    0.28 * pct_l5
                    + 0.24 * pct_l10
                    + 0.24 * margin_score
                    + 0.14 * ctx_score
                    + 0.10 * pct_h2h
                )
                conf = round(float(np.clip(raw_conf - penalty, 0.0, 99.0)), 1)

                # Un pick con Riesgo ALTO nunca puede salir como Élite
                if conf >= 75.0 and risk_level != "ALTO":
                    tier_label = "🔥 ÉLITE"
                    tier_code = "ELITE"
                elif conf >= 68.0 and risk_level != "ALTO":
                    tier_label = "✅ SÓLIDO"
                    tier_code = "SOLIDO"
                else:
                    tier_label = "🟡 JUSTO"
                    tier_code = "JUSTO"

                # Probabilidad calibrada: si es UNDER con bajas clave, el historial viejo pesa mucho menos
                prob_dist = normal_cdf(edge_val / sigma) * 100.0
                emp_blend = 0.35 * pct_l5 + 0.35 * pct_l10 + 0.20 * pct_s + 0.10 * pct_h2h
                if side == "UNDER" and n_outs >= 1:
                    stale_shrink = 0.60 if n_outs >= 2 else 0.40
                    emp_shrunk = (1.0 - stale_shrink) * emp_blend + stale_shrink * 50.0
                    raw_prob = 0.70 * prob_dist + 0.30 * emp_shrunk
                else:
                    emp_shrunk = 0.80 * emp_blend + 0.20 * 50.0
                    raw_prob = 0.55 * prob_dist + 0.45 * emp_shrunk

                prob_model = round(float(np.clip(raw_prob - 0.38 * penalty, 18.0, 82.0)), 1)

                dec_odds = to_decimal_odds(odds_val, odds_format)
                if dec_odds is not None:
                    prob_book = round((1.0 / dec_odds) * 100.0, 1)
                    ev_pct = round(((prob_model / 100.0) * dec_odds - 1.0) * 100.0, 1)
                else:
                    prob_book = np.nan
                    ev_pct = np.nan

                rows.append(
                    {
                        "PLAYER_ID": pid,
                        "Jugador": p_name,
                        "Equipo": p["TEAM_ABBREVIATION"],
                        "Rival": opp_abbr,
                        "Partido": sched["MATCHUP"],
                        "Condición": sched["LOC"],
                        "Estado_Salud": inj_cat,
                        "Detalle_Lesión": inj_comment,
                        "Bajas_Equipo": ", ".join(key_outs_own[:3]) if key_outs_own else "Ninguna baja clave",
                        "Bajas_Rival": ", ".join(key_outs_opp[:3]) if key_outs_opp else "Ninguna baja clave",
                        "Boost_Uso": len(key_outs_own) > 0,
                        "Mercado": market_label,
                        "STAT_COL": stat_col,
                        "Pick": side,
                        "Línea": line,
                        "Apuesta": f"{side} {line:g} {market_label}",
                        "Momio": odds_val,
                        "Momio_Dec": dec_odds if dec_odds is not None else np.nan,
                        "Prob_Modelo": prob_model,
                        "Prob_Casa": prob_book,
                        "Valor_EV": ev_pct,
                        "Nivel": tier_label,
                        "Nivel_Code": tier_code,
                        "Fuente": source_tag,
                        "Es_Real": is_real,
                        "Proyección": proj,
                        "Ventaja": round(edge_val, 1),
                        "Confianza": conf,
                        "Riesgo": risk_level,
                        "Penalización": penalty,
                        "Alertas": " • ".join(risks) if risks else "Sin alertas importantes",
                        "Aciertos_L5": f"{h_l5}/{len(l5)}",
                        "Pct_L5": round(pct_l5, 0),
                        "Aciertos_L10": f"{h_l10}/{len(l10)}",
                        "Pct_L10": round(pct_l10, 0),
                        "Aciertos_Temp": f"{h_s}/{gp}",
                        "Aciertos_H2H": f"{h_h2h}/{h2h_gp}" if h2h_gp > 0 else "Sin duelos",
                        "Prom_L5": round(avg_l5, 1),
                        "Prom_L10": round(avg_l10, 1),
                        "Prom_Temp": round(avg_s, 1),
                        "Prom_Split": round(split_avg, 1) if not np.isnan(split_avg) else None,
                        "Split_PJ": split_gp,
                        "Prom_H2H": round(h2h_avg, 1) if not np.isnan(h2h_avg) else None,
                        "H2H_PJ": h2h_gp,
                        "Min_L5": round(min_l5, 1),
                        "Min_Temp": round(min_s, 1),
                        "Tiros_L5": round(fga_l5, 1),
                        "Tiros_Temp": round(fga_s, 1),
                        "Triples_Int_L5": round(fg3a_l5, 1),
                        "Libres_L5": round(fta_l5, 1),
                        "Ritmo_Rival": round(opp_pace, 1),
                        "Ritmo_Rival_L10": round(opp_pace_l10, 1),
                        "Ritmo_Etiqueta": f"{pace_tag(opp_pace_rank)} (#{opp_pace_rank})",
                        "Def_Mercado_Tag": def_tag,
                        "Reb_Perm_Tot": round(opp_reb, 1),
                        "Reb_Perm_Of": round(opp_oreb, 1),
                        "Reb_Perm_Def": round(opp_dreb, 1),
                        "Reb_Rank_Tot": opp_reb_rank,
                        "Reb_Rank_Of": opp_oreb_rank,
                        "Reb_Rank_Def": opp_dreb_rank,
                        "Triples_Perm_Rival": round(opp_fg3m, 1),
                        "Triples_Rank_Rival": opp_fg3m_rank,
                        "Ast_Perm_Rival": round(opp_ast, 1),
                        "Ast_Rank_Rival": opp_ast_rank,
                        "Spread_Vegas": vegas_spread,
                        "Total_Vegas": vegas_total,
                    }
                )

    df = pd.DataFrame(rows)
    if df.empty:
        return df
    return df.sort_values(["Confianza", "Pct_L10", "Ventaja"], ascending=False).reset_index(drop=True)


# ==============================================================================
# BARRA LATERAL
# ==============================================================================
if "api_key_value" not in st.session_state:
    st.session_state["api_key_value"] = load_saved_api_key()

with st.sidebar:
    st.header("⚙️ Configuración")
    selected_date = st.date_input("📅 Fecha de partidos", value=date.today())
    cur_season, prev_season = get_season_strings(selected_date)

    st.divider()
    st.subheader("🏥 Lesionados en vivo")
    is_today_or_future = selected_date >= date.today()
    use_live_injuries = st.checkbox(
        "Usar reporte de lesionados hoy (ESPN)",
        value=is_today_or_future,
        help="Desactívalo solo si estás revisando una fecha pasada.",
    )
    exclude_out = st.checkbox(
        "Ocultar jugadores confirmados OUT",
        value=True,
        disabled=not use_live_injuries,
    )

    st.divider()
    st.subheader("🎰 Líneas reales (opcional)")
    api_key_input = st.text_input(
        "API Key de The Odds API",
        value=st.session_state["api_key_value"],
        type="password",
        placeholder="Pega tu clave y dale Guardar",
    )

    k_col1, k_col2 = st.columns(2)
    with k_col1:
        if st.button("💾 Guardar clave", use_container_width=True):
            save_api_key_local(api_key_input)
            st.session_state["api_key_value"] = api_key_input.strip()
            st.cache_data.clear()
            st.success("Clave guardada")
            st.rerun()
    with k_col2:
        if st.button("🗑️ Borrar", use_container_width=True):
            clear_api_key_local()
            st.session_state["api_key_value"] = ""
            st.cache_data.clear()
            st.rerun()

    odds_api_key = api_key_input.strip()
    if odds_api_key:
        st.caption("🔐 Clave activa en este equipo.")
    else:
        st.caption("ℹ️ Sin clave: usa líneas estimadas calibradas.")

    odds_format = st.radio(
        "Formato de momio",
        ["decimal", "american"],
        format_func=lambda x: "Decimal (1.87)" if x == "decimal" else "Americano (-115)",
        horizontal=True,
    )
    only_real_lines = st.checkbox(
        "Solo jugadores con línea real publicada",
        value=bool(odds_api_key),
        disabled=not bool(odds_api_key),
    )

    st.divider()
    with st.expander("Opciones avanzadas", expanded=False):
        season_input = st.text_input("Temporada NBA", value=cur_season)
        include_prev_h2h = st.checkbox(
            f"Usar temporada {prev_season} para historial vs rival", value=True
        )
        active_days = st.slider("Días máximos sin jugar", 5, 30, 14)

    if st.button("🔄 Actualizar todo", use_container_width=True, type="primary"):
        st.cache_data.clear()
        st.rerun()


# ==============================================================================
# CARGA DE DATOS (ANTI-FUGA ESTRICTO < selected_date)
# ==============================================================================
date_str = selected_date.strftime("%Y-%m-%d")
try:
    with st.status(f"Cargando datos NBA del {date_str}...", expanded=True) as status:
        status.write("1/5 Obteniendo agenda de partidos (ESPN)...")
        games_df = fetch_daily_games(date_str)
        if games_df.empty:
            status.update(label=f"Sin partidos NBA para el {date_str}", state="complete", expanded=False)
            st.warning(f"No hay partidos NBA programados para el {date_str}. Elige otra fecha.")
            st.stop()

        status.write("2/5 Obteniendo reporte de lesionados...")
        inj_map, inj_df = fetch_live_injuries() if use_live_injuries else ({}, pd.DataFrame())

        status.write("3/5 Descargando perfiles de equipos (stats.nba.com)...")
        team_df = fetch_team_profiles(season_input, date_str)

        status.write("4/5 Descargando estadísticas de jugadores (stats.nba.com)...")
        cur_logs_raw, all_logs_raw = fetch_player_logs(season_input, include_prev_h2h, prev_season)

        cur_logs = cur_logs_raw[cur_logs_raw["GAME_DATE_DT"] < selected_date].copy()
        all_logs = all_logs_raw[all_logs_raw["GAME_DATE_DT"] < selected_date].copy()

        market_lines = {}
        remaining_credits = None
        if odds_api_key:
            status.write("Obteniendo líneas reales (The Odds API)...")
            try:
                market_lines, remaining_credits = fetch_market_lines_odds_api(
                    odds_api_key,
                    tuple(games_df["MATCHUP_LABEL"].tolist()),
                    odds_format=odds_format,
                )
            except Exception as api_err:
                st.sidebar.error(f"Error The Odds API: {api_err}")

        status.write("5/5 Calculando picks y valor (+EV)...")
        picks_df = build_picks_dataframe(
            games_df=games_df,
            team_df=team_df,
            cur_logs=cur_logs,
            all_logs=all_logs,
            selected_date=selected_date,
            active_days=active_days,
            market_lines=market_lines,
            only_real_lines=only_real_lines and bool(market_lines),
            inj_map=inj_map,
            use_live_injuries=use_live_injuries,
            exclude_out=exclude_out,
            odds_format=odds_format,
        )
        status.update(label=f"Datos listos ({len(games_df)} partidos)", state="complete", expanded=False)
except Exception as exc:
    st.error(
        f"Error al cargar datos de la NBA. Intenta de nuevo en unos segundos.\n\n"
        f"Detalle: `{exc}`\n\n"
        f"Nota: Si el error es de timeout con `stats.nba.com`, es posible que `stats.nba.com` esté bloqueando las peticiones desde la IP de Streamlit Community Cloud."
    )
    st.stop()

if odds_api_key and remaining_credits is not None:
    st.sidebar.success(f"✅ {len(market_lines)} líneas reales • Créditos: {remaining_credits}")


# ==============================================================================
# HERO BANNER SUPERIOR
# ==============================================================================
mode_pill = (
    f'<span class="hero-pill hero-pill-live">● Líneas Reales ({len(market_lines)})</span>'
    if market_lines
    else '<span class="hero-pill">● Líneas Estimadas</span>'
)
inj_pill = (
    f'<span class="hero-pill hero-pill-live">🏥 Lesionados en vivo ({len(inj_map)})</span>'
    if use_live_injuries and inj_map
    else '<span class="hero-pill">🏥 Sin reporte en vivo</span>'
)

st.markdown(
    "".join(
        [
            '<div class="hero-banner">',
            '<div>',
            '<div class="hero-title">🏀 NBA Picks del Día — Research + Valor Real</div>',
            '<div class="hero-sub">8 mercados (Puntos, Rebotes, Asistencias, Triples, PRA, PR, PA, RA) • Con niveles de calidad, alerta H2H y +EV</div>',
            '</div>',
            '<div class="hero-pills">',
            f'<span class="hero-pill">📅 {date_str}</span>',
            f'<span class="hero-pill">🏟️ {len(games_df)} Partidos</span>',
            inj_pill,
            mode_pill,
            '</div>',
            '</div>',
        ]
    ),
    unsafe_allow_html=True,
)


# ==============================================================================
# FILTROS PRINCIPALES (INCLUYE CALIDAD, MOMIO MÍNIMO Y MODO +EV)
# ==============================================================================
f1, f2, f3, f4, f5 = st.columns([2.0, 1.3, 1.2, 1.3, 1.2])
with f1:
    search_txt = st.text_input(
        "🔎 Buscar jugador o equipo",
        placeholder="Ej. Jokic, Tatum, LAL, BOS...",
    ).strip().lower()
with f2:
    market_filter = st.selectbox(
        "📊 Mercado",
        ["Todos", "Puntos", "Rebotes", "Asistencias", "Triples", "PRA", "PR", "PA", "RA"],
    )
with f3:
    side_filter = st.selectbox("↕️ Dirección", ["Todos (mejor lado)", "OVER", "UNDER"])
with f4:
    matchup_filter = st.selectbox(
        "🏀 Partido", ["Todos"] + sorted(games_df["MATCHUP_LABEL"].unique().tolist())
    )
with f5:
    risk_filter = st.selectbox("🛡️ Riesgo máx.", ["Todos", "Solo Bajo", "Bajo y Medio"])

g1, g2, g3, g4 = st.columns([1.5, 1.5, 1.5, 1.5])
with g1:
    tier_filter = st.selectbox(
        "⭐ Calidad mínima",
        ["Solo Élite y Sólidos (68+)", "Solo Élite (75+)", "Mostrar todos (incluye Justos)"],
        index=0,
    )
with g2:
    sort_mode = st.selectbox(
        "📈 Ordenar picks por",
        ["Mayor Confianza (Parlays)", "Mejor Valor Real (+EV / Derechas)"],
        index=0,
    )
with g3:
    min_odds_label = st.selectbox(
        "💰 Momio mínimo",
        [
            "Todos los momios",
            "Desde 1.50 (Parlays)",
            "Desde 1.75 (Derechas)",
            "Desde 1.90 (Cuota alta)",
        ],
        index=0,
    )
with g4:
    st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)
    only_pos_ev = st.checkbox(
        "Solo con Valor Positivo (+EV > 0%)",
        value=False,
        disabled=not bool(market_lines),
    )

min_odds_map = {
    "Todos los momios": 0.0,
    "Desde 1.50 (Parlays)": 1.50,
    "Desde 1.75 (Derechas)": 1.75,
    "Desde 1.90 (Cuota alta)": 1.90,
}
min_dec_odds = min_odds_map[min_odds_label]

df_view = picks_df.copy()
if search_txt:
    df_view = df_view[
        df_view["Jugador"].str.lower().str.contains(search_txt)
        | df_view["Equipo"].str.lower().str.contains(search_txt)
        | df_view["Rival"].str.lower().str.contains(search_txt)
    ]
if market_filter != "Todos":
    df_view = df_view[df_view["Mercado"] == market_filter]
if matchup_filter != "Todos":
    df_view = df_view[df_view["Partido"] == matchup_filter]
if risk_filter == "Solo Bajo":
    df_view = df_view[df_view["Riesgo"] == "BAJO"]
elif risk_filter == "Bajo y Medio":
    df_view = df_view[df_view["Riesgo"].isin(["BAJO", "MEDIO"])]

if tier_filter == "Solo Élite y Sólidos (68+)":
    df_view = df_view[df_view["Confianza"] >= 68.0]
elif tier_filter == "Solo Élite (75+)":
    df_view = df_view[df_view["Confianza"] >= 75.0]

if min_dec_odds > 0:
    df_view = df_view[df_view["Momio_Dec"].fillna(0.0) >= min_dec_odds]

if only_pos_ev and market_lines:
    df_view = df_view[df_view["Valor_EV"].fillna(-999.0) > 0.0]

if side_filter == "OVER":
    df_view = df_view[df_view["Pick"] == "OVER"]
elif side_filter == "UNDER":
    df_view = df_view[df_view["Pick"] == "UNDER"]
else:
    if sort_mode.startswith("Mejor Valor") and market_lines:
        df_view = df_view.sort_values(["Valor_EV", "Confianza"], ascending=False, na_position="last")
    else:
        df_view = df_view.sort_values(["Confianza", "Valor_EV", "Pct_L10"], ascending=False, na_position="last")
    df_view = df_view.drop_duplicates(subset=["PLAYER_ID", "Mercado"], keep="first")

if sort_mode.startswith("Mejor Valor") and market_lines:
    df_view = df_view.sort_values(["Valor_EV", "Confianza"], ascending=False, na_position="last").reset_index(drop=True)
else:
    df_view = df_view.sort_values(["Confianza", "Valor_EV", "Pct_L10"], ascending=False, na_position="last").reset_index(drop=True)

# KPIs superiores
k1, k2, k3, k4 = st.columns(4)
elite_cnt = int((df_view["Nivel_Code"] == "ELITE").sum())
solid_cnt = int((df_view["Nivel_Code"] == "SOLIDO").sum())
pos_ev_cnt = int((df_view["Valor_EV"].fillna(-1.0) > 0.0).sum()) if market_lines else 0
best_ev_df = df_view[df_view["Valor_EV"].notna()].sort_values("Valor_EV", ascending=False).head(1)

k1.metric("🔥 Élite (75+)", elite_cnt)
k2.metric("✅ Sólidos (68–74)", solid_cnt)
k3.metric("💎 Con Valor +EV", pos_ev_cnt if market_lines else "—")
k4.metric(
    "Mejor Valor Real",
    best_ev_df.iloc[0]["Jugador"] if not best_ev_df.empty else (df_view.iloc[0]["Jugador"] if not df_view.empty else "—"),
    f"{best_ev_df.iloc[0]['Apuesta']} ({best_ev_df.iloc[0]['Valor_EV']:+.1f}% EV)"
    if not best_ev_df.empty
    else None,
)

if df_view.empty:
    st.warning(
        "No hay picks que cumplan estos filtros estrictos hoy (en jornadas de pocos partidos es normal que haya menos picks Élite). "
        "Prueba cambiando **Calidad mínima** a *Mostrar todos* o bajando el **Momio mínimo**."
    )
    st.stop()


# ==============================================================================
# PESTAÑAS PRINCIPALES
# ==============================================================================
tab_picks, tab_radar, tab_table, tab_games = st.tabs(
    [
        f"🔥 Top Picks ({len(df_view)})",
        "🔍 Radiografía y Gráfica",
        "📋 Tabla Completa",
        f"🏀 Partidos y Lesionados ({len(games_df)})",
    ]
)

# ------------------------------------------------------------------------------
# TAB 1: TOP PICKS EN TARJETAS LIMPIAS
# ------------------------------------------------------------------------------
with tab_picks:
    ctrl1, ctrl2 = st.columns([1.4, 2.6])
    with ctrl1:
        num_picks = st.select_slider(
            "Máximo de tarjetas a mostrar",
            options=[6, 10, 12, 16, 20],
            value=12,
        )
    with ctrl2:
        st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)
        unique_players = st.checkbox(
            "Mostrar jugadores distintos (máximo 1 pick por jugador en las tarjetas)",
            value=True,
        )

    cards_df = (
        df_view.drop_duplicates(subset=["PLAYER_ID"], keep="first")
        if unique_players
        else df_view
    ).head(num_picks)

    grid_cols = st.columns(2)
    for idx, (_, r) in enumerate(cards_df.iterrows()):
        is_over = r["Pick"] == "OVER"
        card_cls = "pick-over" if is_over else "pick-under"
        side_cls = "b-over" if is_over else "b-under"
        fill_cls = "conf-fill-over" if is_over else "conf-fill-under"
        risk_cls = (
            "b-low" if r["Riesgo"] == "BAJO" else ("b-mid" if r["Riesgo"] == "MEDIO" else "b-high")
        )
        tier_cls = (
            "b-elite" if r["Nivel_Code"] == "ELITE" else ("b-solid" if r["Nivel_Code"] == "SOLIDO" else "b-fair")
        )
        src_cls = "b-real" if r["Es_Real"] else "b-est"
        odds_txt = f" • Momio {r['Momio']}" if pd.notna(r["Momio"]) else ""
        sign_txt = "+" if r["Ventaja"] >= 0 else ""
        conf_int = int(round(r["Confianza"]))

        extra_badges = [f'<span class="badge {tier_cls}">{r["Nivel"]}</span>']
        if pd.notna(r["Valor_EV"]):
            ev_val = float(r["Valor_EV"])
            ev_cls = "b-ev-pos" if ev_val > 0 else "b-ev-neg"
            extra_badges.append(f'<span class="badge {ev_cls}">EV {ev_val:+.1f}%</span>')
        if r["Boost_Uso"] and is_over:
            extra_badges.append('<span class="badge b-boost">⬆️ Vacante de uso</span>')
        if r["Estado_Salud"] != "SANO":
            extra_badges.append(f'<span class="badge b-high">🏥 {r["Estado_Salud"]}</span>')
        extra_badges_html = "".join(extra_badges)

        prob_txt = (
            f" • Prob: {r['Prob_Modelo']:.0f}% vs Casa {r['Prob_Casa']:.0f}%"
            if pd.notna(r["Prob_Casa"])
            else f" • Prob. estimada: {r['Prob_Modelo']:.0f}%"
        )

        card_html = "".join(
            [
                f'<div class="pick-card {card_cls}">',
                '<div class="card-top">',
                '<div>',
                f'<span class="rank-num">#{idx + 1}</span> ',
                f'<span class="badge {side_cls}">{r["Pick"]} • {r["Mercado"].upper()}</span>',
                f'<span class="badge {src_cls}">{r["Fuente"]}{odds_txt}</span>',
                extra_badges_html,
                '</div>',
                f'<span class="badge {risk_cls}">Riesgo {r["Riesgo"]}</span>',
                '</div>',
                '<div class="player-row">',
                '<div>',
                f'<div class="player-name">{r["Jugador"]}</div>',
                f'<div class="player-meta">{r["Equipo"]} vs {r["Rival"]} ({r["Condición"]}) • {r["Min_L5"]} min/j</div>',
                '</div>',
                '<div class="line-box">',
                f'<div class="line-main">{"Más de" if is_over else "Menos de"} {r["Línea"]:g}</div>',
                f'<div class="line-sub">Proy: <b>{r["Proyección"]}</b> ({sign_txt}{r["Ventaja"]})</div>',
                '</div>',
                '</div>',
                '<div class="conf-wrap">',
                f'<div class="conf-head"><span>Confianza del modelo{prob_txt}</span><span>{conf_int}/100</span></div>',
                f'<div class="conf-track"><div class="{fill_cls}" style="width:{conf_int}%;"></div></div>',
                '</div>',
                '<div class="stats-grid">',
                f'<div class="st-cell"><span class="st-lbl">Últimos 5</span><span class="st-val">{r["Aciertos_L5"]}</span></div>',
                f'<div class="st-cell"><span class="st-lbl">Últimos 10</span><span class="st-val">{r["Aciertos_L10"]}</span></div>',
                f'<div class="st-cell"><span class="st-lbl">vs {r["Rival"]}</span><span class="st-val">{r["Aciertos_H2H"]}</span></div>',
                f'<div class="st-cell"><span class="st-lbl">Prom L5</span><span class="st-val">{r["Prom_L5"]}</span></div>',
                '</div>',
                '<div class="tags-row">',
                f'<span class="badge b-tag">⚡ Ritmo {r["Rival"]}: {r["Ritmo_Etiqueta"]}</span>',
                f'<span class="badge b-tag">🛡️ {r["Def_Mercado_Tag"]}</span>',
                f'<span class="badge b-tag">🎯 Tiros L5: {r["Tiros_L5"]}</span>',
                '</div>',
                f'<div class="alert-line">⚠️ {r["Alertas"]}</div>',
                '</div>',
            ]
        )
        with grid_cols[idx % 2]:
            st.markdown(card_html, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# TAB 2: RADIOGRAFÍA VISUAL Y GRÁFICA INTERACTIVA
# ------------------------------------------------------------------------------
with tab_radar:
    pick_options = [
        f"#{i + 1} • {r['Nivel']} • {r['Jugador']} — {r['Apuesta']} ({r['Equipo']} vs {r['Rival']} | {r['Confianza']:.0f}%)"
        for i, (_, r) in enumerate(df_view.head(100).iterrows())
    ]
    selected_idx = st.selectbox(
        "Elige cualquier pick para ver su gráfica, historial y ajustar tu línea:",
        range(len(pick_options)),
        format_func=lambda i: pick_options[i],
    )
    pick = df_view.iloc[selected_idx]
    pid = int(pick["PLAYER_ID"])
    stat_col = pick["STAT_COL"]
    opp_abbr = pick["Rival"]

    sim1, sim2, sim3 = st.columns([1.1, 1.2, 2.2])
    with sim1:
        custom_side = st.radio(
            "Dirección",
            ["OVER", "UNDER"],
            index=0 if pick["Pick"] == "OVER" else 1,
            horizontal=True,
        )
    with sim2:
        custom_line = st.number_input(
            f"Línea de {pick['Mercado']}",
            min_value=0.5,
            max_value=80.5,
            value=float(pick["Línea"]),
            step=0.5,
        )
    with sim3:
        chart_scope = st.radio(
            "Ver gráfica de:",
            ["Últimos 10 juegos", f"Historial directo vs {opp_abbr}"],
            horizontal=True,
        )

    p_cur_logs = cur_logs[cur_logs["PLAYER_ID"] == pid].sort_values("GAME_DATE_DT", ascending=False)
    p_h2h_logs = all_logs[
        (all_logs["PLAYER_ID"] == pid) & (all_logs["OPP_ABBR"] == opp_abbr)
    ].sort_values("GAME_DATE_DT", ascending=False)

    def calc_hit(df_sub: pd.DataFrame) -> str:
        if df_sub.empty:
            return "Sin datos"
        hits = (
            int((df_sub[stat_col] > custom_line).sum())
            if custom_side == "OVER"
            else int((df_sub[stat_col] < custom_line).sum())
        )
        return f"{hits}/{len(df_sub)} ({hits / len(df_sub) * 100:.0f}%)"

    h1, h2, h3, h4, h5 = st.columns(5)
    h1.metric(f"{custom_side} {custom_line:g} (Últ. 5)", calc_hit(p_cur_logs.head(5)))
    h2.metric("Últimos 10 juegos", calc_hit(p_cur_logs.head(10)))
    h3.metric("Toda la temporada", calc_hit(p_cur_logs))
    h4.metric(f"Contra {opp_abbr}", calc_hit(p_h2h_logs.head(5)))
    h5.metric(
        "Valor Real (+EV)",
        f"{pick['Valor_EV']:+.1f}%" if pd.notna(pick["Valor_EV"]) else "Sin momio",
        f"Prob {pick['Prob_Modelo']:.0f}% vs {pick['Prob_Casa']:.0f}%" if pd.notna(pick["Prob_Casa"]) else None,
    )

    chart_source = p_cur_logs.head(10) if chart_scope == "Últimos 10 juegos" else p_h2h_logs.head(8)
    if chart_source.empty:
        st.info(f"{pick['Jugador']} no tiene partidos registrados contra {opp_abbr} en el historial cargado.")
    else:
        cdf = chart_source.sort_values("GAME_DATE_DT", ascending=True).copy()
        cdf["Etiqueta"] = cdf["GAME_DATE_DT"].astype(str).str[5:] + " vs " + cdf["OPP_ABBR"]
        cdf["Valor"] = cdf[stat_col]
        if custom_side == "OVER":
            cdf["Resultado"] = np.where(cdf["Valor"] > custom_line, "Acierto", "Fallo")
        else:
            cdf["Resultado"] = np.where(cdf["Valor"] < custom_line, "Acierto", "Fallo")

        base = alt.Chart(cdf).encode(
            x=alt.X("Etiqueta:N", sort=None, title="", axis=alt.Axis(labelAngle=-20)),
            y=alt.Y("Valor:Q", title=pick["Mercado"]),
        )
        bars = base.mark_bar(cornerRadiusTopLeft=7, cornerRadiusTopRight=7, size=38).encode(
            color=alt.Color(
                "Resultado:N",
                scale=alt.Scale(domain=["Acierto", "Fallo"], range=["#10b981", "#ef4444"]),
                legend=alt.Legend(title="Resultado vs línea", orient="top"),
            ),
            tooltip=[
                alt.Tooltip("GAME_DATE:N", title="Fecha"),
                alt.Tooltip("MATCHUP:N", title="Partido"),
                alt.Tooltip("MIN:Q", title="Minutos", format=".0f"),
                alt.Tooltip("Valor:Q", title=pick["Mercado"], format=".0f"),
                alt.Tooltip("FGA:Q", title="Tiros intentados", format=".0f"),
                alt.Tooltip("FG3A:Q", title="Triples intentados", format=".0f"),
            ],
        )
        labels = base.mark_text(dy=-9, color="#f8fafc", fontWeight="bold", fontSize=13).encode(
            text=alt.Text("Valor:Q", format=".0f")
        )
        cut_rule = (
            alt.Chart(pd.DataFrame({"y": [custom_line]}))
            .mark_rule(color="#fbbf24", strokeDash=[6, 4], strokeWidth=2.5)
            .encode(y="y:Q")
        )
        st.altair_chart(
            (bars + labels + cut_rule).properties(height=320).configure_view(strokeWidth=0),
            use_container_width=True,
        )

    b1, b2, b3 = st.columns(3)
    with b1:
        st.markdown(
            "".join(
                [
                    '<div class="info-box">',
                    '<div class="info-title">🎯 Volumen, minutos y lesiones</div>',
                    '<p class="info-text">',
                    f'• <b>Tiros por partido (L5):</b> {pick["Tiros_L5"]} (Temp: {pick["Tiros_Temp"]})<br>',
                    f'• <b>Triples intentados (L5):</b> {pick["Triples_Int_L5"]}/j • <b>Libres:</b> {pick["Libres_L5"]}/j<br>',
                    f'• <b>Minutos jugados:</b> {pick["Min_L5"]} min (Temp: {pick["Min_Temp"]} min)<br>',
                    f'• <b>Bajas clave en {pick["Equipo"]}:</b> {pick["Bajas_Equipo"]}',
                    '</p></div>',
                ]
            ),
            unsafe_allow_html=True,
        )
    with b2:
        h2h_txt = (
            f"{pick['Prom_H2H']} en {pick['H2H_PJ']} juegos"
            if pick["Prom_H2H"] is not None
            else "Sin duelos recientes"
        )
        split_txt = (
            f"{pick['Prom_Split']} ({pick['Split_PJ']} PJ de {pick['Condición']})"
            if pick["Prom_Split"] is not None
            else "Muestra corta"
        )
        st.markdown(
            "".join(
                [
                    '<div class="info-box">',
                    f'<div class="info-title">📈 Forma, Local/Visita y vs {opp_abbr}</div>',
                    '<p class="info-text">',
                    f'• <b>Promedio Últimos 5:</b> {pick["Prom_L5"]} {pick["Mercado"]}<br>',
                    f'• <b>Promedio Últimos 10 / Temp:</b> {pick["Prom_L10"]} / {pick["Prom_Temp"]}<br>',
                    f'• <b>Rendimiento de {pick["Condición"]}:</b> {split_txt}<br>',
                    f'• <b>Historial vs {opp_abbr}:</b> {h2h_txt}',
                    '</p></div>',
                ]
            ),
            unsafe_allow_html=True,
        )
    with b3:
        st.markdown(
            "".join(
                [
                    '<div class="info-box">',
                    f'<div class="info-title">⚡ Defensa y ritmo de {opp_abbr}</div>',
                    '<p class="info-text">',
                    f'• <b>Ritmo rival:</b> {pick["Ritmo_Etiqueta"]} ({pick["Ritmo_Rival"]} pos/j • L10: {pick["Ritmo_Rival_L10"]})<br>',
                    f'• <b>Triples / Asist. permitidos:</b> {pick["Triples_Perm_Rival"]} (#{pick["Triples_Rank_Rival"]}) • {pick["Ast_Perm_Rival"]} (#{pick["Ast_Rank_Rival"]})<br>',
                    f'• <b>Rebotes permitidos:</b> {pick["Reb_Perm_Tot"]} (#{pick["Reb_Rank_Tot"]}) — Of {pick["Reb_Perm_Of"]} (#{pick["Reb_Rank_Of"]}) • Def {pick["Reb_Perm_Def"]} (#{pick["Reb_Rank_Def"]})<br>',
                    f'• <b>Bajas clave en {opp_abbr}:</b> {pick["Bajas_Rival"]}',
                    '</p></div>',
                ]
            ),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    if pick["Riesgo"] == "ALTO":
        st.error(f"🚩 **Riesgo ALTO:** {pick['Alertas']}")
    elif pick["Riesgo"] == "MEDIO":
        st.warning(f"⚠️ **Riesgo MEDIO:** {pick['Alertas']}")
    else:
        st.success(f"✅ **Riesgo BAJO:** {pick['Alertas']}")

# ------------------------------------------------------------------------------
# TAB 3: TABLA COMPLETA
# ------------------------------------------------------------------------------
with tab_table:
    table_cols = [
        "Nivel",
        "Confianza",
        "Valor_EV",
        "Jugador",
        "Partido",
        "Apuesta",
        "Proyección",
        "Ventaja",
        "Momio",
        "Prob_Modelo",
        "Prob_Casa",
        "Aciertos_L5",
        "Aciertos_L10",
        "Aciertos_H2H",
        "Tiros_L5",
        "Ritmo_Etiqueta",
        "Def_Mercado_Tag",
        "Riesgo",
        "Alertas",
    ]
    st.dataframe(
        df_view[table_cols],
        use_container_width=True,
        hide_index=True,
        height=540,
        column_config={
            "Confianza": st.column_config.ProgressColumn("Confianza", min_value=0, max_value=100, format="%.0f%%"),
            "Valor_EV": st.column_config.NumberColumn("Valor (+EV)", format="%+.1f%%"),
            "Ventaja": st.column_config.NumberColumn("Ventaja", format="%+.1f"),
            "Prob_Modelo": st.column_config.NumberColumn("Prob. Mod", format="%.0f%%"),
            "Prob_Casa": st.column_config.NumberColumn("Prob. Casa", format="%.0f%%"),
            "Aciertos_L5": st.column_config.TextColumn("Últ. 5"),
            "Aciertos_L10": st.column_config.TextColumn("Últ. 10"),
            "Aciertos_H2H": st.column_config.TextColumn("vs Rival"),
            "Tiros_L5": st.column_config.NumberColumn("Tiros/j L5", format="%.1f"),
            "Ritmo_Etiqueta": st.column_config.TextColumn("Ritmo rival"),
            "Def_Mercado_Tag": st.column_config.TextColumn("Matchup rival"),
        },
    )
    csv_data = df_view[table_cols].to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Descargar tabla completa (CSV)",
        data=csv_data,
        file_name=f"nba_picks_{date_str}.csv",
        mime="text/csv",
    )

# ------------------------------------------------------------------------------
# TAB 4: PARTIDOS DE HOY + REPORTE DE LESIONADOS
# ------------------------------------------------------------------------------
with tab_games:
    t_map = team_df.set_index("TEAM_ID").to_dict("index")
    g_cols = st.columns(3)
    today_abbrs = set(games_df["HOME_ABBR"].tolist() + games_df["AWAY_ABBR"].tolist())

    for i, (_, g) in enumerate(games_df.iterrows()):
        ht = t_map.get(g["HOME_TEAM_ID"], {})
        at = t_map.get(g["AWAY_TEAM_ID"], {})
        avg_pace = round((float(ht.get("PACE", 99)) + float(at.get("PACE", 99))) / 2.0, 1)
        if pd.notna(g["VEGAS_TOTAL"]) or g["ODDS_DETAIL"]:
            tot_part = f"O/U {g['VEGAS_TOTAL']:g}" if pd.notna(g["VEGAS_TOTAL"]) else ""
            vegas_txt = f"🎰 {g['ODDS_DETAIL']} {tot_part}".strip()
        else:
            vegas_txt = "🎰 Sin líneas de partido aún"

        g_html = "".join(
            [
                '<div class="game-pill-card">',
                '<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">',
                f'<span style="font-weight:900; font-size:1.05rem; color:#f8fafc;">{g["AWAY_ABBR"]} @ {g["HOME_ABBR"]}</span>',
                f'<span class="badge b-tag">{g["STATUS"]}</span>',
                '</div>',
                '<div style="font-size:0.82rem; color:#94a3b8; line-height:1.55;">',
                f'{vegas_txt}<br>',
                f'⚡ Ritmo combinado: <b>{avg_pace}</b> pos/j<br>',
                f'🏀 {g["HOME_ABBR"]} perm: <b>{ht.get("OPP_REB", 0):.1f}</b> reb • <b>{ht.get("OPP_FG3M", 0):.1f}</b> 3PM<br>',
                f'🏀 {g["AWAY_ABBR"]} perm: <b>{at.get("OPP_REB", 0):.1f}</b> reb • <b>{at.get("OPP_FG3M", 0):.1f}</b> 3PM',
                '</div></div>',
            ]
        )
        with g_cols[i % 3]:
            st.markdown(g_html, unsafe_allow_html=True)

    if use_live_injuries and not inj_df.empty:
        st.divider()
        st.subheader("🏥 Reporte de Lesionados (Equipos que juegan hoy)")
        today_inj = inj_df[inj_df["Equipo"].isin(today_abbrs)].sort_values(["Equipo", "Estado"])
        if today_inj.empty:
            st.info("No hay lesionados reportados para los equipos de hoy en este momento.")
        else:
            st.dataframe(today_inj, use_container_width=True, hide_index=True, height=340)
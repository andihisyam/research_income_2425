#!/usr/bin/env python3
"""Pencocokan identitas dan agregasi partisipasi dosen HIT."""
from __future__ import annotations

import hashlib
import re
import unicodedata
from collections import defaultdict
from typing import Any, Iterable, Mapping


_TITLE_PREFIX = re.compile(
    r"^(prof(?:esor)?\.?|drg\.?|dr\.?|dra\.?|drs\.?|ir\.?|h\.?|hj\.?|apt\.?|ns\.?)\s+",
    re.I,
)
_DEGREE_START = re.compile(
    r"^(s\.?[a-z]{0,8}\.?|m\.?[a-z]{0,10}\.?|ph\.?d\.?|sp\.?[a-z0-9.-]*|a\.md\.?|lc\.?|cma|ca|ak|mba|cpa|cfp|chrm|gr\.?|cert\.?|dipl\.?|b\.?[a-z]+\.?)$",
    re.I,
)


def clean(value) -> str:
    return "" if value is None else re.sub(r"\s+", " ", str(value)).strip()


def normalize_identifier(value) -> str:
    value = clean(value)
    value = re.sub(r"\.0$", "", value)
    return value.lower()


def normalize_text(value) -> str:
    value = unicodedata.normalize("NFKD", clean(value))
    value = value.encode("ascii", "ignore").decode().lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def base_name(value) -> str:
    value = clean(value)
    while True:
        stripped = _TITLE_PREFIX.sub("", value).strip()
        if stripped == value:
            break
        value = stripped
    kept = []
    for part in (part.strip() for part in value.split(",")):
        compact = re.sub(r"[^A-Za-z0-9.]", "", part)
        if kept and (_DEGREE_START.match(compact) or ("." in compact and len(compact) < 15)):
            break
        kept.append(part)
    return normalize_text(" ".join(kept))


def build_master_indexes(
    master_rows: Iterable[Mapping[str, object]],
    aliases: Mapping[str, str],
) -> dict:
    by_uid = {}
    by_nidn = {}
    by_name = defaultdict(list)
    for source in master_rows:
        row = dict(source)
        uid = normalize_identifier(row.get("UniID"))
        if not uid:
            continue
        row["UniID"] = clean(row.get("UniID"))
        by_uid[uid] = row
        nidn = normalize_identifier(row.get("NIDN"))
        if nidn:
            by_nidn[nidn] = row
        name = base_name(row.get("Nama dengan gelar"))
        if name:
            by_name[name].append(row)
    alias_map = {}
    for raw, uid in aliases.items():
        bname = base_name(raw)
        uid_key = normalize_identifier(uid)
        if not bname or not uid_key:
            continue
        alias_map[bname] = uid_key
        if uid_key not in by_uid:
            # synthetic / not-in-master person: create stub so alias resolves
            by_uid[uid_key] = {
                "UniID": uid.strip(),
                "NIDN": "",
                "Nama dengan gelar": raw,
                "Fakultas": "",
                "Prodi": "",
            }
    return {
        "by_uid": by_uid,
        "by_nidn": by_nidn,
        "by_name": dict(by_name),
        "aliases": alias_map,
        "official_ids": {row["UniID"] for row in by_uid.values()},
    }


def resolve_person(identifier, name, indexes: Mapping[str, object]) -> dict:
    by_uid: Mapping[str, dict] = indexes["by_uid"]  # type: ignore[assignment]
    by_nidn: Mapping[str, dict] = indexes["by_nidn"]  # type: ignore[assignment]
    aliases: Mapping[str, str] = indexes["aliases"]  # type: ignore[assignment]
    by_name: Mapping[str, list[dict]] = indexes["by_name"]  # type: ignore[assignment]
    identifier_key = normalize_identifier(identifier)
    if identifier_key:
        row = by_uid.get(identifier_key) or by_nidn.get(identifier_key)
        if row:
            return {"status": "verified_identifier", "UniID": row["UniID"], "record": row}
    name_key = base_name(name)
    alias_uid = aliases.get(name_key)
    if alias_uid:
        row = by_uid[alias_uid]
        return {"status": "verified_override", "UniID": row["UniID"], "record": row}
    candidates = by_name.get(name_key, []) if name_key else []
    if len(candidates) == 1:
        row = candidates[0]
        return {"status": "verified_name", "UniID": row["UniID"], "record": row}
    if len(candidates) > 1:
        return {"status": "ambiguous_name", "UniID": None, "record": None}
    return {"status": "unmatched", "UniID": None, "record": None}


def match_member_group(lead_uid, title, groups: Mapping[str, Any]) -> dict:
    uid = normalize_identifier(lead_uid)
    normalized_title = normalize_text(title)
    candidates = []
    for group_id in groups:
        raw_group_id = clean(group_id)
        if not raw_group_id.lower().startswith(uid + "-"):
            continue
        parts = raw_group_id.split("-", 2)
        group_title = normalize_text(parts[2] if len(parts) > 2 else "")
        if group_title and (
            normalized_title.startswith(group_title) or group_title.startswith(normalized_title)
        ):
            candidates.append(raw_group_id)
    if len(candidates) == 1:
        return {"status": "matched", "groupId": candidates[0]}
    if len(candidates) > 1:
        return {"status": "ambiguous", "groupId": None}
    return {"status": "unmatched", "groupId": None}


def build_participation_person(
    master_record: Mapping[str, object],
    source: str,
    project_id: str,
    role: str,
) -> dict:
    uid = clean(master_record.get("UniID"))
    public_key = "PERSON-" + hashlib.sha256(uid.encode()).hexdigest()[:12].upper()
    return {
        "personKey": public_key,
        "uniID": uid,
        "name": clean(master_record.get("Nama dengan gelar"),),
        "faculty": clean(master_record.get("Fakultas"),) or "Belum terpetakan",
        "prodi": clean(master_record.get("Prodi"),) or "Belum terpetakan",
        "personType": "lecturer",
        "matchStatus": "matched_official_master",
        "matched": True,
        "pendingUniID": None,
        "fractionalValue": 0,
        "participationEligible": True,
        "financialAttributionEligible": False,
        "participationSource": source,
        "participationRole": role,
        "participationProjectId": project_id,
        "hIndex": None,
        "scholarlyOutput": None,
        "citations": None,
        "paper2024": None,
        "paper2025": None,
    }


def summarize_faculty_participation(
    tracker_by_faculty: Mapping[str, set],
    hit_by_faculty: Mapping[str, set],
    master_counts: Mapping[str, int],
    official_ids: set | None = None,
) -> list[dict]:
    faculties = sorted(set(master_counts) | set(tracker_by_faculty) | set(hit_by_faculty))
    rows = []
    for faculty in faculties:
        tracker = set(tracker_by_faculty.get(faculty, set()))
        hit = set(hit_by_faculty.get(faculty, set()))
        if official_ids is not None:
            tracker &= official_ids
            hit &= official_ids
        overlap = tracker & hit
        final = tracker | hit
        denominator = int(master_counts.get(faculty, 0))
        rows.append(
            {
                "faculty": faculty,
                "trackerLecturers": len(tracker),
                "hitLecturers": len(hit),
                "overlap": len(overlap),
                "newFromHit": len(hit - tracker),
                "finalUnique": len(final),
                "totalMasterLecturers": denominator,
                "oldRate": len(tracker) / denominator if denominator else 0,
                "newRate": len(final) / denominator if denominator else 0,
            }
        )
    return rows
